# _UNHNGD

## What this is

_UNHNGD exists so I have somewhere to go in whatever direction I personally see fit, without checking first whether it'll be accepted, useful to anyone else, or on-trend. Unhinged in the specific sense of unrestrained — not chaotic, just not waiting for permission.

This repo is where that gets pointed at something concrete: building real foundational NLP resources — datasets, benchmarks, models — for Shona, a low-resource language. I want to work on this at a foundational level, as rigorously as I can, with what I actually have: a laptop, limited GPU access, and metered mobile data as my primary connection to the internet. That constraint shapes a lot of the decisions below, and it's addressed directly rather than treated as an excuse or a talking point.

The writing here is meant to actually hold up — clear enough that if I ever pointed someone at it, it would read as legitimate documentation. But it's written for me first: to think clearly, to have an actual map instead of a vague sense of direction, and to know what to go learn next when I'm stuck waiting on something (like right now, waiting on more data before I can download a base model).

## The plan, at a glance

```mermaid
flowchart LR
    A[Datasets] --> B[Benchmarks]
    B --> C[Models]
    C --> D[Open Release]
```

Data before evaluation, evaluation before models, models before anything gets called "done." The temptation is always to skip to fine-tuning something — but a model with no benchmark to check it against is just a guess with extra steps.

---

## Part I — Datasets

### What makes a dataset good, for this kind of work

Before getting into what I've actually built, it's worth being explicit about the standard I'm holding it to, since "good dataset" means something different depending on what you're optimizing for:

- **Provenance and licensing rigor, first.** Where did the text come from, am I actually allowed to use it, and can I say so clearly. This is non-negotiable even when it's inconvenient.
- **Orthographic consistency**, handled through a documented, *reversible* transformation — normalize the text, but never lose the ability to get back to the original.
- **Cleanliness over volume.** Duplicates, boilerplate contamination, and mislabeled content quietly poison everything downstream — a benchmark or model trained on a dirty dataset just produces confident-looking garbage. Bad dataset: large, but full of undetected duplicates, wrong-language content, or scraped junk (comment forms, nav widgets) mixed into the actual text. Good dataset: smaller if it has to be, but every row is verified to be what it claims to be.
- **Register awareness.** Formal/institutional Shona and everyday spoken Shona are not the same thing, and pretending they are produces a model that's fluent in neither. For now, register is being treated as a deliberate, controllable axis rather than something to blend together prematurely.
- **Diversity within scope.** Enough topical and stylistic range that a model trained on it doesn't just memorize one narrow register or subject.

### Dataset 1: Shona News Topic Corpus

**What it is:** Kwayedza (Shona-language news) articles, scraped via Herald Online's RSS pagination, cleaned, and hand-labeled for topic classification.

**Scale:** 2,395 cleaned, usable articles.

**Taxonomy (7 categories, built from scratch rather than inherited from the source):**

| Category | Share of labeled articles | Notes |
|---|---|---|
| Health | 31.8% | Undercounted badly in early eyeball sampling — keyword scan corrected this |
| Crime / Court | 23.9% | Includes weather/wildlife "misfortune" incidents as a minor sub-case |
| Culture / Religion & Social Life | 23.4% | Entertainment, family matters, religion, and *chivanhu* (witchcraft/traditional belief) |
| Politics / Government | 17.3% | Education folded in here rather than as its own category |
| Miscellaneous | 12.7% | Genuine edge cases — e.g. pure weather forecasts with no crop or crime angle |
| Sport | 10.7% | — |
| Agriculture / Business | 8.8% | Merged from two originally separate categories — business/economy was too thin alone and almost always co-occurred with agriculture |

**Labeling scheme:** up to 2 labels per article. A second label is only assigned when that topic gets real, substantial coverage in the article — not a passing mention.

**How it got clean** (worth documenting as a case study, since the bugs were more instructive than the fix): title-based dedup missed republished articles under different titles, which needed a body-content-overlap check to catch (33 pairs found this way). A "grab all `<p>` tags" extraction approach turned out to be pulling in WordPress comment-form boilerplate across the *entire* corpus, including the earliest labeled batch — fixed by scoping extraction to the actual article content container. A separate corruption pattern (~80% of articles) turned out to be a sitewide trailing widget appended after the real article text, not an isolated scraping bug — fixed by truncating at the marker, which retroactively cleaned almost the whole corpus.

**Known limitation:** it's one publication (Kwayedza), one register (institutional/formal news Shona), and one point in time. Anything trained on it will inherit that narrowness — worth remembering before treating it as more representative of "Shona" than it is.

### What a future dataset needs to answer before it starts

For any dataset added later (sentiment data, dialect data, conversational/audio data), the same questions apply before collection starts, not after:
- Where is this text/audio coming from, and am I actually allowed to use it?
- What does "labeled" mean for this task, concretely — who decides the label, and what's the disagreement-resolution rule?
- What's the minimum viable size before a category is too thin to trust?

---

## Part II — Benchmarks

### What a benchmark actually needs to be

A benchmark isn't just "a labeled test set." For each one, the following needs to be pinned down before it's usable:

1. **Task definition** — what exactly is the model being asked to do.
2. **Input / output format** — what goes in, what a valid answer looks like.
3. **Dataset** — where it comes from, how it's split (train/val/test), and whether the split avoids leakage (e.g. duplicate/near-duplicate articles across splits).
4. **Evaluation protocol** — the exact metric, and the exact rule for what counts as correct.
5. **What "good" and "bad" look like** — not just a number, but a reference point for whether that number means anything.

