from __future__ import annotations

from collections import Counter
from pathlib import Path

from tl_pipeline.models.normalized_models import NormalizedLetterRecord
from tl_pipeline.storage.files import write_text


def write_review_reports(records: list[NormalizedLetterRecord], output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    _write_list_report(output_dir / "missing_dates.md", "Letters Missing Dates", [r for r in records if not r.date_display])
    _write_list_report(output_dir / "missing_recipients.md", "Letters Missing Recipients", [r for r in records if not r.recipient_normalized])
    _write_list_report(
        output_dir / "missing_translation_text.md",
        "Letters Missing Translation Text",
        [r for r in records if r.has_translation and not r.translation_text],
    )
    duplicates = [
        (value, count)
        for value, count in Counter(r.source_letter_no for r in records if r.source_letter_no).items()
        if count > 1
    ]
    write_text(output_dir / "duplicate_source_letter_no.md", _render_duplicate_report("Duplicate Source Letter Numbers", duplicates))
    _write_list_report(output_dir / "parse_warnings.md", "Letters With Parse Warnings", [r for r in records if r.parse_warnings], include_warnings=True)


def _write_list_report(
    path: Path,
    title: str,
    records: list[NormalizedLetterRecord],
    include_warnings: bool = False,
) -> None:
    lines = [f"# {title}", "", f"Count: {len(records)}", ""]
    for record in records:
        lines.append(f"- {record.title} | {record.source_url}")
        if include_warnings and record.parse_warnings:
            lines.append(f"  warnings: {'; '.join(record.parse_warnings)}")
    write_text(path, "\n".join(lines) + "\n")


def _render_duplicate_report(title: str, duplicates: list[tuple[str, int]]) -> str:
    lines = [f"# {title}", "", f"Count: {len(duplicates)}", ""]
    for value, count in sorted(duplicates):
        lines.append(f"- {value}: {count}")
    return "\n".join(lines) + "\n"
