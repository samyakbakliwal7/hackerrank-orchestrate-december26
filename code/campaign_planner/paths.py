"""Filesystem locations, all relative to this package so the code runs from any checkout."""

from __future__ import annotations

from pathlib import Path

PACKAGE_DIR = Path(__file__).resolve().parent
CODE_DIR = PACKAGE_DIR.parent
REPO_ROOT = CODE_DIR.parent
DEFAULT_DATA_DIR = REPO_ROOT / "dataset"
RESOURCES_DIR = PACKAGE_DIR / "resources"
DEFINITION_LABELS_PATH = RESOURCES_DIR / "definition_labels.json"
LIMIT_TERMS_PATH = RESOURCES_DIR / "limit_terms.json"
USAGE_DIR = CODE_DIR / "evaluation" / "usage"
