from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from tl_pipeline.models.normalized_models import NormalizedLetterRecord


DOCUMENT_TYPES = [
    ("letter", "Letter"),
    ("telegram", "Telegram"),
    ("visiting_card_note", "Visiting-card note"),
    ("newspaper_item", "Newspaper or journal item"),
    ("unknown", "Unknown"),
]


def export_sqlite(records: list[NormalizedLetterRecord], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if output_path.exists():
        output_path.unlink()
    connection = sqlite3.connect(output_path)
    try:
        _create_schema(connection)
        _populate_reference_tables(connection)
        _populate_letters(connection, records)
        _populate_meta(connection, records)
        connection.commit()
    finally:
        connection.close()


def _create_schema(connection: sqlite3.Connection) -> None:
    connection.executescript(
        """
        CREATE TABLE letters (
          id INTEGER PRIMARY KEY,
          source_letter_no TEXT,
          title TEXT,
          date_display TEXT,
          date_sort_start TEXT,
          date_sort_end TEXT,
          year INTEGER,
          month INTEGER,
          day INTEGER,
          old_style_date TEXT,
          new_style_date TEXT,
          recipient_raw TEXT,
          recipient_normalized TEXT,
          place_written_raw TEXT,
          place_written_normalized TEXT,
          original_language TEXT,
          document_type_raw TEXT,
          document_type_normalized TEXT,
          has_translation INTEGER NOT NULL DEFAULT 0,
          has_original_text INTEGER NOT NULL DEFAULT 0,
          has_facsimile INTEGER NOT NULL DEFAULT 0,
          translation_text TEXT,
          notes TEXT,
          autograph_location TEXT,
          first_publication TEXT,
          source_url TEXT NOT NULL,
          source_project TEXT NOT NULL,
          source_license TEXT,
          source_attribution TEXT,
          parse_warnings TEXT,
          created_at TEXT,
          updated_at TEXT
        );
        CREATE TABLE correspondents (
          id INTEGER PRIMARY KEY,
          name_normalized TEXT UNIQUE NOT NULL
        );
        CREATE TABLE letter_correspondents (
          letter_id INTEGER NOT NULL,
          correspondent_id INTEGER NOT NULL
        );
        CREATE TABLE places (
          id INTEGER PRIMARY KEY,
          name_normalized TEXT UNIQUE NOT NULL
        );
        CREATE TABLE languages (
          id INTEGER PRIMARY KEY,
          name TEXT UNIQUE NOT NULL
        );
        CREATE TABLE document_types (
          id INTEGER PRIMARY KEY,
          code TEXT UNIQUE NOT NULL,
          label TEXT NOT NULL
        );
        CREATE TABLE bookmarks (
          letter_id INTEGER PRIMARY KEY,
          created_at TEXT NOT NULL
        );
        CREATE TABLE history (
          id INTEGER PRIMARY KEY,
          letter_id INTEGER NOT NULL,
          viewed_at TEXT NOT NULL
        );
        CREATE TABLE app_meta (
          key TEXT PRIMARY KEY,
          value TEXT NOT NULL
        );
        CREATE INDEX idx_letters_year ON letters(year);
        CREATE INDEX idx_letters_recipient_normalized ON letters(recipient_normalized);
        CREATE INDEX idx_letters_place_written_normalized ON letters(place_written_normalized);
        CREATE INDEX idx_letters_has_translation ON letters(has_translation);
        CREATE INDEX idx_letters_has_original_text ON letters(has_original_text);
        CREATE INDEX idx_letters_has_facsimile ON letters(has_facsimile);
        CREATE INDEX idx_letters_date_sort_start ON letters(date_sort_start);
        """
    )
    try:
        connection.execute(
            """
            CREATE VIRTUAL TABLE letters_fts USING fts5(
              title,
              recipient_normalized,
              place_written_normalized,
              translation_text,
              notes,
              content='letters',
              content_rowid='id'
            );
            """
        )
    except sqlite3.OperationalError:
        pass


def _populate_reference_tables(connection: sqlite3.Connection) -> None:
    connection.executemany("INSERT INTO document_types(code, label) VALUES(?, ?)", DOCUMENT_TYPES)


def _populate_letters(connection: sqlite3.Connection, records: list[NormalizedLetterRecord]) -> None:
    correspondent_ids: dict[str, int] = {}
    place_ids: dict[str, int] = {}
    language_names: set[str] = set()
    for record in records:
        cursor = connection.execute(
            """
            INSERT INTO letters(
              source_letter_no, title, date_display, date_sort_start, date_sort_end, year, month, day,
              old_style_date, new_style_date, recipient_raw, recipient_normalized, place_written_raw,
              place_written_normalized, original_language, document_type_raw, document_type_normalized,
              has_translation, has_original_text, has_facsimile, translation_text, notes,
              autograph_location, first_publication, source_url, source_project, source_license,
              source_attribution, parse_warnings, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                record.source_letter_no,
                record.title,
                record.date_display,
                record.date_sort_start,
                record.date_sort_end,
                record.year,
                record.month,
                record.day,
                record.old_style_date,
                record.new_style_date,
                record.recipient_raw,
                record.recipient_normalized,
                record.place_written_raw,
                record.place_written_normalized,
                record.original_language,
                record.document_type_raw,
                record.document_type_normalized,
                int(record.has_translation),
                int(record.has_original_text),
                int(record.has_facsimile),
                record.translation_text,
                record.notes,
                record.autograph_location,
                record.first_publication,
                record.source_url,
                record.source_project,
                record.source_license,
                record.source_attribution,
                json.dumps(record.parse_warnings, ensure_ascii=False),
                record.created_at,
                record.updated_at,
            ),
        )
        letter_id = int(cursor.lastrowid)
        if record.original_language:
            language_names.add(record.original_language)
        for name in record.recipient_names:
            correspondent_id = _get_or_create(connection, "correspondents", "name_normalized", name, correspondent_ids)
            connection.execute(
                "INSERT INTO letter_correspondents(letter_id, correspondent_id) VALUES(?, ?)",
                (letter_id, correspondent_id),
            )
        if record.place_written_normalized:
            _get_or_create(connection, "places", "name_normalized", record.place_written_normalized, place_ids)
        try:
            connection.execute(
                """
                INSERT INTO letters_fts(rowid, title, recipient_normalized, place_written_normalized, translation_text, notes)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    letter_id,
                    record.title,
                    record.recipient_normalized,
                    record.place_written_normalized,
                    record.translation_text,
                    record.notes,
                ),
            )
        except sqlite3.OperationalError:
            pass
    connection.executemany("INSERT INTO languages(name) VALUES(?)", [(name,) for name in sorted(language_names)])


def _populate_meta(connection: sqlite3.Connection, records: list[NormalizedLetterRecord]) -> None:
    meta = {
        "source_project": "Tchaikovsky Research",
        "source_license": "CC BY-NC-SA 4.0 unless otherwise noted",
        "source_attribution": "Tchaikovsky Research",
        "letters_exported": str(len(records)),
    }
    connection.executemany("INSERT INTO app_meta(key, value) VALUES(?, ?)", list(meta.items()))


def _get_or_create(
    connection: sqlite3.Connection,
    table: str,
    column: str,
    value: str,
    cache: dict[str, int],
) -> int:
    if value in cache:
        return cache[value]
    connection.execute(f"INSERT OR IGNORE INTO {table}({column}) VALUES(?)", (value,))
    row = connection.execute(f"SELECT id FROM {table} WHERE {column} = ?", (value,)).fetchone()
    assert row is not None
    cache[value] = int(row[0])
    return cache[value]
