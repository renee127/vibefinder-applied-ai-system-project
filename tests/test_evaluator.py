import pytest

from src.evaluator import run_evaluation_suite, validate_recommendation_output
from src.recommender import load_songs, recommend_songs


def test_validate_recommendation_output_accepts_valid_results():
    songs = load_songs("data/songs.csv")
    prefs = {
        "favorite_genre": "pop",
        "favorite_mood": "intense",
        "target_energy": 0.93,
    }
    recs = recommend_songs(prefs, songs, k=3)
    validate_recommendation_output(recs, k=3)


def test_validate_recommendation_output_zero_k():
    validate_recommendation_output([], k=0)


def test_validate_recommendation_output_rejects_bad_order():
    bad_recs = [
        ({"title": "Song A"}, 1.5, "Reason A"),
        ({"title": "Song B"}, 2.5, "Reason B"),
    ]
    with pytest.raises((AssertionError, ValueError)):
        validate_recommendation_output(bad_recs, k=2)


def test_validate_recommendation_output_rejects_negative_score():
    bad_recs = [({"title": "Song A"}, -0.1, "Reason A")]
    with pytest.raises((AssertionError, ValueError)):
        validate_recommendation_output(bad_recs, k=1)


def test_validate_recommendation_output_rejects_empty_reason():
    bad_recs = [({"title": "Song A"}, 2.0, "")]
    with pytest.raises((AssertionError, ValueError)):
        validate_recommendation_output(bad_recs, k=1)


def test_run_evaluation_suite_passes():
    results = run_evaluation_suite()
    assert results is not None
