"""
Step 1: Scrape article metadata (title, link, categories) from Kwayedza's
RSS feed via Herald Online, paginating through ?paged=N.

Includes retry-on-failure and periodic progress saves, since this pulls
several hundred pages over a slow connection.

Output: kwayedza_articles.json — list of {title, link, categories}
Next step: 02_scrape_body.py fetches full article text for each entry.
"""
import time
import requests
import xml.etree.ElementTree as ET
import json

BASE_FEED = "https://www.heraldonline.co.zw/category/kwayedza/feed/"
OUTPUT_FILE = "kwayedza_articles.json"
SAFETY_PAGE_CAP = 250  # stop even if the feed somehow doesn't run dry

session = requests.Session()
session.headers.update({"User-Agent": "Mozilla/5.0"})

all_articles = []
page = 1

while True:
    url = BASE_FEED if page == 1 else f"{BASE_FEED}?paged={page}"

    try:
        resp = session.get(url, timeout=15)
    except requests.exceptions.RequestException as e:
        print(f"Page {page}: request failed ({e}), retrying once...")
        time.sleep(5)
        try:
            resp = session.get(url, timeout=15)
        except requests.exceptions.RequestException as e2:
            print(f"Page {page}: retry failed too ({e2}), stopping")
            break

    if resp.status_code != 200:
        print(f"Page {page}: status {resp.status_code}, stopping")
        break

    root = ET.fromstring(resp.content)
    items = root.findall(".//item")

    if not items:
        print(f"Page {page}: no items, reached the end")
        break

    for item in items:
        title = item.find("title").text
        link = item.find("link").text.strip()
        categories = [c.text for c in item.findall("category")]
        all_articles.append({"title": title, "link": link, "categories": categories})

    print(f"Page {page}: {len(items)} articles (total so far: {len(all_articles)})")
    page += 1

    if page % 20 == 0:  # save progress every 20 pages
        with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
            json.dump(all_articles, f, ensure_ascii=False, indent=2)
        print(f"  (progress saved: {len(all_articles)} articles)")

    time.sleep(2)  # be polite to the server

    if page > SAFETY_PAGE_CAP:
        print(f"Hit safety cap of {SAFETY_PAGE_CAP} pages, stopping early")
        break

with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    json.dump(all_articles, f, ensure_ascii=False, indent=2)

print(f"\nDone. Total articles collected: {len(all_articles)}")
