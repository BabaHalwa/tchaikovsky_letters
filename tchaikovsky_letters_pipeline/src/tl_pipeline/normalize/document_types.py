from __future__ import annotations

from typing import Literal

DocumentTypeCode = Literal["letter", "telegram", "visiting_card_note", "newspaper_item", "unknown"]


def normalize_document_type(raw_text: str | None) -> DocumentTypeCode:
    if not raw_text:
        return "unknown"
    lowered = raw_text.lower()
    if "telegram" in lowered:
        return "telegram"
    if "visiting card" in lowered or "visiting-card" in lowered:
        return "visiting_card_note"
    if "newspaper" in lowered or "journal" in lowered or "editor" in lowered:
        return "newspaper_item"
    if "letter" in lowered:
        return "letter"
    return "unknown"
