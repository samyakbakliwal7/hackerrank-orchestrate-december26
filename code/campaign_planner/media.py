"""Read a creative (image, carousel or video window) into a typed description, once per file and window.

Timestamps are never taken from the model: a video window is clipped by the caller's exact bounds (from
video_segment_metrics, in ms from the start of the original video), and the description covers that window.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

from google.genai import types
from pydantic import BaseModel, Field

from . import models as M
from .llm import LLM
from .paths import DEFAULT_DATA_DIR, PACKAGE_DIR

PROMPT_PATH = PACKAGE_DIR / "prompts" / "describe_creative.md"
MIME = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".mp4": "video/mp4"}


class CreativeDescription(BaseModel):
    scene: str = Field(description="What is shown: setting, people, product, action")
    on_screen_text: list[str] = Field(description="Every line of visible text, verbatim")
    spoken_or_audio: str | None = Field(description="Speech, voice-over or notable audio; null for images")
    product_or_offer_shown: str | None
    call_to_action_shown: str | None
    notable_details: list[str] = Field(description="Details a marketer would cite: addresses, prices, logos, "
                                                   "language, the moment the product appears")


def mmss(ms: int) -> str:
    """Video time label: 3000 -> '00:03', 7800 -> '00:07.8' (matches the worked samples)."""
    minutes, rem = divmod(int(ms), 60000)
    whole, frac = divmod(rem, 1000)
    if frac == 0:
        return f"{minutes:02d}:{whole:02d}"
    return f"{minutes:02d}:{whole:02d}." + f"{frac:03d}".rstrip("0")


class MediaReader:
    def __init__(self, llm: LLM, data_dir: Path = DEFAULT_DATA_DIR, model: str = M.DEFAULT_MODEL,
                 effort: str = M.EFFORT["extract"]) -> None:
        self.llm, self.data_dir, self.model, self.effort = llm, data_dir, model, effort

    def describe(self, media_path: str, start_ms: int | None = None, end_ms: int | None = None,
                 case_id: str | None = None) -> dict:
        path = self.data_dir / media_path
        data = path.read_bytes()
        mime = MIME.get(path.suffix.lower())
        if mime is None:
            return {"media_path": media_path, "error": f"unsupported media type {path.suffix}"}
        part = types.Part(inline_data=types.Blob(data=data, mime_type=mime))
        window = ""
        if mime == "video/mp4" and (start_ms is not None or end_ms is not None):
            part.video_metadata = types.VideoMetadata(
                start_offset=f"{(start_ms or 0) / 1000:g}s" if start_ms is not None else None,
                end_offset=f"{end_ms / 1000:g}s" if end_ms is not None else None)
            window = f"{start_ms}-{end_ms}"
        digest = hashlib.sha256(data).hexdigest()[:16]
        desc, _ = self.llm.structured(
            model=self.model, effort=self.effort, system=PROMPT_PATH.read_text(encoding="utf-8"),
            prompt="Describe this creative" + (f" for the window {window} ms." if window else "."),
            schema=CreativeDescription, purpose="describe_creative", case_id=case_id,
            media=[part], media_key=f"{digest}:{window}")
        out = {"media_path": media_path, "media_type": mime.split("/")[0], **desc.model_dump()}
        if window:
            out["window"] = f"{mmss(start_ms or 0)}–{mmss(end_ms) if end_ms is not None else 'end'}"
        return out
