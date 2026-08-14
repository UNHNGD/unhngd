"""
Optional pre-labeling pass: uses an LLM to draft candidate labels for
unlabeled articles, based on a handful of your own confirmed labels as
few-shot examples. Drafts are saved under "labels_draft", kept separate
from confirmed "labels" -- nothing here counts as a real label until you
review it (see manual_label.py).

Requires OPENAI_API_KEY set as an environment variable -- never hardcode
the key in this file, especially before committing to a public repo.
"""
import json
import os
import time
from openai import OpenAI

client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])

INPUT_FILE = "kwayedza_articles_full.json"

CATEGORIES = [
    "politics_government", "agriculture_business", "health", "sport",
    "crime_court", "culture_religion", "miscellaneous",
]

with open(INPUT_FILE, "r", encoding="utf-8") as f:
    articles = json.load(f)

# pull a handful of your own labeled examples as few-shot context
labeled_examples = [a for a in articles if a.get("labels")][:8]

few_shot_text = ""
for ex in labeled_examples:
    few_shot_text += f"Title: {ex['title']}\nBody: {ex['body'][:300]}\nLabels: {ex['labels']}\n\n"

SYSTEM_PROMPT = f"""You classify Zimbabwean Shona news articles into up to 2 categories from this list:
{CATEGORIES}

Rules:
- A second label only applies if that topic gets real, substantial coverage -- not a passing mention.
- crime_court requires an actual alleged offense (arrest, charge, court case). Accidents, deaths with no offense alleged, or unclear causes go to miscellaneous instead.
- culture_religion covers entertainment, family/social life, religion, and witchcraft/chivanhu.
- Weather/wildlife incidents with no crime alleged go to miscellaneous, not crime_court.

Examples of correctly labeled articles:
{few_shot_text}

Respond ONLY with a JSON list of 1-2 category strings, nothing else."""


def classify(article):
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Title: {article['title']}\nBody: {article['body'][:500]}"},
        ],
        temperature=0,
    )
    try:
        return json.loads(response.choices[0].message.content)
    except json.JSONDecodeError:
        return None


unlabeled = [a for a in articles if not a.get("labels")]

for i, article in enumerate(unlabeled):
    predicted = classify(article)
    article["labels_draft"] = predicted  # "draft", not "labels" -- kept separate from confirmed labels

    if i % 20 == 0:
        print(f"[{i}/{len(unlabeled)}] {article['title'][:50]} -> {predicted}")

    if i % 100 == 0:
        with open(INPUT_FILE, "w", encoding="utf-8") as f:
            json.dump(articles, f, ensure_ascii=False, indent=2)

    time.sleep(0.5)

with open(INPUT_FILE, "w", encoding="utf-8") as f:
    json.dump(articles, f, ensure_ascii=False, indent=2)

print("Done -- draft labels saved under 'labels_draft', not 'labels'.")
