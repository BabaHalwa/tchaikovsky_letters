from __future__ import annotations

from urllib.parse import urljoin

from bs4 import BeautifulSoup


def parse_correspondents_page(html: str, base_url: str) -> tuple[list[str], str | None]:
    soup = BeautifulSoup(html, "lxml")
    urls: list[str] = []
    next_page: str | None = None
    for anchor in soup.select("div.mw-category a[href]"):
        href = anchor.get("href", "")
        if href.startswith("/pages/") and "/pages/Category:" not in href:
            urls.append(urljoin(base_url, href))
    for anchor in soup.select("a[href]"):
        if anchor.get_text(" ", strip=True).lower() == "next page":
            next_page = urljoin(base_url, anchor.get("href", ""))
            break
    return list(dict.fromkeys(urls)), next_page
