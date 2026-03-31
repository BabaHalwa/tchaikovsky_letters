from __future__ import annotations

import argparse
from datetime import UTC, datetime
from pathlib import Path

from tl_pipeline.config import load_settings
from tl_pipeline.discovery import run_discovery
from tl_pipeline.export.csv_export import export_csv
from tl_pipeline.export.json_export import export_json
from tl_pipeline.export.sqlite_export import export_sqlite
from tl_pipeline.http import HttpClient
from tl_pipeline.logging_utils import configure_logging
from tl_pipeline.models.normalized_models import NormalizedLetterRecord
from tl_pipeline.models.raw_models import DiscoveryManifest, RawLetterRecord
from tl_pipeline.normalize.dates import normalize_date
from tl_pipeline.normalize.document_types import normalize_document_type
from tl_pipeline.normalize.names import normalize_recipient_list, normalize_recipient_name
from tl_pipeline.normalize.places import normalize_place_name
from tl_pipeline.parsers.letter_page import parse_letter_page
from tl_pipeline.review.reports import write_review_reports
from tl_pipeline.storage.files import read_json, read_text, write_json


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    configure_logging(args.verbose)
    settings = load_settings()
    client = HttpClient(settings, delay_override=args.delay)
    if args.command == "discover":
        _run_discover(args, settings, client)
    elif args.command == "fetch":
        _run_fetch(args, settings, client)
    elif args.command == "parse":
        _run_parse(args, settings)
    elif args.command == "normalize":
        _run_normalize(args, settings)
    elif args.command == "export":
        _run_export(args, settings)
    elif args.command == "review":
        _run_review(args, settings)
    elif args.command == "all":
        _run_discover(args, settings, client)
        _run_fetch(args, settings, client)
        _run_parse(args, settings)
        _run_normalize(args, settings)
        _run_export(args, settings)
        _run_review(args, settings)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python -m tl_pipeline.cli")
    parser.add_argument("command", choices=["discover", "fetch", "parse", "normalize", "export", "review", "all"])
    parser.add_argument("--limit", type=int)
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--delay", type=float)
    parser.add_argument("--verbose", action="store_true")
    parser.add_argument("--input", type=Path)
    parser.add_argument("--output", type=Path)
    return parser


def _run_discover(args: argparse.Namespace, settings, client: HttpClient) -> None:
    output = args.output or settings.parsed_dir / "discovery.json"
    run_discovery(settings, client, output, limit=args.limit, force=args.force)


def _run_fetch(args: argparse.Namespace, settings, client: HttpClient) -> None:
    discovery_path = args.input or settings.parsed_dir / "discovery.json"
    manifest = DiscoveryManifest.model_validate(read_json(discovery_path))
    letter_urls = manifest.letter_urls[: args.limit] if args.limit else manifest.letter_urls
    for url in letter_urls:
        client.get_text(url, settings.raw_dir / "letters", force=args.force)


def _run_parse(args: argparse.Namespace, settings) -> None:
    letters_dir = settings.raw_dir / "letters"
    output_dir = args.output or settings.parsed_dir / "letters"
    output_dir.mkdir(parents=True, exist_ok=True)
    html_paths = sorted(letters_dir.glob("*.html"))
    if args.limit:
        html_paths = html_paths[: args.limit]
    parsed_paths: list[str] = []
    for path in html_paths:
        html = read_text(path)
        source_url = _source_url_from_cache_name(path.name)
        record = parse_letter_page(html, source_url, str(path), settings.base_url)
        output_path = output_dir / f"{record.source_letter_no or path.stem}.json"
        write_json(output_path, record.model_dump(mode="json"))
        parsed_paths.append(str(output_path))
    write_json(settings.parsed_dir / "parsed_letters_manifest.json", {"files": parsed_paths})


