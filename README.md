```markdown
# VibeFinder: Applied AI Music Recommender System

## Project Summary

VibeFinder extends the **Project 3: Music Recommender Simulation** baseline into a content-based music recommender and evaluation system. The original Module 3 project scored an 18-track CSV song catalog against user taste profiles using `favorite_genre`, `favorite_mood`, and `target_energy`, producing ranked recommendations with itemized explanations and an ASCII summary table. This version of VibeFinder builds on that foundation with five optional catalog/preference attributes (`popularity`, `release_decade`, `mood_tags`, `language`, and `instrumentalness`), a `weight_shift` sensitivity experiment, a reliability and evaluation harness (`src/evaluator.py`), and a Mermaid system architecture diagram (`diagrams/architecture.mmd`).

---

## How Real-World Music Recommenders Work

Streaming services such as Spotify or YouTube may draw on song or video features (such as genre, mood, or tempo), a listener's activity (such as plays, skips, likes, and listening history), and patterns across listeners. Those underlying input signals and activity logs are distinct from a listener's explicit or inferred preferences, and a ranking stage orders candidates to decide what to surface. This classroom project is a content-based simulation and does not reproduce real-world streaming systems.

---

## Architecture Overview & How The System Works

The system architecture is documented in `diagrams/architecture.mmd` and traces how user profiles and `data/songs.csv` move through validation, scoring/ranking, evaluation, and output reporting.

```mermaid
flowchart LR
    A[User Preferences & Profiles] --> B[Input Validation & Guardrails]
    B --> C[Recommender & Ranking Engine]
    C --> D[Evaluation & Explanation Layer]
    D --> E[Ranked Songs & CLI / Test Output]

```

This project uses content-based filtering: it compares each song's catalog features with the user's stated preferences. Every profile uses `favorite_genre`, `favorite_mood`, and `target_energy`; users can also opt into preferences for popularity, release decade, mood tags, language, and instrumentalness.

The recommendation plan is:

1. Load the song catalog from `data/songs.csv` and read the user's profile.
2. Validate inputs and score every song independently. In default mode, add `2.0` points for an exact genre match and `1.0` point for an exact mood match. Add up to `1.0` energy point using `max(0.0, 1.0 - abs(song_energy - target_energy))`.
3. If an advanced preference is supplied, add up to one more point for its similarity to each song: popularity and instrumentalness use distance, release decade loses credit with decade distance, mood tags use overlap, and language uses a case-insensitive exact match.
4. Add the points and keep the feature contributions as an explanation. The baseline maximum is `4.0`; each enabled advanced preference adds `1.0` to the maximum.
5. Sort songs by score, highest first, and return the first `k` recommendations.

Genre, mood, mood tag, and language matches are evaluated after trimming surrounding whitespace and ignoring case; related genre and mood labels do not currently receive partial credit. Profiles without advanced preferences retain the original three-feature scoring, and the five extra attributes and mood tags are synthetic classroom metadata rather than verified facts about real recordings. The object-oriented `Recommender` methods use the same default scoring rules and explanations as the functional CLI helpers; the optional weight-shift experiment is available through the functional helpers.

**Potential bias:** Genre can contribute twice as much as mood or a perfect energy match in default mode, so the ranking may favor a genre match over a track that better matches the user's mood or target energy. Exact label matching can also miss related genres and moods, enabling optional fields can raise maximum scores above the baseline `4.0`, and the small synthetic catalog may underrepresent many musical styles and listener perspectives.

---

## Setup Instructions

1. Create and activate a virtual environment:
```bash
python3 -m venv .venv
source .venv/bin/activate      # Mac or Linux
# .venv\Scripts\activate         # Windows

```


2. Install dependencies:
```bash
python3 -m pip install -r requirements.txt

```


3. Run the app:
```bash
python3 -m src.main

```


4. Run the test suite:
```bash
python3 -m pytest

```



---

## Sample Interactions

### 1. High-Energy Pop Profile (`pop` / `intense`, target energy `0.93`)

```text
Loaded songs: 18

Top recommendations for High-Energy Pop (pop / intense, target energy: 0.93):