### Benchmark 1: News Topic Classification

- **Task:** given a Shona news article, predict its topic label(s) from the 7-category taxonomy above.
- **Input:** raw article text (title + body).
- **Output:** 1 or 2 category labels.
- **Dataset:** the 2,395-article corpus from Part I.
- **Evaluation:** a prediction counts as correct if it matches *either* ground-truth label (since articles can have up to 2). This is a deliberately generous-but-defensible rule — it rewards a model for catching a real topic even if it misses a secondary one, without letting it get away with unrelated guesses.
- **Priority order for what "good" means here** (most to least important): (1) getting the classification/tagging right at all — this alone is a real win; (2) genuinely understanding what the article is about/asking, even if the reasoning isn't elegant; (3) sounding like a fluent native Shona speaker wrote the explanation — nice to have, least important.
- **Bad performance** looks like: a model that does well on the majority classes (health, crime/court) but collapses on the thinner ones (agriculture/business, sport) — since the classes are imbalanced, overall accuracy alone would hide this. Per-class metrics matter more than the headline number.

### Benchmark 2: Sentiment Classification (defined, not yet built)

This is next in line but isn't specified in the same depth yet — deliberately, since defining it properly is itself part of the work:

- **Open question — data source:** news articles are mostly neutral in register; sentiment needs a source where opinion is actually present — comments, social posts, reviews. Each of those brings different licensing and collection questions from Part I.
- **Open question — label granularity:** binary (positive/negative), 3-way (+neutral), or a finer scale? This should be decided by what the eventual use case needs, not by what's easiest to label.
- **Open question — what counts as "sentiment" in Shona specifically:** register and idiom carry a lot of evaluative weight in Shona that a naive positive/negative frame might miss — worth deliberately researching rather than assuming English-language sentiment conventions transfer directly.

### Future candidate tasks (parked, not active)

Dialect identification and proverb classification came up as ideas but were judged too ambitious for now, given everything else still being built. Worth revisiting once the first two benchmarks are solid — not before.

---

## Part III — Models

### Approaches, and what to actually research

I don't know LoRA well yet. This section is deliberately written as a study guide as much as a plan — when I'm stuck waiting on something else (like right now, waiting on more mobile data), this is what to go read instead of drifting.

**Full fine-tuning** — updating all of a pretrained model's weights on your task/data. Most flexible, most likely to perform well, but expensive: needs the most GPU memory and the most data to avoid overfitting or catastrophically forgetting what the base model already knew. Realistically out of reach on "some guy with a laptop and barely-there GPU" hardware for anything but a very small model.

**LoRA / PEFT (parameter-efficient fine-tuning)** — instead of updating the whole model, you freeze the pretrained weights and train a small number of additional parameters (low-rank adapter matrices, in LoRA's case) that get combined with the frozen weights at inference time. Dramatically less memory and compute than full fine-tuning, and the adapters themselves are small enough to store and share cheaply. This is almost certainly the realistic path given the hardware situation — **but I need to actually study this properly**: how rank is chosen, which layers typically get adapted, what the memory savings look like in practice, and what the performance trade-off vs. full fine-tuning tends to be for a task like topic classification. Flagged as the next real research block.

**From-scratch training** — training a model's weights from random initialization rather than starting from a pretrained base. Almost certainly not viable here for anything language-model-sized — the data and compute requirements are enormous. Worth understanding conceptually, not worth attempting for this project's actual models. (A small classifier head trained from scratch *on top of* a frozen pretrained encoder is a different, much more feasible thing — worth distinguishing from "training a language model from scratch.")

### Candidate base models

Gemma, Phi, and Qwen are the current candidates — all open, all available in small sizes. Not yet decided which, and the decision is being deliberately left until closer to the actual fine-tuning step rather than locked in early. Things to actually check before choosing: license terms for the intended use, how each one's tokenizer handles Shona (a language it likely saw little of in pretraining), and realistic model size vs. what the hardware can actually run.

### Model plan, per task (open, to refine)

- **Topic classification:** this is a classic classification task, which raises a real question worth researching rather than assuming: is a full generative LLM fine-tune (LoRA on a small Gemma/Phi/Qwen) actually the right tool, or would a lighter approach — fine-tuning a small pretrained encoder (BERT-style) with a classification head — get comparable results for much less cost? Worth testing both once resources allow, rather than committing to the "LLM for everything" default.
- **Sentiment classification:** same open question as above, once the dataset itself is defined.

---

## Part IV — Release

The intent is full open release once each piece is actually ready: dataset, benchmark, model weights, and documentation of how and why each decision was made — including the mistakes (like the scraping bugs above), since those are as useful to anyone else attempting this as the final clean result is.

Licensing specifics (for the dataset and for any released model weights) still need real research before release — not assumed, decided deliberately when that point is reached.

---

## Constraints, stated plainly

- Laptop-only, with minimal/no dedicated GPU.
- Primary internet access is a limited, metered mobile data plan — large downloads (base models, big datasets) have to be planned around data availability, not done on impulse.

These shape almost every decision above: quality-over-quantity in the datasets, PEFT over full fine-tuning in the models, smaller model candidates over large ones. They're a real design constraint, not a footnote.

---

## How this document works

This is a living document — it gets updated as decisions get made, benchmarks get built, and models get trained, not rewritten from scratch each time. If a section here goes stale, that's a sign to come back and fix it, not to start a new one next to it.
