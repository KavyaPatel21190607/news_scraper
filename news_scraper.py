#!/usr/bin/env python3
"""news_scraper.py

Simple web scraper that fetches headlines from a news website
using requests + BeautifulSoup and saves them to a .txt file.

Usage examples:
  python news_scraper.py                       # uses default Reuters URL
  python news_scraper.py --url https://www.bbc.com/news --limit 20
  python news_scraper.py --output headlines.txt
"""
from __future__ import annotations

import argparse
import sys
from typing import List

import requests
from bs4 import BeautifulSoup
import re


USER_AGENT = "Mozilla/5.0 (compatible; NewsScraper/1.0; +https://example.com)"


def fetch_html(url: str, timeout: int = 10) -> str:
    headers = {"User-Agent": USER_AGENT}
    resp = requests.get(url, headers=headers, timeout=timeout)
    resp.raise_for_status()
    return resp.text


def extract_headlines(html: str, limit: int | None = None) -> List[str]:
    soup = BeautifulSoup(html, "html.parser")

    # Collect candidate tags that often contain headlines
    tags = soup.find_all(["h1", "h2", "h3", "title"])

    seen: set[str] = set()
    headlines: list[str] = []

    def add_text(text: str) -> None:
        text = (text or "").strip()
        if not text or len(text) < 5:
            return
        text = " ".join(text.split())
        if text in seen:
            return
        seen.add(text)
        headlines.append(text)

    for tag in tags:
        add_text(tag.get_text(separator=" "))
        if limit and len(headlines) >= limit:
            return headlines[:limit]

    # If not enough, first try common headline anchor selectors (site-specific patterns)
    if not limit or len(headlines) < limit:
        selectors = [
            "a.storylink",
            "a.titlelink",
            "a.gs-c-promo-heading__title",
            "a.media__link",
            "a[data-testid*='heading']",
            "a[href*='/news/']",
        ]
        for sel in selectors:
            for a in soup.select(sel):
                add_text(a.get_text(separator=" "))
                if limit and len(headlines) >= limit:
                    break
            if limit and len(headlines) >= limit:
                break

    # Fallback: look through all anchors and use heuristics
    if not limit or len(headlines) < limit:
        anchors = soup.find_all("a")
        for a in anchors:
            text = a.get_text(separator=" ")
            # prefer anchors with class or data attributes that indicate headlines
            cls = a.get("class")
            data_attrs = " ".join(k for k in (a.attrs or {}) if k.startswith("data-"))
            combined = " ".join(x for x in ([" ".join(cls) if cls else "", data_attrs]))
            if combined:
                if re.search(r"(title|headline|story|promo|link|heading)", combined, re.I):
                    add_text(text)
            else:
                # fallback: anchors with meaningful text and non-anchor href
                href = a.get("href") or ""
                if href and len(text) > 20 and not href.startswith("#"):
                    add_text(text)

            if limit and len(headlines) >= limit:
                break

    return headlines[:limit] if limit else headlines


def save_headlines(headlines: List[str], output_path: str) -> None:
    with open(output_path, "w", encoding="utf-8") as f:
        for h in headlines:
            f.write(h + "\n")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Scrape top headlines from a news site")
    # Use a simple, scrape-friendly site as the default so users get output out-of-the-box
    parser.add_argument("--url", default="https://news.ycombinator.com/", help="The URL to scrape")
    parser.add_argument("--output", default="headlines.txt", help="Output .txt file path")
    parser.add_argument("--limit", type=int, default=25, help="Maximum number of headlines to save")
    args = parser.parse_args(argv)

    try:
        html = fetch_html(args.url)
    except requests.exceptions.HTTPError as e:
        # Provide more helpful guidance for common HTTP errors like 401/403
        status = None
        if hasattr(e, "response") and e.response is not None:
            status = e.response.status_code
        print(f"Error fetching URL {args.url}: {e}")
        if status in (401, 403):
            print("The site appears to block automated requests (HTTP 401/403). Try a different URL with --url, or set up site-specific headers/cookies.")
        return 2
    except Exception as e:
        print(f"Error fetching URL {args.url}: {e}")
        return 2

    headlines = extract_headlines(html, limit=args.limit)

    if not headlines:
        print("No headlines found. You may need to adjust parsing or try another site.")
        return 1

    save_headlines(headlines, args.output)
    print(f"Saved {len(headlines)} headlines to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