+------+----------------------+----------+--------------------------------------------------------+
| Rank | Song                 | Score    | Reasons                                                |
+------+----------------------+----------+--------------------------------------------------------+
| 1    | Gym Hero             | 4.00/4   | Genre matches pop (+2.0/2); Mood matches intense       |
|      |                      |          | (+1.0/1); Energy is 0.00 from your target (+1.00/1)    |
+------+----------------------+----------+--------------------------------------------------------+
| 2    | Sunrise City         | 2.89/4   | Genre matches pop (+2.0/2); Mood does not match        |
|      |                      |          | intense (+0.0/1); Energy is 0.11 from your target      |
|      |                      |          | (+0.89/1)                                              |
+------+----------------------+----------+--------------------------------------------------------+
| 3    | Storm Runner         | 1.98/4   | Genre does not match pop (+0.0/2); Mood matches        |
|      |                      |          | intense (+1.0/1); Energy is 0.02 from your target      |
|      |                      |          | (+0.98/1)                                              |
+------+----------------------+----------+--------------------------------------------------------+
| 4    | Voltage Bloom        | 0.97/4   | Genre does not match pop (+0.0/2); Mood does not match |
|      |                      |          | intense (+0.0/1); Energy is 0.03 from your target      |
|      |                      |          | (+0.97/1)                                              |
+------+----------------------+----------+--------------------------------------------------------+
| 5    | Velvet Groove        | 0.85/4   | Genre does not match pop (+0.0/2); Mood does not match |
|      |                      |          | intense (+0.0/1); Energy is 0.15 from your target      |
|      |                      |          | (+0.85/1)                                              |
+------+----------------------+----------+--------------------------------------------------------+

```

### 2. Conflicting Profile (`metal` / `melancholic`, target energy `0.96`)

```text
Top recommendations for Conflicting: Metal / Melancholic / High Energy (metal / melancholic, target energy: 0.96):

1. Voltage Bloom - Score: 3.00/4
   Reasons: Genre matches metal (+2.0/2); Mood does not match melancholic (+0.0/1); Energy is 0.00 from your target (+1.00/1)

2. Blue Window - Score: 1.35/4
   Reasons: Genre does not match metal (+0.0/2); Mood matches melancholic (+1.0/1); Energy is 0.65 from your target (+0.35/1)

3. Gym Hero - Score: 0.97/4
   Reasons: Genre does not match metal (+0.0/2); Mood does not match melancholic (+0.0/1); Energy is 0.03 from your target (+0.97/1)

4. Storm Runner - Score: 0.95/4
   Reasons: Genre does not match metal (+0.0/2); Mood does not match melancholic (+0.0/1); Energy is 0.05 from your target (+0.95/1)

5. Sunrise City - Score: 0.86/4
   Reasons: Genre does not match metal (+0.0/2); Mood does not match melancholic (+0.0/1); Energy is 0.14 from your target (+0.86/1)

```

### 3. Case-Insensitive Labels & Exact Energy (`LoFi` / `CHILL`, target energy `0.40`)

```text
Top recommendations for Case-Insensitive Labels / Exact Energy (LoFi / CHILL, target energy: 0.40):

1. Midnight Coding - Score: 3.98/4
   Reasons: Genre matches LoFi (+2.0/2); Mood matches CHILL (+1.0/1); Energy is 0.02 from your target (+0.98/1)

2. Library Rain - Score: 3.95/4
   Reasons: Genre matches LoFi (+2.0/2); Mood matches CHILL (+1.0/1); Energy is 0.05 from your target (+0.95/1)

3. Focus Flow - Score: 3.00/4
   Reasons: Genre matches LoFi (+2.0/2); Mood does not match CHILL (+0.0/1); Energy is 0.00 from your target (+1.00/1)

4. Spacewalk Thoughts - Score: 1.88/4
   Reasons: Genre does not match LoFi (+0.0/2); Mood matches CHILL (+1.0/1); Energy is 0.12 from your target (+0.88/1)

5. Coffee Shop Stories - Score: 0.97/4
   Reasons: Genre does not match LoFi (+0.0/2); Mood does not match CHILL (+0.0/1); Energy is 0.03 from your target (+0.97/1)

