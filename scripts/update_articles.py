#!/usr/bin/env python3
"""Fetch the Medium RSS feed and inject the latest articles into index.html.

Runs locally or via the GitHub Action in .github/workflows/sync-articles.yml.
Standard library only — no dependencies.
"""
import html as h
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

FEED_URL = "https://medium.com/feed/@anniyanvr"
MAX_ARTICLES = 6
START = "<!-- ARTICLES:START -->"
END = "<!-- ARTICLES:END -->"

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "index.html"


def fetch(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (landing-page-sync)"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read()


def clean_text(raw: str, limit: int = 170) -> str:
    text = re.sub(r"<[^>]+>", " ", raw or "")
    text = h.unescape(text)
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) > limit:
        text = text[:limit].rsplit(" ", 1)[0] + "…"
    return text


def format_date(raw: str) -> str:
    try:
        return datetime.strptime(raw.strip(), "%a, %d %b %Y %H:%M:%S %Z").strftime("%d %b %Y")
    except ValueError:
        return ""


def build_block(items) -> str:
    if not items:
        cards = (
            '      <div class="card article-card placeholder reveal">\n'
            '        <div class="article-date">Coming soon</div>\n'
            '        <h3>First article in progress</h3>\n'
            '        <p>Articles on AI agents, engineering challenges and fitness are on the way.</p>\n'
            '      </div>\n'
        )
    else:
        cards = []
        for item in items:
            title = h.escape((item.findtext("title") or "").strip())
            link = (item.findtext("link") or "").split("?")[0]
            desc = h.escape(clean_text(item.findtext("description") or ""))
            date = format_date(item.findtext("pubDate") or "")
            cards.append(
                f'      <a class="card article-card reveal" href="{link}" target="_blank" rel="noopener">\n'
                f'        <div class="article-date">{date}</div>\n'
                f'        <h3>{title}</h3>\n'
                f'        <p>{desc}</p>\n'
                f'        <span class="read-more">Read on Medium →</span>\n'
                f'      </a>'
            )
        cards = "\n".join(cards)
    return f"{START}\n    <div class=\"grid-3 articles-grid\">\n{cards}\n    </div>\n    {END}"


def main() -> int:
    try:
        data = fetch(FEED_URL)
        root = ET.fromstring(data)
        items = root.findall("./channel/item")[:MAX_ARTICLES]
    except Exception as exc:  # network or parse failure — keep existing block
        print(f"warning: could not fetch feed ({exc}); leaving articles unchanged", file=sys.stderr)
        return 0

    block = build_block(items)
    source = INDEX.read_text(encoding="utf-8")
    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.DOTALL)
    if not pattern.search(source):
        print("error: markers not found in index.html", file=sys.stderr)
        return 1
    INDEX.write_text(pattern.sub(block, source, count=1), encoding="utf-8")
    print(f"updated index.html with {len(items)} article(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())