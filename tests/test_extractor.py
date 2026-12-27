import sys
from unittest.mock import Mock

import pytest
import requests

from web_info_extractor import WebInfoExtractor, main, parse_html

BASE = "https://example.com/guide/start.html"


def test_relative_links_keep_first_occurrence():
    page = parse_html(
        """
        <title>  示例 &amp; Docs  </title>
        <a href="../docs">Docs</a>
        <a href=" //other.org/ ">Other</a>
        <a href="https://example.com/docs">Again</a>
        <a href="next?q=1&amp;x=2#part">Next</a>
        <a href="http://example.com/docs">HTTP</a>
        """,
        BASE,
    )
    assert page.title == "示例 & Docs"
    assert page.links == [
        "https://example.com/docs",
        "https://other.org/",
        "https://example.com/guide/next?q=1&x=2#part",
        "http://example.com/docs",
    ]
    assert page.count == 4


def test_missing_title_does_not_hide_links():
    page = parse_html('<a href="/hello">Hello</a>', BASE)
    assert page.title == ""
    assert page.links == ["https://example.com/hello"]


@pytest.mark.parametrize(
    "target",
    [
        "",
        "   ",
        "#top",
        "mailto:x@example.com",
        "javascript:void(0)",
        "ftp://files.example.com",
        "https://",
        "http://[bad",
        "https://bad host/path",
        "https://example.com:70000",
        "https://:8080/",
    ],
)
def test_no_usable_links(target):
    page = parse_html(f'<a>missing</a><a href="{target}">skip</a>', BASE)
    assert page.links == []
    assert page.count == 0


@pytest.fixture
def get(monkeypatch):
    fake = Mock()
    monkeypatch.setattr(requests, "get", fake)
    fake.return_value.url = "https://final.example.org/path/"
    fake.return_value.content = b'<title>Final</title><a href="next">Next</a>'
    return fake


def test_fetch_uses_timeout_and_redirect_target(get):
    page = WebInfoExtractor(timeout=2.5).extract(BASE)
    get.assert_called_once_with(BASE, timeout=2.5)
    get.return_value.raise_for_status.assert_called_once_with()
    assert page.title == "Final"
    assert page.links == ["https://final.example.org/path/next"]


def test_http_error_keeps_cause(get):
    error = requests.HTTPError("404 Not Found")
    get.return_value.raise_for_status.side_effect = error
    with pytest.raises(RuntimeError, match="404 Not Found") as caught:
        WebInfoExtractor().extract(BASE)
    assert caught.value.__cause__ is error


def test_cli_prints_result(get, monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["web-info-extractor", BASE])
    main()
    get.assert_called_once_with(BASE, timeout=10.0)
    assert capsys.readouterr().out.splitlines() == [
        "Title: Final",
        "Links: 1",
        "- https://final.example.org/path/next",
    ]


def test_cli_timeout_reports_error(get, monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["web-info-extractor", BASE])
    get.side_effect = requests.Timeout("timed out")
    with pytest.raises(SystemExit) as caught:
        main()
    assert caught.value.code == 1
    output = capsys.readouterr()
    assert output.out == ""
    assert "Could not fetch page: timed out" in output.err
