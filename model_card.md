# VibeFinder: Music Recommender Model Card

## 1. Goal / Task

VibeFinder ranks songs by how closely their labels and audio-style values match a user's stated preferences, returning the top `k` recommendations along with itemized explanations and reliability/evaluation checks. Extended from the Project 3 music recommender simulation, it supports both core preference scoring and optional multi-attribute scoring, weight-shift experiments, and automated evaluation.

## 2. Data Used

The catalog (`data/songs.csv`) contains 18 example songs with core attributes (`genre`, `mood`, `energy`, audio-style features) and five extended attributes (`popularity`, `release_decade`, `mood_tags`, `language`, and `instrumentalness`), alongside `title` and `artist`. The five extended attributes and mood tags are synthetic classroom metadata rather than verified audio or streaming analytics. The dataset is small and uneven—`lofi` appears three times and `pop` twice, while most other genres appear once—so it lacks broader musical styles, songs, and real listener perspectives.

## 3. Algorithm Summary

In the default scoring mode, an exact case-insensitive genre match (after trimming whitespace) earns `+2.0` points, an exact case-insensitive mood match earns `+1.0` point, and energy similarity earns up to `+1.0` point (`max(0.0, 1.0 - abs(song_energy - target_energy))`), for a baseline maximum of `4.0`. Users can also supply optional preferences for `popularity`, `release_decade`, `mood_tags`, `language`, and `instrumentalness`, each contributing up to `1.0` point (distance-based for popularity and instrumentalness, decade-distance decay for release decade, set overlap for mood tags, and case-insensitive exact match for language). Songs are sorted in descending order by score and sliced to the top `k` results with explanations.

## 4. Observed Behavior / Biases

* Genre weight (`2.0` by default) outweighs mood (`1.0`) and energy (`1.0`), so a matching genre can keep a track near the top even when mood or energy differs
* Enabling optional preferences increases the maximum possible score above `4.0` (for example, matching all five optional attributes alongside core preferences can reach `9.00/9`), meaning profiles with more optional fields can score higher than baseline profiles
* Exact label matching after normalization can miss closely related genres or moods because there is no partial credit for near matches
* Input guardrails reject out-of-range or non-finite values (such as `target_energy` outside `[0.0, 1.0]`) with a `ValueError` rather than silently zeroing scores
* The small, synthetic catalog cannot establish real-world listener preferences or fairness across diverse listeners

## 5. Evaluation Process

* **Profile & boundary checks**: Evaluated standard and edge profiles including High-Energy Pop (`Gym Hero`, `4.00/4`), Chill Lofi (`Midnight Coding`, `3.98/4`, followed closely by `Library Rain` at `3.95/4`), conflicting and case-insensitive profiles, `k=0`, and out-of-range energy inputs (`target_energy=2.0` rejected with `ValueError`)
* **Advanced feature profile**: Tested a multi-attribute profile (`funk` / `playful` / target energy `0.78` plus `popularity=58`, `release_decade=2010s`, `groovy` and `energetic` tags, `English`, and `instrumentalness=0.10`), where `Velvet Groove` ranked first at `9.00/9` because its synthetic attributes matched all selected criteria
* **Weight-shift sensitivity experiment**: Compared default weights against `weight_shift=True` (halving genre weight from `2.0` to `1.0` and doubling energy weight from `1.0` to `2.0`, keeping mood at `1.0`), observing that `Gym Hero` stayed first while `Storm Runner` moved ahead of `Sunrise City` due to closer energy proximity
*  **Automated tests & evaluation harness**: Ran `pytest` across 51 tests (46 in `tests/test_recommender.py` and 5 in `tests/test_evaluator.py`) covering boundary values, invalid inputs, tie ordering, `k=0`, advanced attributes, weight shifts, CSV loading, evaluator checks, and consistency between class and functional APIs; all passed, and the 5-case evaluation harness (`src/evaluator.py` via `python3 -m src.main --eval`) passed `5/5`, confirming intended logic behavior rather than real-world listener satisfaction

## 6. Intended Use and Non-Intended Use

This system is intended for educational demonstrations, experimentation with content-based scoring weights, guardrail validation, and lightweight evaluation harnesses. It is not intended for production music recommendation or predicting individual listener enjoyment, as it has no listening history, user ratings, collaborative filtering, or verified real-world metadata.

## 7. Limitations and Risks

* **Synthetic & small data**: The 18-track catalog and synthetic extended attributes limit generalizability and cannot model real streaming behavior
* **Rigid matching & score scale shifts**: Exact string matching can overlook adjacent genres/moods, and adding optional preferences can raise score ceilings relative to baseline profiles
* **Code maintainability & float comparisons**: Repeated validation/scoring blocks across optional features and duplicated weight/ceiling assumptions across modules increase maintenance risk, while exact floating-point comparisons in tests can be brittle compared to approximate checks

## 8. Ideas for Improvement

* Collect real listener ratings or feedback to evaluate recommendation alignment beyond rule checks
* Add partial credit for related genres and moods, and allow configurable weights from a single source of truth
* Replace synthetic metadata with verified data, expand and balance the catalog, and consolidate shared validation and scoring helpers

## 9. Reflection on AI Collaboration and System Design

* **How AI was used**: AI tools were used to help brainstorm feature extensions, draft scoring and evaluation helpers, refine tests, and structure documentation while keeping project structure, requirements, and verification under manual control
* **Suggestion accepted**: I accepted the `weight_shift` sensitivity experiment (`genre_weight=1.0`, `energy_weight=2.0`, `mood=1.0`) and structured evaluation cases to test ranking shifts and guardrails without changing default behavior
* **Suggestion revised / rejected**: I revised mismatched argument ordering and `(song, score, reasons)` tuple handling when wiring evaluation checks to `recommend_songs`, and adjusted single-feature tests to compare against the 4-point baseline rather than trusting unverified assumptions
* **Learning & next steps**: Changing weights showed how small scoring choices reshape rankings—making a simple label-and-number rule feel like a tailored pick even without knowing real listener taste—so verifying code against real data and tests is essential before moving on to listener feedback and cleaner modular helpers