def _run_normalize(args: argparse.Namespace, settings) -> None:
    parsed_dir = Path(args.input) if args.input else settings.parsed_dir / "letters"
    output_dir = args.output or settings.normalized_dir
    output_dir.mkdir(parents=True, exist_ok=True)
    json_paths = sorted(parsed_dir.glob("*.json"))
    if args.limit:
        json_paths = json_paths[: args.limit]
    records: list[NormalizedLetterRecord] = []
    for path in json_paths:
        raw = RawLetterRecord.model_validate(read_json(path))
        normalized = _normalize_letter(raw)
        write_json(output_dir / f"{normalized.source_letter_no or path.stem}.json", normalized.model_dump(mode="json"))
        records.append(normalized)
    export_json(records, output_dir / "normalized_letters.json")


def _run_export(args: argparse.Namespace, settings) -> None:
    normalized_path = args.input or settings.normalized_dir / "normalized_letters.json"
    records = [NormalizedLetterRecord.model_validate(item) for item in read_json(normalized_path)]
    if args.limit:
        records = records[: args.limit]
    export_sqlite(records, settings.exports_dir / "tchaikovsky_letters.db")
    export_json(records, settings.exports_dir / "normalized_letters.json")
    export_csv(records, settings.exports_dir / "normalized_letters.csv")


def _run_review(args: argparse.Namespace, settings) -> None:
    normalized_path = args.input or settings.normalized_dir / "normalized_letters.json"
    records = [NormalizedLetterRecord.model_validate(item) for item in read_json(normalized_path)]
    write_review_reports(records, args.output or settings.review_dir)


def _normalize_letter(raw: RawLetterRecord) -> NormalizedLetterRecord:
    now = datetime.now(UTC).replace(microsecond=0).isoformat()
    normalized_date = normalize_date(raw.date_raw)
    recipient_names = normalize_recipient_list(raw.addressee_names)
    recipient_normalized = "; ".join(recipient_names) if recipient_names else normalize_recipient_name(raw.addressee_raw)
    parse_warnings = list(raw.parse_warnings) + normalized_date.warnings
    has_translation = bool(raw.translation_text) or "Letters with Translations" in raw.categories
    has_original_text = bool(raw.original_text) or "Letters with Texts" in raw.categories
    has_facsimile = "Letters with Facsimiles" in raw.categories
    document_type_raw = " ".join([raw.page_title, *(raw.categories or [])])
    return NormalizedLetterRecord(
        source_letter_no=raw.source_letter_no,
        title=raw.page_title,
        date_display=normalized_date.date_display,
        date_sort_start=normalized_date.date_sort_start,
        date_sort_end=normalized_date.date_sort_end,
        year=normalized_date.year,
        month=normalized_date.month,
        day=normalized_date.day,
        old_style_date=normalized_date.old_style_date,
        new_style_date=normalized_date.new_style_date,
        recipient_raw=raw.addressee_raw,
        recipient_normalized=recipient_normalized,
        recipient_names=recipient_names,
        place_written_raw=raw.place_written_raw,
        place_written_normalized=normalize_place_name(raw.place_written_raw),
        original_language=raw.original_language,
        document_type_raw=document_type_raw,
        document_type_normalized=normalize_document_type(document_type_raw),
        has_translation=has_translation,
        has_original_text=has_original_text,
        has_facsimile=has_facsimile,
        translation_text=raw.translation_text,
        notes=raw.notes,
        autograph_location=raw.autograph_location,
        first_publication=raw.first_publication,
        source_url=raw.source_url,
        source_project=raw.source_project,
        source_license=raw.source_license,
        source_attribution=raw.source_attribution,
        parse_warnings=parse_warnings,
        created_at=now,
        updated_at=now,
    )


def _source_url_from_cache_name(filename: str) -> str:
    stem = Path(filename).stem
    slug = stem.rsplit("_", 1)[0]
    return f"https://en.tchaikovsky-research.net/pages/{slug}"


if __name__ == "__main__":
    main()
