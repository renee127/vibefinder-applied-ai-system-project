# 🎵 VibeFinder: Applied AI Music Recommender System

**Renee Raven
Z23596812**

## Project Summary

VibeFinder extends the **Project 3: Music Recommender Simulation** baseline into a content-based music recommender and evaluation system. The original Module 3 project scored an 18-track CSV catalog against user taste profiles using `favorite_genre`, `favorite_mood`, and `target_energy`, producing ranked recommendations with point-by-point score explanations and a CLI summary table. This version of VibeFinder builds on that foundation with five optional catalog/preference attributes, a `weight_shift` sensitivity mode, a reliability and evaluation harness (`src/evaluator.py`), and a Mermaid system architecture diagram (`diagrams/architecture.mmd`).

---

## How Real-World Music Recommenders Work

Streaming services such as Spotify or YouTube may draw on song or video features (such as genre, mood, or tempo), listener engagement signals (such as plays, skips, likes, and listening history), and patterns across listeners. Those input signals and activity logs are distinct from a listener's explicit or inferred preferences, and a ranking step orders candidates to decide what to surface. This classroom project is a content-based simulation and does not reproduce real-world streaming systems.

---

## How The System Works

This project uses content-based filtering: it compares each song's catalog features with the user's stated preferences. Every profile uses `favorite_genre`, `favorite_mood`, and `target_energy`; users can also opt into preferences for popularity, release decade, mood tags, language, and instrumentalness.

The recommendation plan is:

1. Load the song catalog from `data/songs.csv` and read the user's profile.
2. Validate inputs and score every song independently. In default mode, add `2.0` points for an exact genre match and `1.0` point for an exact mood match. Add up to `1.0` energy point using `max(0.0, 1.0 - abs(song_energy - target_energy))`.
3. If an advanced preference is supplied, add up to one more point for its similarity to each song: popularity and instrumentalness use distance, release decade loses credit with decade distance, mood tags use overlap, and language uses a case-insensitive exact match.
4. Add the points and keep the feature contributions as an explanation. The baseline maximum is `4.0`; each enabled advanced preference adds `1.0` to the maximum.
5. Sort songs by score, highest first, and return the first `k` recommendations.

Genre, mood, mood tag, and language matches are evaluated after trimming surrounding whitespace and ignoring case; related genre and mood labels do not currently receive partial credit. Profiles without advanced preferences retain the original three-feature scoring, and the five extra attributes and mood tags are synthetic classroom metadata rather than verified facts about real recordings. The object-oriented `Recommender` methods use the same default scoring rules and explanations as the functional CLI helpers; the optional weight-shift experiment is available through the functional helpers.

**Potential bias:** Genre can contribute twice as much as mood or a perfect energy match in default mode, so rankings may favor a genre match over a track that better fits the user's mood or target energy. Exact label matching can miss related genres and moods, enabling optional fields can raise maximum scores above the baseline `4.0`, and the small synthetic catalog may underrepresent many musical styles and listener perspectives.

```mermaid
flowchart LR
    A[User Preferences & Profiles] --> B[Input Validation & Guardrails]
    B --> C[Recommender & Ranking Engine]
    C --> D[Evaluation & Explanation Layer]
    D --> E[Ranked Songs & CLI / Test Output]
```

---

## Getting Started

### Setup

1. Create a virtual environment (optional but recommended):

   ```bash
   python -m venv .venv
   source .venv/bin/activate      # Mac or Linux
   .venv\Scripts\activate         # Windows
   ```

2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Run the app:

   ```bash
   python -m src.main
   ```

4. Run the app with the reliability evaluation suite:

   ```bash
   python -m src.main --eval
   ```

### Running Tests

Run the full test suite with:

```bash
python -m pytest -q
```

You can add more tests in `tests/test_recommender.py` or `tests/test_evaluator.py`.

---

## Sample Recommendation Output

The CLI uses a simple ASCII table with wrapped reason text, so no extra table library is needed.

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

### Reliability Evaluation Output (`--eval`)

Running `python -m src.main --eval` executes the built-in evaluation suite in `src/evaluator.py`, checking standard profiles, conflicting preferences, `k=0` boundary behavior, descending score order, non-empty explanations, and guardrail rejection of invalid inputs:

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

## System Evaluation: Adversarial Profiles

These AI-suggested cases probe conflicting preferences, an energy target outside the expected 0.0–1.0 range, and case-/whitespace-insensitive label matching.

**Conflicting profile: metal / melancholic / high energy**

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

**Out-of-range energy target: country / serene / 2.0**

```text
Rejected profile Out-of-Range Energy Target: target_energy must be a finite number between 0.0 and 1.0; got 2.0
```

Previously, an out-of-range target gave all songs zero energy points. The scorer now rejects the invalid profile instead. Targets and song energy values of exactly 0.0 or 1.0 are valid.

**Case-insensitive labels and exact energy: LoFi / CHILL / 0.40**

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

---

## Experiments You Tried

### Weight shift: less genre, more energy

To test sensitivity without changing the default results, `score_song` and `recommend_songs` accept `weight_shift=True`. The experiment halves the genre weight from 2 to 1 and doubles the energy weight from 1 to 2; mood remains 1. The maximum possible score stays 4, so scores remain comparable.

For the High-Energy Pop profile, the baseline top three were Gym Hero (4.00), Sunrise City (2.89), and Storm Runner (1.98). Under the shifted weights, Storm Runner moves above Sunrise City because its intense mood matches and its energy is closer, while Sunrise City loses one point of genre weight. This demonstrates a different ranking, not necessarily a more accurate one: the catalog contains no user judgments or listening outcomes to measure accuracy.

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

## Limitations and Risks

