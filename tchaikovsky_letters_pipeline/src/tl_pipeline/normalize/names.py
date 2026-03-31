from __future__ import annotations

import re


def normalize_whitespace(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


def normalize_recipient_name(value: str | None) -> str | None:
    if not value:
        return None
    value = normalize_whitespace(value)
    value = re.sub(r"\s+,\s+", ", ", value)
    return value or None


def normalize_recipient_list(values: list[str]) -> list[str]:
    seen: set[str] = set()
    normalized: list[str] = []
    for value in values:
        cleaned = normalize_recipient_name(value)
        if cleaned and cleaned not in seen:
            seen.add(cleaned)
            normalized.append(cleaned)
    return normalized
