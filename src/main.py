"""
Command line runner for the Music Recommender Simulation.

This file stress-tests the recommender with several taste profiles
and optionally runs the reliability evaluation suite.
"""

import argparse
from textwrap import wrap

try:
    from .evaluator import format_evaluation_report, run_evaluation_suite
    from .recommender import load_songs, recommend_songs
except ImportError:  # pragma: no cover - supports running as a script
    from evaluator import format_evaluation_report, run_evaluation_suite
    from recommender import load_songs, recommend_songs

ADVANCED_PREFERENCE_KEYS = (
    "target_popularity",
    "preferred_release_decade",
    "preferred_mood_tags",
    "preferred_language",
    "target_instrumentalness",
)


def print_recommendation_table(
    recommendations: list[tuple[dict, float, str]],
    max_score: int = 4,
) -> None:
    """Print ranked songs, scores, and wrapped scoring reasons in an ASCII table."""
    widths = (4, 20, 8, 54)
    headers = ("Rank", "Song", "Score", "Reasons")

    def border() -> str:
        return "+" + "+".join("-" * (width + 2) for width in widths) + "+"

    def row(cells: tuple[str, ...]) -> str:
        return "| " + " | ".join(
            cell.ljust(width) for cell, width in zip(cells, widths)
        ) + " |"

    print(border())
    print(row(headers))
    print(border())
    for rank, (song, score, explanation) in enumerate(recommendations, start=1):
        reason_lines = wrap(explanation, width=widths[3]) or [""]
        for line_index, reason_line in enumerate(reason_lines):
            print(
                row(
                    (
                        str(rank) if line_index == 0 else "",
                        song["title"] if line_index == 0 else "",
                        f"{score:.2f}/{max_score}" if line_index == 0 else "",
                        reason_line,
                    )
                )
            )
        print(border())


def score_ceiling(user_prefs: dict) -> int:
    """Return the maximum score for the preferences supplied by the user."""
    return 4 + sum(
        user_prefs.get(key) is not None
        for key in ADVANCED_PREFERENCE_KEYS
    )


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse CLI arguments for the recommender runner."""
    parser = argparse.ArgumentParser(
        description="VibeFinder Music Recommender Simulation CLI"
    )
    parser.add_argument(
        "--eval",
        action="store_true",
        help="Run the reliability evaluation suite after profile demonstrations",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)
    songs = load_songs("data/songs.csv")
    print(f"Loaded songs: {len(songs)}")

    profiles = [
        (
            "High-Energy Pop",
            {
                "favorite_genre": "pop",
                "favorite_mood": "intense",
                "target_energy": 0.93,
            },
        ),
        (
            "Chill Lofi",
            {
                "favorite_genre": "lofi",
                "favorite_mood": "chill",
                "target_energy": 0.4,
            },
        ),
        (
            "Deep Intense Rock",
            {
                "favorite_genre": "rock",
                "favorite_mood": "intense",
                "target_energy": 0.91,
            },
        ),
        (
            "Conflicting: Metal / Melancholic / High Energy",
            {
                "favorite_genre": "metal",
                "favorite_mood": "melancholic",
                "target_energy": 0.96,
            },
        ),
        (
            "Out-of-Range Energy Target",
            {
                "favorite_genre": "country",
                "favorite_mood": "serene",
                "target_energy": 2.0,
            },
        ),
        (
            "Case-Insensitive Labels / Exact Energy",
            {
                "favorite_genre": "LoFi",
                "favorite_mood": "CHILL",
                "target_energy": 0.40,
            },
        ),
        (
            "Advanced Feature Mix",
            {
                "favorite_genre": "funk",
                "favorite_mood": "playful",
                "target_energy": 0.78,
                "target_popularity": 58,
                "preferred_release_decade": 2010,
                "preferred_mood_tags": ["groovy", "energetic"],
                "preferred_language": "English",
                "target_instrumentalness": 0.10,
            },
        ),
    ]

    for profile_name, user_prefs in profiles:
        try:
            recommendations = recommend_songs(user_prefs, songs, k=5)
        except ValueError as error:
            print(f"\nRejected profile {profile_name}: {error}")
            continue

        print(
            f"\nTop recommendations for {profile_name} "
            f"({user_prefs['favorite_genre']} / {user_prefs['favorite_mood']}, "
            f"target energy: {user_prefs['target_energy']:.2f}):\n"
        )
        print_recommendation_table(
            recommendations,
            max_score=score_ceiling(user_prefs),
        )

    experiment_profile_name, experiment_profile = profiles[0]
    experiment_recommendations = recommend_songs(
        experiment_profile,
        songs,
        k=5,
        weight_shift=True,
    )
    print(
        f"\nWeight-shift experiment for {experiment_profile_name} "
        "(genre 2 -> 1, energy 1 -> 2, mood stays 1):\n"
    )
    print_recommendation_table(
        experiment_recommendations,
        max_score=score_ceiling(experiment_profile),
    )

    if args.eval:
        print()
        eval_results = run_evaluation_suite(songs)
        print(format_evaluation_report(eval_results))


if __name__ == "__main__":
    main()
