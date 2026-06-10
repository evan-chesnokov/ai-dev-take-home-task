"""Fetch Novakid App Store reviews across countries via Apple's public RSS.

No auth, no scraping. Apple's iTunes Store RSS exposes reviews per
(app_id, country, page). Each page returns up to 50 entries; the first entry
is the feed metadata, the rest are reviews.
"""
from __future__ import annotations

import json
import time
import urllib.request
import urllib.error
from pathlib import Path

APP_IDS = {
    "novakid_main": 1475232382,
    "novakid_jr": 6738578868,
}

COUNTRIES = [
    "us", "gb", "es", "pl", "tr", "ru", "de", "fr",
    "it", "br", "mx", "ar", "cl", "co", "pt", "nl",
    "se", "no", "fi", "dk", "cz", "sk", "hu", "ro",
    "gr", "ua", "il", "kr", "jp", "tw", "hk", "sa",
    "ae", "in",
]

MAX_PAGES = 10
OUT_PATH = Path(__file__).parent / "reviews.jsonl"


def fetch_page(app_id: int, country: str, page: int) -> list[dict]:
    url = (
        f"https://itunes.apple.com/{country}/rss/customerreviews/"
        f"page={page}/id={app_id}/sortBy=mostRecent/json"
    )
    req = urllib.request.Request(url, headers={"User-Agent": "novakid-takehome-validator/0.1"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            payload = json.load(r)
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, json.JSONDecodeError) as exc:
        print(f"  !! {country} p{page}: {exc}")
        return []

    entries = payload.get("feed", {}).get("entry", []) or []
    if isinstance(entries, dict):
        entries = [entries]
    # First entry is feed metadata when there are reviews; keep only review-shaped entries.
    return [e for e in entries if "im:rating" in e]


def normalize(entry: dict, app_label: str, country: str) -> dict:
    return {
        "review_id": entry.get("id", {}).get("label"),
        "app": app_label,
        "country": country,
        "rating": int(entry.get("im:rating", {}).get("label", 0)),
        "title": entry.get("title", {}).get("label", "") or "",
        "body": entry.get("content", {}).get("label", "") or "",
        "author": entry.get("author", {}).get("name", {}).get("label", "") or "",
        "version": entry.get("im:version", {}).get("label", "") or "",
        "updated": entry.get("updated", {}).get("label", "") or "",
    }


def main() -> None:
    seen_ids: set[str] = set()
    out = OUT_PATH.open("w")
    total = 0
    for app_label, app_id in APP_IDS.items():
        for country in COUNTRIES:
            country_count = 0
            for page in range(1, MAX_PAGES + 1):
                entries = fetch_page(app_id, country, page)
                if not entries:
                    break
                for entry in entries:
                    review = normalize(entry, app_label, country)
                    if not review["review_id"] or review["review_id"] in seen_ids:
                        continue
                    seen_ids.add(review["review_id"])
                    out.write(json.dumps(review, ensure_ascii=False) + "\n")
                    country_count += 1
                    total += 1
                if len(entries) < 50:
                    break
                time.sleep(0.2)
            print(f"  {app_label} {country}: {country_count}")
    out.close()
    print(f"\nTotal unique reviews: {total}")


if __name__ == "__main__":
    main()
