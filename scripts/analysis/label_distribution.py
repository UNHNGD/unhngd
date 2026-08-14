"""
Reports label distribution across the labeled portion of the dataset --
run this any time you want a sanity check on category balance.
"""
import json
from collections import Counter

INPUT_FILE = "kwayedza_articles_full.json"

with open(INPUT_FILE, "r", encoding="utf-8") as f:
    articles = json.load(f)

labeled = [a for a in articles if a.get("labels")]

counter = Counter()
for a in labeled:
    for label in a["labels"]:
        counter[label] += 1

multi_label_count = sum(1 for a in labeled if len(a["labels"]) > 1)

print(f"Total labeled articles: {len(labeled)}")
print(f"Articles with 2 labels: {multi_label_count}\n")

print("Category counts:")
for cat, count in counter.most_common():
    pct = count / len(labeled) * 100
    print(f"  {cat}: {count} ({pct:.1f}%)")
