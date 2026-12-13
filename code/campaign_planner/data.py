"""Load the kickoff dataset (read-only) into typed records with lookup indexes.

The SQLite files are opened in read-only URI mode, so nothing in dataset/ can be modified.
"""

from __future__ import annotations

import csv
import json
import re
import sqlite3
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any, Iterable

from .paths import DEFAULT_DATA_DIR, DEFINITION_LABELS_PATH, LIMIT_TERMS_PATH
from .records import (AbAssignment, Ad, AdLimit, Brief, Delivery, OutcomeReport, Request, Scope,
                      SecondaryReport, VideoSegment)

REQUEST_FILES = ("marketing_requests.csv", "sample_marketing_requests.csv")


def _d(value: str | None) -> date | None:
    return date.fromisoformat(value) if value else None


def _f(value: str) -> float | None:
    return float(value) if value not in ("", None) else None


def _rows(db_path: Path, table: str) -> list[dict[str, Any]]:
    con = sqlite3.connect(f"{db_path.as_uri()}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    try:
        return [dict(r) for r in con.execute(f"SELECT * FROM {table}")]  # table names are constants
    finally:
        con.close()


def _request(r: dict[str, str]) -> Request:
    return Request(
        case_id=r["case_id"], campaign_id=r["campaign_id"], question=r["question"],
        as_of=date.fromisoformat(r["as_of"]), decision_deadline=date.fromisoformat(r["decision_deadline"]),
        budget_usd=float(r["budget_usd"]), objective=r["objective"], success_event=r["success_event"],
        outcome_value_usd=_f(r["outcome_value_usd"]), incentive_cost_usd=_f(r["incentive_cost_usd"]),
        secondary_metric=r["secondary_metric"], secondary_operator=r["secondary_operator"],
        secondary_limit_pct=float(r["secondary_limit_pct"]),
    )


@dataclass
class Dataset:
    requests: dict[str, Request]
    scopes: dict[str, Scope]
    ads: dict[str, Ad]
    deliveries: dict[str, Delivery]
    outcomes: list[OutcomeReport]
    secondaries: list[SecondaryReport]
    limits: list[AdLimit]
    ab_assignments: list[AbAssignment]
    segments: list[VideoSegment]
    briefs: dict[str, Brief] = field(default_factory=dict)
    definition_labels: dict[str, str] = field(default_factory=dict)
    limit_terms: dict[str, dict[str, Any]] = field(default_factory=dict)  # ad-limit note -> typed facts
    request_order: dict[str, list[str]] = field(default_factory=dict)  # file name -> case_ids in order
    data_dir: Path = DEFAULT_DATA_DIR  # where the files (and media/) were loaded from

    def __post_init__(self) -> None:
        self.scopes_by_case: dict[str, list[Scope]] = defaultdict(list)
        for s in self.scopes.values():
            if s.case_id is not None:
                self.scopes_by_case[s.case_id].append(s)
        self.deliveries_by_scope: dict[str, list[Delivery]] = defaultdict(list)
        self.deliveries_by_ad: dict[str, list[Delivery]] = defaultdict(list)
        for d in self.deliveries.values():
            self.deliveries_by_scope[d.scope_id].append(d)
            self.deliveries_by_ad[d.ad_id].append(d)
        self.outcomes_by_delivery = _group(self.outcomes, "delivery_id")
        self.secondaries_by_delivery = _group(self.secondaries, "delivery_id")
        self.ab_by_delivery = _group(self.ab_assignments, "delivery_id")
        self.ab_by_comparison = _group(self.ab_assignments, "comparison_id")
        self.segments_by_delivery = _group(self.segments, "delivery_id")
        self.limits_by_pair: dict[tuple[str, str], list[AdLimit]] = defaultdict(list)
        for lim in self.limits:
            self.limits_by_pair[(lim.ad_id, lim.scope_id)].append(lim)
        self._by_id: dict[str, Any] = {}
        for coll in (self.scopes, self.ads, self.deliveries):
            self._by_id.update(coll)
        for rec_list, key in ((self.outcomes, "report_id"), (self.secondaries, "report_id"),
                              (self.limits, "limit_id"), (self.segments, "segment_report_id")):
            for rec in rec_list:
                self._by_id[getattr(rec, key)] = rec
        for comparison_id, rows in self.ab_by_comparison.items():
            self._by_id[comparison_id] = rows

    # ---------- loading ----------
    @classmethod
    def load(cls, data_dir: Path = DEFAULT_DATA_DIR,
             labels_path: Path | None = DEFINITION_LABELS_PATH,
             terms_path: Path | None = LIMIT_TERMS_PATH) -> "Dataset":
        data_dir = Path(data_dir)
        requests: dict[str, Request] = {}
        order: dict[str, list[str]] = {}
        for name in REQUEST_FILES:
            with (data_dir / name).open(newline="", encoding="utf-8") as f:
                rows = [_request(r) for r in csv.DictReader(f)]
            order[name] = [r.case_id for r in rows]
            requests.update({r.case_id: r for r in rows})

        scopes = {r["scope_id"]: Scope(**{**r, "eligible": None if r["eligible"] is None else bool(r["eligible"])})
                  for r in _rows(data_dir / "case_scopes.sqlite", "case_scopes")}
        ads = {r["ad_id"]: Ad(ad_id=r["ad_id"], campaign_id=r["campaign_id"], ad_copy=r["ad_copy"], cta=r["cta"],
                              media_paths=tuple(p for p in (r["media_path"] or "").split("\n") if p),
                              ad_source=r["ad_source"], brand=r["brand"])
               for r in _rows(data_dir / "ads.sqlite", "ads")}
        deliveries = {r["delivery_id"]: Delivery(**{**r, "delivery_date": _d(r["delivery_date"])})
                      for r in _rows(data_dir / "delivery_report.sqlite", "delivery_report")}
        outcomes = [OutcomeReport(**{**r, "reported_on": _d(r["reported_on"]), "settles_on": _d(r["settles_on"])})
                    for r in _rows(data_dir / "outcome_reports.sqlite", "outcome_reports")]
        secondaries = [SecondaryReport(**{**r, "reported_on": _d(r["reported_on"]), "settles_on": _d(r["settles_on"])})
                       for r in _rows(data_dir / "secondary_reports.sqlite", "secondary_reports")]
        limits = [AdLimit(**{**r, "effective_on": _d(r["effective_on"]), "reported_on": _d(r["reported_on"])})
                  for r in _rows(data_dir / "ad_limits.sqlite", "ad_limits")]
        ab = [AbAssignment(**{**r, "reported_on": _d(r["reported_on"])})
              for r in _rows(data_dir / "ab_tests.sqlite", "ab_tests")]
        segments = [VideoSegment(**{**r, "reported_on": _d(r["reported_on"])})
                    for r in _rows(data_dir / "video_segment_metrics.sqlite", "video_segment_metrics")]
        briefs = _load_briefs(data_dir / "campaign_briefs")
        labels = load_definition_labels(labels_path) if labels_path and labels_path.exists() else {}
        terms = (json.loads(terms_path.read_text(encoding="utf-8"))["notes"]
                 if terms_path and terms_path.exists() else {})
        return cls(requests=requests, scopes=scopes, ads=ads, deliveries=deliveries, outcomes=outcomes,
                   secondaries=secondaries, limits=limits, ab_assignments=ab, segments=segments,
                   briefs=briefs, definition_labels=labels, limit_terms=terms, request_order=order,
                   data_dir=data_dir)

    # ---------- lookups ----------
    def case_ids(self, file_name: str) -> list[str]:
        return list(self.request_order[file_name])

    def lookup(self, source_id: str) -> Any | None:
        """Resolve a cited source_id (scope, ad, delivery, report, limit, comparison, segment, case)."""
        if source_id in self.requests:
            return self.requests[source_id]
        return self._by_id.get(source_id)

    def note_terms(self, limit: AdLimit | None) -> dict[str, Any]:
        """Typed facts read from an ad-limit note (contribution, indivisible booking); {} if none."""
        if limit is None:
            return {}
        return self.limit_terms.get(limit.reason, {})

    def definition_label(self, definition: str | None) -> str:
        """Trust label for a measurement_definition (D-2). Empty definitions count as official."""
        if not definition:
            return "official"
        try:
            return self.definition_labels[definition]
        except KeyError:
            raise KeyError("measurement_definition has no label; run code/scripts/label_definitions.py: "
                           f"{definition[:80]!r}") from None


def _group(records: Iterable[Any], attr: str) -> dict[str, list[Any]]:
    out: dict[str, list[Any]] = defaultdict(list)
    for r in records:
        out[getattr(r, attr)].append(r)
    return out


_CAMPAIGN_ID = re.compile(r"Campaign ID\*\*\s*`(campaign_\d+)`")


def _load_briefs(folder: Path) -> dict[str, Brief]:
    briefs: dict[str, Brief] = {}
    for path in sorted(folder.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        m = _CAMPAIGN_ID.search(text)
        if m:
            briefs[m.group(1)] = Brief(campaign_id=m.group(1), path=f"campaign_briefs/{path.name}", text=text)
    return briefs


def load_definition_labels(path: Path) -> dict[str, str]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    return {definition: entry["label"] for definition, entry in payload["labels"].items()}
