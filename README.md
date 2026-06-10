# Novakid take-home — review dataset

**1,031 reviews** of Novakid's two iOS apps, fetched 2026-05-07 from Apple's public RSS feed at `itunes.apple.com/<country>/rss/customerreviews/...`. We queried 34 country storefronts; **26 returned reviews** (the rest are markets with no Novakid reviews yet).

No scraping, no auth, no ToS gymnastics — Apple ships this feed publicly. The fetcher script that produced it is in this folder (`fetch_reviews.py`), so the corpus is reproducible and auditable.

## Files

- `reviews.jsonl` — one review per line, JSON.
- `fetch_reviews.py` — the script that produced `reviews.jsonl`. Re-run anytime to refresh.

## Schema

```jsonc
{
  "review_id": "12345678901",
  "app": "novakid_main" | "novakid_jr",
  "country": "us",                  // 2-letter ISO storefront code
  "rating": 5,                      // 1..5
  "title": "Great app!",
  "body": "We love it...",
  "author": "anonymous_dad",
  "version": "10.4.2",
  "updated": "2026-04-21T12:34:56-07:00"
}
```

## Distribution

| Dimension | Spread |
|---|---|
| Apps | `novakid_main` (958) · `novakid_jr` (73) |
| Ratings | 5★ (722) · 4★ (83) · 3★ (33) · 2★ (42) · 1★ (151) |
| Countries | 26 with reviews (top: TR · SA · PL · IT · RU · FR · IL · ES · DE · RO) |
| Languages | English, Russian, Spanish, Polish, Turkish, Italian, French, Portuguese, German, Arabic, Hebrew, Chinese, Korean, Japanese — roughly 60% non-English |
| Body lengths | min 1 char · median 78 · max 1,137 |

## What this dataset is good at testing

- **Multilingual handling** — at least a dozen languages in real proportions.
- **Aggregation queries** — "what's the #1 complaint among 1-star reviewers?" is a real question over 151 reviews, not a toy.
- **Sentiment skew** — 5★ dominates; 1★ is the rich vein for problem detection.
- **Time + version filtering** — `updated` and `version` columns let you ask "what changed in v10.x?"
- **Cross-country comparison** — "do Turkish parents complain about different things than Spanish parents?" is answerable.

## What this dataset doesn't have

- **Trustpilot reviews.** Trustpilot's ToS prohibits automated collection and the site is behind AWS WAF; the only sanctioned route is the Trustpilot Business API (paid, scoped to your own business). We deliberately left Trustpilot out of this dataset — but the brief's *data-sourcing judgment* question asks how you'd bring it in, and we'll hand you an export if you decide it belongs in scope.
- **Google Play reviews.** Could be added with `google-play-scraper` (free, ~30 LOC). Listed as a bonus extension in the candidate brief.
