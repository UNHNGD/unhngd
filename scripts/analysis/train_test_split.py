"""
Splits the labeled dataset into train/test sets (80/20), stratified by
each article's primary (first) label so category balance is preserved
across the split.
"""
import json
import random
from collections import defaultdict

INPUT_FILE = "kwayedza_articles_full.json"
TRAIN_OUTPUT = "kwayedza_train.json"
TEST_OUTPUT = "kwayedza_test.json"
TRAIN_FRACTION = 0.8
RANDOM_SEED = 42

with open(INPUT_FILE, "r", encoding="utf-8") as f:
    articles = json.load(f)

labeled = [a for a in articles if a.get("labels")]

by_label = defaultdict(list)
for a in labeled:
    by_label[a["labels"][0]].append(a)

random.seed(RANDOM_SEED)
train, test = [], []

for label, items in by_label.items():
    random.shuffle(items)
    split_point = int(len(items) * TRAIN_FRACTION)
    train.extend(items[:split_point])
    test.extend(items[split_point:])

random.shuffle(train)
random.shuffle(test)

print(f"Train: {len(train)}, Test: {len(test)}")

with open(TRAIN_OUTPUT, "w", encoding="utf-8") as f:
    json.dump(train, f, ensure_ascii=False, indent=2)
with open(TEST_OUTPUT, "w", encoding="utf-8") as f:
    json.dump(test, f, ensure_ascii=False, indent=2)

print(f"Saved {TRAIN_OUTPUT} and {TEST_OUTPUT}")
