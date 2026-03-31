from __future__ import annotations

from urllib.parse import urljoin

from bs4 import BeautifulSoup


def parse_year_page_letter_urls(html: str, base_url: str) -> list[str]:
    soup = BeautifulSoup(html, "lxml")
    urls: list[str] = []
    for anchor in soup.select("div.mw-parser-output a[href]"):
        href = anchor.get("href", "")
        if "/pages/Letter_" in href:
            urls.append(urljoin(base_url, href))
    return list(dict.fromkeys(urls))
