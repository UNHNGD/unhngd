"""
Test: extract article body using the article > div.clearfix scoping
we found, and print the result so we can visually check whether it's
clean (stops after real content) or still picks up related-posts/
comment-form junk.
"""
import requests
from bs4 import BeautifulSoup

URL = "https://www.heraldonline.co.zw/ndinobva-kugokwe-uye-ndinodada-nazvo-rev-chivaviro/"

session = requests.Session()
session.headers.update({"User-Agent": "Mozilla/5.0"})

resp = session.get(URL, timeout=15)
soup = BeautifulSoup(resp.text, "lxml")

article = soup.find("article", class_="post-content")
if article is None:
    print("Couldn't find <article class='post-content'> — page structure may differ.")
else:
    # the first div.clearfix *inside* the article (not the article itself,
    # which also happens to carry the clearfix class)
    content_div = article.find("div", class_="clearfix")
    if content_div is None:
        print("Couldn't find the inner div.clearfix inside the article.")
    else:
        paragraphs = content_div.find_all("p")
        body_text = "\n".join(p.get_text(strip=True) for p in paragraphs)
        print(f"--- Extracted {len(paragraphs)} paragraphs ---\n")
        print(body_text)
        print("\n--- END ---")
