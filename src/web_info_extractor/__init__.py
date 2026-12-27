import argparse

from .extractor import PageInfo, WebInfoExtractor, parse_html

__all__ = ["PageInfo", "WebInfoExtractor", "parse_html"]


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract a title and HTTP links.")
    parser.add_argument("url", help="HTTP or HTTPS page URL")
    args = parser.parse_args()
    try:
        page = WebInfoExtractor().extract(args.url)
    except RuntimeError as exc:
        parser.exit(1, f"{exc}\n")
    print(f"Title: {page.title}")
    print(f"Links: {page.count}")
    for link in page.links:
        print(f"- {link}")