The 18-song catalog and its advanced metadata are synthetic, so they cannot establish real-world recommendation quality. Each enabled advanced preference can contribute a full point, which may let a profile that supplies more preferences earn higher totals than a baseline profile. Popularity, decade, language, and instrumentalness are simple proxies and cannot represent a listener's full musical taste.

See [`model_card.md`](model_card.md) for a full breakdown of limitations, biases, and AI collaboration.

---

## Reflection

Building and extending VibeFinder showed how directly design choices—such as feature weights, exact label matching, and synthetic metadata—shape what a recommender surfaces. Adding explicit input guardrails and the `src/evaluator.py` suite caught silent failure modes early (like rejecting out-of-range `target_energy` values instead of quietly awarding zero points) and proved that small weight adjustments can meaningfully reorder results.

For the full responsible-AI reflection—including how AI tools were used, suggestions accepted or revised, bias analysis, and planned improvements—see the [**Model Card**](model_card.md).

---

## Profile Ranking Results and Explanations

Scores below use the current weights: +2 for an exact genre match, +1 for a case-insensitive mood match, and up to +1 for energy similarity. `G`, `M`, and `E` show the points from genre, mood, and energy respectively.

### High-Energy Pop — pop / intense / target energy 0.93

| Rank | Song | Score | Why it ranked |
|---:|---|---:|---|
| 1 | Gym Hero | 4.00 | G +2, M +1, E +1.00: matches both labels and target energy exactly. |
| 2 | Sunrise City | 2.89 | G +2, M +0, E +0.89: matches pop; energy is 0.11 below target. |
| 3 | Storm Runner | 1.98 | G +0, M +1, E +0.98: matches intense; energy is 0.02 away. |
| 4 | Voltage Bloom | 0.97 | G +0, M +0, E +0.97: neither label matches; energy is 0.03 away. |
| 5 | Velvet Groove | 0.85 | G +0, M +0, E +0.85: neither label matches; energy is 0.15 away. |

### Chill Lofi — lofi / chill / target energy 0.40

| Rank | Song | Score | Why it ranked |
|---:|---|---:|---|
| 1 | Midnight Coding | 3.98 | G +2, M +1, E +0.98: matches both labels; energy is 0.02 away. |
| 2 | Library Rain | 3.95 | G +2, M +1, E +0.95: matches both labels; energy is 0.05 away. |
| 3 | Focus Flow | 3.00 | G +2, M +0, E +1.00: matches lofi and has exact target energy. |
| 4 | Spacewalk Thoughts | 1.88 | G +0, M +1, E +0.88: matches chill; energy is 0.12 away. |
| 5 | Coffee Shop Stories | 0.97 | G +0, M +0, E +0.97: neither label matches; energy is 0.03 away. |

### Deep Intense Rock — rock / intense / target energy 0.91

| Rank | Song | Score | Why it ranked |
|---:|---|---:|---|
| 1 | Storm Runner | 4.00 | G +2, M +1, E +1.00: matches both labels and target energy exactly. |
| 2 | Gym Hero | 1.98 | G +0, M +1, E +0.98: matches intense; energy is 0.02 away. |
| 3 | Voltage Bloom | 0.95 | G +0, M +0, E +0.95: neither label matches; energy is 0.05 away. |
| 4 | Sunrise City | 0.91 | G +0, M +0, E +0.91: neither label matches; energy is 0.09 away. |
| 5 | Velvet Groove | 0.87 | G +0, M +0, E +0.87: neither label matches; energy is 0.13 away. |

### Conflicting: Metal / Melancholic / High Energy — metal / melancholic / target energy 0.96

| Rank | Song | Score | Why it ranked |
|---:|---|---:|---|
| 1 | Voltage Bloom | 3.00 | G +2, M +0, E +1.00: metal match and exact energy outweigh the missed mood. |
| 2 | Blue Window | 1.35 | G +0, M +1, E +0.35: matches melancholic, but energy is 0.65 away. |
| 3 | Gym Hero | 0.97 | G +0, M +0, E +0.97: neither label matches; energy is 0.03 away. |
| 4 | Storm Runner | 0.95 | G +0, M +0, E +0.95: neither label matches; energy is 0.05 away. |
| 5 | Sunrise City | 0.86 | G +0, M +0, E +0.86: neither label matches; energy is 0.14 away. |

### Out-of-Range Energy Target — country / serene / target energy 2.00

The recommender rejects this profile before ranking because 2.0 is outside the valid 0.0–1.0 energy scale. Previously all songs received zero energy points; validation now reports the bad input rather than returning misleading results.

### Case-Insensitive Labels / Exact Energy — LoFi / CHILL / target energy 0.40

| Rank | Song | Score | Why it ranked |
|---:|---|---:|---|
| 1 | Midnight Coding | 3.98 | G +2, M +1, E +0.98: case-insensitive matches on both labels; energy is 0.02 away. |
| 2 | Library Rain | 3.95 | G +2, M +1, E +0.95: matches both labels; energy is 0.05 away. |
| 3 | Focus Flow | 3.00 | G +2, M +0, E +1.00: matches lofi and has exact energy, but not chill. |
| 4 | Spacewalk Thoughts | 1.88 | G +0, M +1, E +0.88: matches chill; energy is 0.12 away. |
| 5 | Coffee Shop Stories | 0.97 | G +0, M +0, E +0.97: neither label matches; energy is 0.03 away. |

Although Focus Flow has an exact energy match, songs matching both categorical preferences rank above it because genre and mood together contribute 3 points.

### Advanced Feature Mix — funk / playful / target energy 0.78

This profile also asks for popularity 58, the 2010s, `groovy` and `energetic` tags, English, and instrumentalness 0.10. All five optional preferences match Velvet Groove's catalog values, so it receives the maximum score of 9.00/9. This is an illustration of the scoring rules, not evidence that a listener would prefer that song.
