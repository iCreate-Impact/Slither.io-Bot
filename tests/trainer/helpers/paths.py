"""Shared repository paths for the offline trainer test harness."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BUNDLE = ROOT / "dist" / "trainer.js"
FIXTURES = ROOT / "tests" / "trainer" / "fixtures"


def require_bundle() -> Path:
    if not BUNDLE.is_file():
        raise SystemExit(
            "missing dist/trainer.js; run: python scripts/build.py"
        )
    return BUNDLE
