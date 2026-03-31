from __future__ import annotations

import re

from bs4 import BeautifulSoup, Tag

from tl_pipeline.models.raw_models import RawLetterRecord


def parse_letter_page(html: str, source_url: str, raw_html_path: str, base_url: str) -> RawLetterRecord:
    del base_url
    soup = BeautifulSoup(html, "lxml")
    content = soup.select_one("div.mw-parser-output")
    title = soup.select_one("h1")
    if content is None or title is None:
        raise ValueError(f"letter page structure missing for {source_url}")
    metadata_raw = _parse_metadata_table(content)
    original_text, translation_text, text_warnings = _parse_text_and_translation(content)
    notes = _parse_notes_section(content)
    categories = [item.get_text(" ", strip=True) for item in soup.select("#catlinks a")]
    addressee_names = _extract_link_names_from_metadata_table(content, "Addressed to")
    source_letter_no = None
    match = re.search(r"Letter\s+([A-Za-z0-9]+)", title.get_text(" ", strip=True))
    if match:
        source_letter_no = match.group(1)
    return RawLetterRecord(
        page_title=title.get_text(" ", strip=True),
        source_letter_no=source_letter_no,
        source_url=source_url,
        source_project="Tchaikovsky Research",
        source_license="CC BY-NC-SA 4.0 unless otherwise noted",
        source_attribution="Tchaikovsky Research",
        date_raw=metadata_raw.get("Date"),
        addressee_raw=metadata_raw.get("Addressed to"),
        addressee_names=addressee_names,
        place_written_raw=metadata_raw.get("Where written"),
        original_language=metadata_raw.get("Language"),
        autograph_location=metadata_raw.get("Autograph Location"),
        first_publication=metadata_raw.get("Publication"),
        original_text=original_text,
        translation_text=translation_text,
        notes=notes,
        categories=categories,
        metadata_raw=metadata_raw,
        raw_html_path=raw_html_path,
        parse_warnings=text_warnings,
    )


def _parse_metadata_table(content: Tag) -> dict[str, str]:
    table = content.find("table", class_="wikitable")
    if table is None:
        return {}
    values: dict[str, str] = {}
    for row in table.find_all("tr"):
        header = row.find("th")
        cell = row.find("td")
        if header and cell:
            values[header.get_text(" ", strip=True)] = cell.get_text(" ", strip=True)
    return values


def _extract_link_names_from_metadata_table(content: Tag, label: str) -> list[str]:
    table = content.find("table", class_="wikitable")
    if table is None:
        return []
    for row in table.find_all("tr"):
        header = row.find("th")
        cell = row.find("td")
        if not header or not cell:
            continue
        if header.get_text(" ", strip=True) != label:
            continue
        return [anchor.get_text(" ", strip=True) for anchor in cell.select("a[href]") if anchor.get_text(" ", strip=True)]
    return []


def _parse_text_and_translation(content: Tag) -> tuple[str | None, str | None, list[str]]:
    section = content.find(id="Text_and_Translation")
    if section is None:
        return None, None, []
    table = None
    for sibling in section.parent.find_next_siblings():
        if getattr(sibling, "name", None) == "h2":
            break
        if getattr(sibling, "name", None) == "table" and "wikitable" in (sibling.get("class") or []):
            cells = sibling.select("td.lettertext")
            if cells:
                table = sibling
                break
    if table is None:
        return None, None, ["text and translation table not found"]
    cells = table.select("td.lettertext")
    original_text = _cell_text(cells[0]) if len(cells) >= 1 else None
    translation_text = _cell_text(cells[1]) if len(cells) >= 2 else None
    warnings: list[str] = []
    if translation_text is None:
        warnings.append("translation text missing")
    return original_text, translation_text, warnings


def _parse_notes_section(content: Tag) -> str | None:
    section = content.find(id="Notes_and_References")
    if section is None:
        return None
    chunks: list[str] = []
    for sibling in section.parent.find_next_siblings():
        if getattr(sibling, "name", None) == "h2":
            break
        text = sibling.get_text(" ", strip=True)
        if text:
            chunks.append(text)
    return "\n".join(chunks) or None


def _cell_text(cell: Tag) -> str | None:
    lines = list(cell.stripped_strings)
    if not lines:
        return None
    return "\n".join(lines).strip() or None
