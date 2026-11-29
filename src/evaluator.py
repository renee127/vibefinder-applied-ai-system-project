"""Reliability checks and evaluation runner for VibeFinder recommendations."""

from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from src.recommender import recommend_songs, score_song


@dataclass
class EvaluationCase:
    name: str
    user_prefs: Dict[str, Any]
    k: int = 5
    weight_shift: bool = False
    expect_error: bool = False
    min_top_score: Optional[float] = None
    max_top_score: Optional[float] = None


@dataclass
class EvaluationResult:
    case_name: str
    passed: bool
    details: str
    top_song: Optional[str] = None
    top_score: Optional[float] = None


def validate_recommendation_output(
    recommendations: List[tuple],
    k: int,
) -> List[str]:
    """Check structural and score invariants on recommendation results."""
    issues: List[str] = []

    if k < 0:
        issues.append("k must be non-negative")
        return issues

    if len(recommendations) > k:
        issues.append(f"Returned {len(recommendations)} items, exceeding k={k}")

    previous_score: Optional[float] = None
    for idx, item in enumerate(recommendations, start=1):
        if not isinstance(item, tuple) or len(item) != 3:
            issues.append(f"Item {idx} is not a (song, score, reasons) tuple")
            continue

        song, score, reasons = item
        if not isinstance(song, dict):
            issues.append(f"Item {idx} missing valid song dictionary")
            continue

        title = song.get("title")
        if not title or not isinstance(title, str):
            issues.append(f"Item {idx} missing song title")

        if not isinstance(score, (int, float)):
            issues.append(f"Item {idx} missing numeric score")
            continue

        numeric_score = float(score)
        if numeric_score < 0:
            issues.append(f"Item {idx} has negative score {numeric_score}")

        if previous_score is not None and numeric_score > previous_score + 1e-9:
            issues.append(
                f"Results not sorted descending at rank {idx}: {numeric_score} > {previous_score}"
            )
        previous_score = numeric_score

        if not isinstance(reasons, str) or not reasons.strip():
            issues.append(f"Item {idx} missing non-empty reasons explanation")

    return issues


def default_evaluation_suite() -> List[EvaluationCase]:
    """Return a repeatable set of standard, edge, and adversarial profiles."""
    return [
        EvaluationCase(
            name="High-Energy Pop",
            user_prefs={
                "favorite_genre": "pop",
                "favorite_mood": "intense",
                "target_energy": 0.93,
            },
            k=5,
            min_top_score=1.0,
        ),
        EvaluationCase(
            name="Chill Lofi",
            user_prefs={
                "favorite_genre": "lofi",
                "favorite_mood": "chill",
                "target_energy": 0.40,
            },
            k=5,
            min_top_score=1.0,
        ),
        EvaluationCase(
            name="Conflicting Profile",
            user_prefs={
                "favorite_genre": "metal",
                "favorite_mood": "melancholic",
                "target_energy": 0.96,
            },
            k=5,
            max_top_score=4.0,
        ),
        EvaluationCase(
            name="Zero K Boundary",
            user_prefs={
                "favorite_genre": "pop",
                "favorite_mood": "chill",
                "target_energy": 0.50,
            },
            k=0,
        ),
        EvaluationCase(
            name="Invalid Out-of-Range Energy",
            user_prefs={
                "favorite_genre": "country",
                "favorite_mood": "serene",
                "target_energy": 2.0,
            },
            k=5,
            expect_error=True,
        ),
    ]


def run_evaluation_suite(
    songs: List[Dict[str, Any]],
    cases: Optional[List[EvaluationCase]] = None,
) -> List[EvaluationResult]:
    """Execute evaluation cases and return pass/fail results."""
    suite = cases if cases is not None else default_evaluation_suite()
    results: List[EvaluationResult] = []

    for case in suite:
        try:
            recs = recommend_songs(
                case.user_prefs,
                songs,
                k=case.k,
                weight_shift=case.weight_shift,
            )
        except Exception as exc:  # noqa: BLE001
            if case.expect_error:
                results.append(
                    EvaluationResult(
                        case_name=case.name,
                        passed=True,
                        details=f"Rejected as expected ({type(exc).__name__}: {exc})",
                    )
                )
            else:
                results.append(
                    EvaluationResult(
                        case_name=case.name,
                        passed=False,
                        details=f"Unexpected error ({type(exc).__name__}: {exc})",
                    )
                )
            continue

        if case.expect_error:
            results.append(
                EvaluationResult(
                    case_name=case.name,
                    passed=False,
                    details="Expected an error, but recommendation succeeded",
                )
            )
            continue

        issues = validate_recommendation_output(recs, case.k)
        top_song = recs[0][0].get("title") if recs else None
        top_score = float(recs[0][1]) if recs else None

        if top_score is not None and case.min_top_score is not None:
            if top_score < case.min_top_score:
                issues.append(
                    f"Top score {top_score:.2f} below minimum {case.min_top_score:.2f}"
                )

        if top_score is not None and case.max_top_score is not None:
            if top_score > case.max_top_score:
                issues.append(
                    f"Top score {top_score:.2f} above maximum {case.max_top_score:.2f}"
                )

        if issues:
            results.append(
                EvaluationResult(
                    case_name=case.name,
                    passed=False,
                    details="; ".join(issues),
                    top_song=top_song,
                    top_score=top_score,
                )
            )
        else:
            summary = (
                f"Top pick: {top_song} ({top_score:.2f})"
                if top_song is not None and top_score is not None
                else f"Returned {len(recs)} items cleanly"
            )
            results.append(
                EvaluationResult(
                    case_name=case.name,
                    passed=True,
                    details=summary,
                    top_song=top_song,
                    top_score=top_score,
                )
            )

    return results


def format_evaluation_report(results: List[EvaluationResult]) -> str:
    """Format evaluation results into a readable text report."""
    passed_count = sum(1 for r in results if r.passed)
    lines = [
        f"Evaluation Summary: {passed_count}/{len(results)} passed",
        "-" * 52,
    ]
    for r in results:
        status = "PASS" if r.passed else "FAIL"
        lines.append(f"[{status}] {r.case_name}: {r.details}")
    return "\n".join(lines)


def verify_single_score_consistency(song: Dict[str, Any], user_prefs: Dict[str, Any]) -> bool:
    """Confirm score_song returns a non-negative score and non-empty explanation list."""
    score, reasons = score_song(user_prefs, song)
    return isinstance(score, (int, float)) and score >= 0 and len(reasons) > 0
