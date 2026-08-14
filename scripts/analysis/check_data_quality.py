"""
Quick data-quality check: counts articles with missing or suspiciously
short body text after scraping. Run this after 02_scrape_body.py.
"""
import json

INPUT_FILE = "kwayedza_articles_full.json"

with open(INPUT_FILE, "r", encoding="utf-8") as f:
    articles = json.load(f)

empty = [a for a in articles if not a.get("body") or len(a["body"].strip()) == 0]
short = [a for a in articles if a.get("body") and len(a["body"]) < 100]

print(f"Total: {len(articles)}")
print(f"Empty bodies: {len(empty)}")
print(f"Suspiciously short (<100 chars): {len(short)}")
