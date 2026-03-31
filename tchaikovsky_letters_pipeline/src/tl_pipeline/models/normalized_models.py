from __future__ import annotations

from pydantic import BaseModel, Field


class NormalizedLetterRecord(BaseModel):
    source_letter_no: str | None = None
    title: str
    date_display: str | None = None
    date_sort_start: str | None = None
    date_sort_end: str | None = None
    year: int | None = None
    month: int | None = None
    day: int | None = None
    old_style_date: str | None = None
    new_style_date: str | None = None
    recipient_raw: str | None = None
    recipient_normalized: str | None = None
    recipient_names: list[str] = Field(default_factory=list)
    place_written_raw: str | None = None
    place_written_normalized: str | None = None
    original_language: str | None = None
    document_type_raw: str | None = None
    document_type_normalized: str = "unknown"
    has_translation: bool = False
    has_original_text: bool = False
    has_facsimile: bool = False
    translation_text: str | None = None
    notes: str | None = None
    autograph_location: str | None = None
    first_publication: str | None = None
    source_url: str
    source_project: str
    source_license: str | None = None
    source_attribution: str | None = None
    parse_warnings: list[str] = Field(default_factory=list)
    created_at: str
    updated_at: str