```

Case-insensitive genre/mood matching works as expected, and the exact-energy song Focus Flow still ranks below the songs matching both categorical preferences.

### 4. Guardrail Rejection & Evaluation Suite Output

```text
Rejected profile Out-of-Range Energy Target: target_energy must be a finite number between 0.0 and 1.0; got 2.0

```

Previously, an out-of-range target gave all songs zero energy points. The scorer now rejects invalid energy targets with a `ValueError` instead, while targets and song energy values of `0.0` or `1.0` remain valid.

```text
Evaluation Summary: 5/5 passed
----------------------------------------------------
[PASS] High-Energy Pop: Top pick: Gym Hero (4.00)
[PASS] Chill Lofi: Top pick: Midnight Coding (3.98)
[PASS] Conflicting Profile: Top pick: Voltage Bloom (3.00)
[PASS] Zero K Boundary: Returned 0 items cleanly
[PASS] Invalid Out-of-Range Energy: Rejected as expected (ValueError: target_energy must be a finite number between 0.0 and 1.0; got 2.0)

```

---

## Experiments: Weight Shift (`weight_shift=True`)

To test sensitivity without changing default results, `score_song` and `recommend_songs` accept `weight_shift=True`, which halves genre weight from `2` to `1` and doubles energy weight from `1` to `2` while keeping mood at `1` (maximum stays `4`). For High-Energy Pop, `Gym Hero` stays first (`4.00/4`), while `Storm Runner` (`2.96/4`) moves above `Sunrise City` (`2.78/4`) due to closer energy proximity and an intense mood match.

```text
Weight-shift experiment for High-Energy Pop (genre 2 -> 1, energy 1 -> 2, mood stays 1):

1. Gym Hero - Score: 4.00/4
   Reasons: Genre matches pop (+1.0/1); Mood matches intense (+1.0/1); Energy is 0.00 from your target (+2.00/2)

2. Storm Runner - Score: 2.96/4
   Reasons: Genre does not match pop (+0.0/1); Mood matches intense (+1.0/1); Energy is 0.02 from your target (+1.96/2)

3. Sunrise City - Score: 2.78/4
   Reasons: Genre matches pop (+1.0/1); Mood does not match intense (+0.0/1); Energy is 0.11 from your target (+1.78/2)

4. Voltage Bloom - Score: 1.94/4
   Reasons: Genre does not match pop (+0.0/1); Mood does not match intense (+0.0/1); Energy is 0.03 from your target (+1.94/2)

5. Velvet Groove - Score: 1.70/4
   Reasons: Genre does not match pop (+0.0/1); Mood does not match intense (+0.0/1); Energy is 0.15 from your target (+1.70/2)

```

---

## Design Decisions, Limitations & Testing Summary

* Fail loudly on invalid inputs: Out-of-range or non-finite energy values raise `ValueError` instead of silently awarding zero energy points
* Explainable scoring & weight-shift experiment: Itemized score breakdowns show exact point contributions, and `weight_shift=True` tests ranking sensitivity without changing default behavior
* Limitations & maintainability trade-offs: The 18-song catalog and five extra attributes use synthetic classroom metadata rather than real listener ratings or verified audio analytics, optional preferences can raise score ceilings above `4.0`, and repeated validation/scoring blocks or duplicated weight assumptions across modules are targets for future refactoring
* Testing results: All 46 unit tests pass via `python3 -m pytest` (covering boundaries, invalid inputs, ties, `k=0`, optional attributes, weight shifts, CSV loading, and API consistency), and all 5 cases in `src/evaluator.py` pass output and guardrail checks

---

## Reflection & Profile Results

Working across the recommender, guardrails, and evaluation checks reinforced that reliability comes from explicit contracts, repeatable tests, and honest boundaries around what rule-based scoring proves. Seeing rankings shift when weights change also showed how easily a simple heuristic can look convincing without capturing real listener taste. Full details on AI collaboration, accepted vs. revised suggestions, biases, and limitations are documented in [`model_card.md`](model_card.md).

```

```
