"""Parse one HTML page without following its links."""

from dataclasses import dataclass
from urllib.parse import urljoin, urlsplit

import requests
from bs4 import BeautifulSoup


@dataclass
class PageInfo:
    title: str
    links: list[str]

    @property
    def count(self) -> int:
        return len(self.links)


def _http_url(base: str, href: str) -> str | None:
    href = href.strip()
    if not href or href.startswith("#"):
        return None
    try:
        original = urlsplit(href)
        if original.scheme and not original.netloc:
            return None
        url = urljoin(base, href)
        parts = urlsplit(url)
        if parts.scheme not in {"http", "https"} or not parts.hostname:
            return None
        if any(c.isspace() for c in parts.netloc):
            return None
        # Accessing port validates its syntax and range.
        _ = parts.port
    except ValueError:
        return None
    return url


def parse_html(html: str | bytes, base_url: str) -> PageInfo:
    """Extract links in document order, ignoring empty and fragment-only targets."""
    soup = BeautifulSoup(html, "html.parser")
    title = soup.title.get_text(strip=True) if soup.title else ""
    links: dict[str, None] = {}
    for anchor in soup.find_all("a", href=True):
        url = _http_url(base_url, anchor["href"])
        if url:
            links[url] = None
    return PageInfo(title, list(links))


class WebInfoExtractor:
    def __init__(self, timeout: float = 10.0) -> None:
        self.timeout = timeout

    def extract(self, url: str) -> PageInfo:
        """Fetch a page and resolve relative links against the final response URL."""
        try:
            response = requests.get(url, timeout=self.timeout)
            response.raise_for_status()
        except requests.RequestException as exc:
            raise RuntimeError(f"Could not fetch page: {exc}") from exc
        return parse_html(response.content, response.url)
