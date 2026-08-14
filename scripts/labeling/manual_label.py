"""
Interactive CLI for confirming/entering labels by hand. Skips any article
that already has a "labels" entry, so it's safe to stop and resume anytime.
"""
import json

INPUT_FILE = "kwayedza_articles_full.json"

CATEGORY_MAP = {
    "1": "politics_government",
    "2": "agriculture_business",
    "3": "health",
    "4": "sport",
    "5": "crime_court",
    "6": "culture_religion",
    "7": "miscellaneous",
}

with open(INPUT_FILE, "r", encoding="utf-8") as f:
    articles = json.load(f)

usable = [a for a in articles if a.get("body")]

print("Categories:")
for k, v in CATEGORY_MAP.items():
    print(f"  {k}: {v}")
print("\nType 1-2 numbers separated by commas (e.g. '5,7'). Type 'skip' to skip, 'quit' to save and exit.\n")

for i, article in enumerate(usable):
    if "labels" in article:
        continue  # already labeled, skip automatically

    print(f"\n--- Article {i}/{len(usable)} ---")
    print("Title:", article["title"])
    print("Body:", article["body"][:400])

    entry = input("\nLabels: ").strip()

    if entry.lower() == "quit":
        break
    if entry.lower() == "skip":
        article["labels"] = []
        continue

    codes = [c.strip() for c in entry.split(",")]
    labels = [CATEGORY_MAP[c] for c in codes if c in CATEGORY_MAP]
    article["labels"] = labels
    print("Saved:", labels)

with open(INPUT_FILE, "w", encoding="utf-8") as f:
    json.dump(articles, f, ensure_ascii=False, indent=2)

print("\nProgress saved to", INPUT_FILE)
