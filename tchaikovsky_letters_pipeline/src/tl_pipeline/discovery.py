from __future__ import annotations

import logging
from pathlib import Path

from tl_pipeline.config import Settings
from tl_pipeline.http import HttpClient
from tl_pipeline.models.raw_models import DiscoveryManifest, SourceLink
from tl_pipeline.parsers.correspondents_page import parse_correspondents_page
from tl_pipeline.parsers.letters_index import parse_letters_index
from tl_pipeline.parsers.year_page import parse_year_page_letter_urls
from tl_pipeline.storage.files import write_json

LOGGER = logging.getLogger(__name__)


def run_discovery(
    settings: Settings,
    client: HttpClient,
    output_path: Path,
    limit: int | None = None,
    force: bool = False,
) -> DiscoveryManifest:
    letters_response = client.get_text(settings.letters_url, settings.raw_dir / "index", force=force)
    manifest = parse_letters_index(letters_response.text, settings.letters_url, settings.base_url)
    list_pages = manifest.list_pages[:limit] if limit else manifest.list_pages
    letter_urls: list[str] = []
    correspondent_urls: list[str] = []
    for link in list_pages:
        LOGGER.info("discovering from %s (%s)", link.label, link.link_type)
        response = client.get_text(link.url, settings.raw_dir / "lists", force=force)
        if link.link_type == "year" or link.link_type.startswith("letters_with") or link.link_type == "dates_unknown":
            letter_urls.extend(parse_year_page_letter_urls(response.text, settings.base_url))
        elif link.link_type == "correspondents":
            correspondent_urls.extend(_walk_correspondent_pages(client, settings, link, force=force, limit=limit))
    manifest.letter_urls = list(dict.fromkeys(letter_urls))
    manifest.correspondent_urls = list(dict.fromkeys(correspondent_urls))
    write_json(output_path, manifest.model_dump(mode="json"))
    return manifest


def _walk_correspondent_pages(
    client: HttpClient,
    settings: Settings,
    start_link: SourceLink,
    force: bool,
    limit: int | None,
) -> list[str]:
    urls: list[str] = []
    current = start_link.url
    visited: set[str] = set()
    pages_seen = 0
    while current and current not in visited:
        visited.add(current)
        pages_seen += 1
        if limit and pages_seen > limit:
            break
        response = client.get_text(current, settings.raw_dir / "lists", force=force)
        people, next_page = parse_correspondents_page(response.text, settings.base_url)
        urls.extend(people)
        current = next_page
    return urls
