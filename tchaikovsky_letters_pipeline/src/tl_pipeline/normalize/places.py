from __future__ import annotations

from tl_pipeline.normalize.names import normalize_whitespace


def normalize_place_name(value: str | None) -> str | None:
    if not value:
        return None
    return normalize_whitespace(value)
