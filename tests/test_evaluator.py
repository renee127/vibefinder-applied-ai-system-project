from src.evaluator import (
    EvaluationCase,
    format_evaluation_report,
    run_evaluation_suite,
    validate_recommendation_output,
    verify_single_score_consistency,
)
from src.recommender import load_songs, recommend_songs


def test_validate_recommendation_output_valid():
    songs = load_songs("data/songs.csv")
    prefs = {
        "favorite_genre": "pop",
        "favorite_mood": "intense",
        "target_energy": 0.93,
    }
    recs = recommend_songs(prefs, songs, k=3)
    assert validate_recommendation_output(recs, k=3) == []


def test_validate_recommendation_output_catches_issues():
    bad_recs = [
        ({"title": "Song A"}, 1.2, "Reason A"),
        ({"title": "Song B"}, 2.5, ""),
    ]
    issues = validate_recommendation_output(bad_recs, k=1)
    assert len(issues) >= 2


def test_run_evaluation_suite_default():
    songs = load_songs("data/songs.csv")
    results = run_evaluation_suite(songs)
    assert len(results) == 5
    assert all(r.passed for r in results)

    report = format_evaluation_report(results)
    assert "Evaluation Summary: 5/5 passed" in report


def test_run_evaluation_suite_unexpected_error_fails():
    songs = load_songs("data/songs.csv")
    bad_case = [
        EvaluationCase(
            name="Unexpected Bad Energy",
            user_prefs={
                "favorite_genre": "pop",
                "favorite_mood": "chill",
                "target_energy": 5.0,
            },
            expect_error=False,
        )
    ]
    results = run_evaluation_suite(songs, cases=bad_case)
    assert len(results) == 1
    assert not results[0].passed


def test_verify_single_score_consistency():
    songs = load_songs("data/songs.csv")
    prefs = {
        "favorite_genre": "lofi",
        "favorite_mood": "chill",
        "target_energy": 0.40,
    }
    assert verify_single_score_consistency(songs[0], prefs) is True
