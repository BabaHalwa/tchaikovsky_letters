# Tchaikovsky Letters Pipeline

This project builds a local preprocessing pipeline for an offline Flutter reader app. It crawls the Tchaikovsky Research letters catalogue, preserves the source taxonomy and attribution metadata, normalizes selected fields conservatively, and exports an on-device SQLite database plus review artifacts.

The mobile app is out of scope. This repository only handles ingestion, normalization, export, and QA review output so the future Android app can ship with no network dependency.

## Source and scope

The pipeline is based on the `Letters` section of Tchaikovsky Research:

- Base page: <https://en.tchaikovsky-research.net/pages/Letters>
- Source taxonomy preserved first: years, correspondents, letters with texts, letters without texts, letters with translations, letters with facsimiles
- Source claims preserved in metadata: 5,374 known letters, 379 correspondents, 5,330 original texts, 4,725 English translations
- License preserved in exports: CC BY-NC-SA 4.0 unless otherwise noted

The code keeps raw source values alongside normalized values, avoids inventing missing data, and emits warnings when confidence is low.

## Project layout

```text
tchaikovsky_letters_pipeline/
  README.md
  pyproject.toml
  .env.example
  src/tl_pipeline/
  data/
  tests/
```

## Setup

1. Create a virtual environment with Python 3.11+.
2. Install dependencies:

```bash
pip install -e .[dev]
```

3. Copy `.env.example` to `.env` if you want to override defaults.

## CLI usage

```bash
python -m tl_pipeline.cli discover
python -m tl_pipeline.cli fetch
python -m tl_pipeline.cli parse
python -m tl_pipeline.cli normalize
python -m tl_pipeline.cli export
python -m tl_pipeline.cli review
python -m tl_pipeline.cli all
```

Useful flags:

- `--limit`
- `--force`
- `--delay`
- `--verbose`
- `--input`
- `--output`

## Data flow

1. `discover` reads the live `Letters` page, captures year/list/category entry points, follows paginated category pages where needed, and writes discovered URLs to `data/parsed/discovery.json`.
2. `fetch` downloads HTML into `data/raw/` with caching.
3. `parse` turns raw HTML into per-letter JSON records under `data/parsed/letters/`.
4. `normalize` produces app-oriented records under `data/normalized/`.
5. `export` writes SQLite, CSV, and JSON exports to `data/exports/`.
6. `review` generates markdown QA reports in `data/review/`.

## Extracted fields

The parser extracts, where available:

- source letter number from the page title
- date display text
- addressed to
- place written
- original language
- autograph location
- first publication
- English translation text
- original text presence
- notes and references
- source categories
- source URL, attribution, project name, and license

## Normalized fields

The pipeline currently normalizes:

- dates into display, old-style/new-style components, and sort bounds
- recipient names into conservative cleaned forms
- place names into conservative cleaned forms
- document types into `letter`, `telegram`, `visiting_card_note`, `newspaper_item`, or `unknown`

If a transformation is uncertain, the raw value is preserved and a warning is emitted instead of guessing.

## Attribution and license preservation

Every normalized and exported letter retains:

- `source_url`
- `source_project`
- `source_license`
- `source_attribution`

The SQLite `app_meta` table also stores source project and license metadata for offline attribution in the app.

## Known limitations

- The current parser is implemented against the live MediaWiki structure inspected during development and tested with a real saved `Letter_1` fixture. More edge cases will likely appear across all letters.
- Date normalization is conservative and does not attempt full scholarly calendar inference beyond safe parsing.
- Correspondents category pages are discovered and stored, but the initial normalization path prefers names found directly on letter pages.

## Testing

```bash
pytest
```

Tests cover date normalization, document type normalization, recipient normalization helpers, and parsing against a real saved letter HTML sample.
