"""
Step 2: Fetch full article body text for each article collected in
01_scrape_metadata.py.

Extraction is scoped to the actual article content container instead of
grabbing every <p> tag on the page. This was verified against a live
article (00b_test_extraction.py) to confirm it stops cleanly before
related-posts teasers and comment-form fields, which an earlier version
of this script was pulling in across ~80% of the corpus.

Note: "clearfix" is used both on the outer <article> tag and on the
inner div that actually wraps the body paragraphs -- article.find()
below deliberately searches *within* the article for the inner one,
rather than matching class="clearfix" anywhere on the page.

The first paragraph is usually the reporter's byline (e.g. "Mathew
Masinge") -- kept folded into the body text rather than split out.

Output: kwayedza_articles_full.json
"""
import json
import time
import requests
from bs4 import BeautifulSoup

INPUT_FILE = "kwayedza_articles.json"
OUTPUT_FILE = "kwayedza_articles_full.json"

session = requests.Session()
session.headers.update({"User-Agent": "Mozilla/5.0"})


def extract_body(html):
    soup = BeautifulSoup(html, "lxml")
    article = soup.find("article", class_="post-content")
    if article is None:
        return None
    content_div = article.find("div", class_="clearfix")
    if content_div is None:
        return None
    paragraphs = content_div.find_all("p")
    return "\n".join(p.get_text(strip=True) for p in paragraphs)


with open(INPUT_FILE, "r", encoding="utf-8") as f:
    articles = json.load(f)

for i, article in enumerate(articles):
    try:
        resp = session.get(article["link"], timeout=10)
        if resp.status_code != 200:
            print(f"[{i}] {resp.status_code} - skipping {article['link']}")
            article["body"] = None
            continue

        body_text = extract_body(resp.text)
        if not body_text:
            print(f"[{i}] no content container found - skipping {article['link']}")
        article["body"] = body_text

        if i % 25 == 0:
            print(f"[{i}] done: {article['title'][:50]}")

    except Exception as e:
        print(f"[{i}] ERROR on {article['link']}: {e}")
        article["body"] = None

    time.sleep(1.5)  # be polite to the server

with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    json.dump(articles, f, ensure_ascii=False, indent=2)

print("\nDone. Saved to", OUTPUT_FILE)
