from __future__ import annotations

from urllib.parse import urljoin

from bs4 import BeautifulSoup

from tl_pipeline.models.raw_models import DiscoveryManifest, SourceLink


LIST_LABELS = {
    "Correspondents": "correspondents",
    "Letters with Texts": "letters_with_texts",
    "Letters without Texts": "letters_without_texts",
    "Letters with Translations": "letters_with_translations",
    "Letters with Facsimiles": "letters_with_facsimiles",
    "Dates unknown": "dates_unknown",
}


def parse_letters_index(html: str, source_url: str, base_url: str) -> DiscoveryManifest:
    soup = BeautifulSoup(html, "lxml")
    content = soup.select_one("div.mw-parser-output")
    if content is None:
        raise ValueError("letters index content not found")
    list_pages: list[SourceLink] = []
    stats_text: list[str] = []
    for paragraph in content.find_all(["p", "ul"], recursive=False):
        text = paragraph.get_text(" ", strip=True)
        if any(token in text for token in ["5,374 known letters", "5,330 letters", "4,725 letters already"]):
            stats_text.append(text)
    for anchor in content.select("a[href]"):
        label = anchor.get_text(" ", strip=True)
        href = anchor.get("href", "")
        if not href.startswith("/pages/"):
            continue
        if label.isdigit() or label in LIST_LABELS:
            link_type = "year" if label.isdigit() else LIST_LABELS[label]
            list_pages.append(SourceLink(label=label, url=urljoin(base_url, href), link_type=link_type))
    deduped = {(link.label, link.url): link for link in list_pages}
    return DiscoveryManifest(source_url=source_url, stats_text=stats_text, list_pages=list(deduped.values()))
