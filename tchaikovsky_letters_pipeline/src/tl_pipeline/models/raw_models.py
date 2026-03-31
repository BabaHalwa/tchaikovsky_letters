from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class SourceLink(BaseModel):
    label: str
    url: str
    link_type: str


class DiscoveryManifest(BaseModel):
    source_url: str
    source_project: str = "Tchaikovsky Research"
    source_license: str | None = "CC BY-NC-SA 4.0 unless otherwise noted"
    source_attribution: str | None = "Tchaikovsky Research"
    stats_text: list[str] = Field(default_factory=list)
    list_pages: list[SourceLink] = Field(default_factory=list)
    letter_urls: list[str] = Field(default_factory=list)
    correspondent_urls: list[str] = Field(default_factory=list)


class RawLetterRecord(BaseModel):
    page_title: str
    source_letter_no: str | None = None
    source_url: str
    source_project: str
    source_license: str | None = None
    source_attribution: str | None = None
    date_raw: str | None = None
    addressee_raw: str | None = None
    addressee_names: list[str] = Field(default_factory=list)
    place_written_raw: str | None = None
    original_language: str | None = None
    autograph_location: str | None = None
    first_publication: str | None = None
    original_text: str | None = None
    translation_text: str | None = None
    notes: str | None = None
    categories: list[str] = Field(default_factory=list)
    metadata_raw: dict[str, str] = Field(default_factory=dict)
    raw_html_path: str
    parse_warnings: list[str] = Field(default_factory=list)


class RawPageEnvelope(BaseModel):
    page_type: Literal["letters_index", "year_page", "correspondents_page", "letter_page"]
    source_url: str
    payload: dict
