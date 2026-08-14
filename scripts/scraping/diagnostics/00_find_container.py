"""
Diagnostic: prints the ancestor chain (tag + class/id) above the first
real paragraph of an article, so we can identify exactly which
container wraps the actual article body (as opposed to comment forms,
widgets, nav, etc).

Run this once, paste the printed output back into the chat.
"""
import requests
from bs4 import BeautifulSoup

URL = "https://www.heraldonline.co.zw/ndinobva-kugokwe-uye-ndinodada-nazvo-rev-chivaviro/"

session = requests.Session()
session.headers.update({"User-Agent": "Mozilla/5.0"})

resp = session.get(URL, timeout=15)
soup = BeautifulSoup(resp.text, "lxml")

# Find the first paragraph that looks like real article text
# (this article's first sentence starts with "MUIMBI")
target_p = None
for p in soup.find_all("p"):
    if "MUIMBI" in p.get_text():
        target_p = p
        break

if target_p is None:
    print("Couldn't find the marker paragraph — the article text may have changed.")
else:
    print("Found it. Ancestor chain (innermost first):\n")
    node = target_p
    depth = 0
    while node is not None and node.name != "[document]":
        classes = node.get("class")
        node_id = node.get("id")
        print(f"{'  ' * depth}<{node.name} class={classes} id={node_id}>")
        node = node.parent
        depth += 1
