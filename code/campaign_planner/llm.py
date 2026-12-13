"""Shared Gemini client: structured calls with a disk cache, retries with backoff, and the usage ledger.

Cache key = hash(namespace, model ID, thinking effort, system prompt, input, output schema or tools). The model
ID and effort are always part of the key, so one model/effort never reuses another's answer; a namespace (one per
agent setup in the model comparison) keeps setups fully separate. A cache hit makes no API call; the ledger
records it with zero tokens, and the cache file keeps the tokens the original call spent.
Models in models.BLOCKED_MODELS are refused before any cache lookup or API call.
"""

from __future__ import annotations

import hashlib
import json
import random
import time
from pathlib import Path
from typing import Any, TypeVar

from google import genai
from google.genai import errors, types
from pydantic import BaseModel

from . import models as M
from .paths import CODE_DIR
from .usage_ledger import CallRecord, UsageLedger

CACHE_DIR = CODE_DIR / ".cache" / "llm"
RETRYABLE = {429, 500, 502, 503, 504}
T = TypeVar("T", bound=BaseModel)


class LLMError(RuntimeError):
    pass


def check_model(model: str) -> None:
    if model in M.BLOCKED_MODELS:
        raise LLMError(f"{model} is blocked (models.BLOCKED_MODELS); it must not be called")


class LLM:
    def __init__(self, ledger: UsageLedger, phase: str = "run", client: genai.Client | None = None,
                 cache_dir: Path = CACHE_DIR, max_api_retries: int = 4, namespace: str = "") -> None:
        self.client = client or genai.Client()  # reads GOOGLE_API_KEY from the environment
        self.ledger, self.phase, self.cache_dir = ledger, phase, cache_dir
        self.max_api_retries = max_api_retries
        self.namespace = namespace

    def cache_key(self, model: str, effort: str, *payload: Any) -> str:
        """Hash of (namespace, model, effort, payload). Without a namespace the key is the same as before."""
        check_model(model)
        parts = [model, effort, *payload]
        if self.namespace:
            parts = [self.namespace, *parts]
        return hashlib.sha256(json.dumps(parts, sort_keys=True, default=str).encode()).hexdigest()

    def _path(self, purpose: str, key: str) -> Path:
        return self.cache_dir / self.namespace / purpose / f"{key}.json"

    def structured(self, *, model: str, effort: str, system: str, prompt: str, schema: type[T],
                   purpose: str, case_id: str | None = None, media: list[types.Part] | None = None,
                   media_key: str = "") -> tuple[T, dict[str, Any]]:
        """One schema-constrained call (temperature 0). Returns (parsed object, cache record).

        `media` parts (image/video) go before the prompt; `media_key` (file hash + window) enters the cache key.
        """
        key = self.cache_key(model, effort, system, prompt, media_key, schema.model_json_schema())
        path = self._path(purpose, key)
        if path.exists():
            record = json.loads(path.read_text(encoding="utf-8"))
            self.ledger.record(CallRecord(provider=M.PROVIDER, model=model, model_version=record["model_version"],
                                          purpose=purpose, phase=self.phase, input_tokens=0, output_tokens=0,
                                          thinking_tokens=0, cached=True, case_id=case_id))
            return schema.model_validate(record["parsed"]), record

        config = types.GenerateContentConfig(
            system_instruction=system, temperature=0, response_mime_type="application/json",
            response_schema=schema, thinking_config=types.ThinkingConfig(thinking_level=effort))
        resp = self._call(model, [*(media or []), prompt] if media else prompt, config)
        u = resp.usage_metadata
        usage = {"input": u.prompt_token_count or 0, "output": u.candidates_token_count or 0,
                 "thinking": u.thoughts_token_count or 0, "cached_input": u.cached_content_token_count or 0}
        self.ledger.record(CallRecord(provider=M.PROVIDER, model=model, model_version=resp.model_version or model,
                                      purpose=purpose, phase=self.phase, input_tokens=usage["input"],
                                      output_tokens=usage["output"], thinking_tokens=usage["thinking"],
                                      cached_input_tokens=usage["cached_input"], case_id=case_id))
        try:
            parsed = resp.parsed if isinstance(resp.parsed, schema) else schema.model_validate_json(resp.text or "")
        except Exception as e:  # schema violation: the caller decides whether to retry
            raise LLMError(f"output did not match {schema.__name__}: {e}") from e
        record = {"model": model, "model_version": resp.model_version or model, "purpose": purpose,
                  "case_id": case_id, "usage": usage, "parsed": parsed.model_dump(mode="json")}
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(record, ensure_ascii=False), encoding="utf-8")
        return parsed, record

    def chat(self, *, model: str, effort: str, system: str, contents: list[types.Content],
             tools: list[types.Tool], purpose: str, case_id: str | None = None,
             max_output_tokens: int = 8192) -> tuple[types.Content, dict[str, int], bool]:
        """One agent turn with function declarations (no automatic calling). Cached by the full history.

        Returns (model content, usage, cache_hit). The model content is returned unchanged so Gemini's thought
        signatures go back with the next turn.
        """
        history = [c.model_dump(mode="json", exclude_none=True) for c in contents]
        decls = [t.model_dump(mode="json", exclude_none=True) for t in tools]
        key = self.cache_key(model, effort, system, history, decls, max_output_tokens)
        path = self._path(purpose, key)
        if path.exists():
            record = json.loads(path.read_text(encoding="utf-8"))
            self.ledger.record(CallRecord(provider=M.PROVIDER, model=model, model_version=record["model_version"],
                                          purpose=purpose, phase=self.phase, input_tokens=0, output_tokens=0,
                                          thinking_tokens=0, cached=True, case_id=case_id))
            return types.Content.model_validate(record["content"]), record["usage"], True
        config = types.GenerateContentConfig(
            system_instruction=system, temperature=0, tools=tools, max_output_tokens=max_output_tokens,
            automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
            thinking_config=types.ThinkingConfig(thinking_level=effort))
        resp = self._call(model, contents, config)
        u = resp.usage_metadata
        usage = {"input": u.prompt_token_count or 0, "output": u.candidates_token_count or 0,
                 "thinking": u.thoughts_token_count or 0, "cached_input": u.cached_content_token_count or 0}
        self.ledger.record(CallRecord(provider=M.PROVIDER, model=model, model_version=resp.model_version or model,
                                      purpose=purpose, phase=self.phase, input_tokens=usage["input"],
                                      output_tokens=usage["output"], thinking_tokens=usage["thinking"],
                                      cached_input_tokens=usage["cached_input"], case_id=case_id))
        if not resp.candidates or resp.candidates[0].content is None:
            raise LLMError(f"{model} returned no content (finish: "
                           f"{resp.candidates[0].finish_reason if resp.candidates else 'none'})")
        content = resp.candidates[0].content
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"model": model, "model_version": resp.model_version or model, "usage": usage,
                                    "content": content.model_dump(mode="json", exclude_none=True)},
                                   ensure_ascii=False), encoding="utf-8")
        return content, usage, False

    def _call(self, model: str, contents: Any, config: types.GenerateContentConfig) -> Any:
        check_model(model)
        for attempt in range(self.max_api_retries + 1):
            try:
                return self.client.models.generate_content(model=model, contents=contents, config=config)
            except errors.APIError as e:
                if e.code not in RETRYABLE or attempt == self.max_api_retries:
                    raise LLMError(f"{model} API error {e.code}: {str(e)[:200]}") from e
                time.sleep(min(30.0, 2 ** attempt + random.random()))  # exponential backoff with jitter
        raise LLMError("unreachable")
