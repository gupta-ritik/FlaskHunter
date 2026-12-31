from pathlib import Path

from flakehunter.benchmark import diagnose


def test_requires_unique_repeated_failure() -> None:
    assert diagnose({"a": [True, True], "b": [False, False]}) == "a"
    assert diagnose({"a": [True, False]}) == "unknown"
    assert diagnose({"a": [True, True], "b": [True, True]}) == "unknown"


def test_score_counts_missed_flakes_and_stable_flags(tmp_path: Path) -> None:
    import json

    from flakehunter.benchmark import score

    labels = tmp_path / "labels.json"
    predictions = tmp_path / "predictions.json"
    labels.write_text(json.dumps(["timing"] * 10 + ["stable"] * 10), encoding="utf-8")
    cases = [
        {"case": index, "cause": "timing" if index in (0, 10) else "unknown"}
        for index in range(20)
    ]
    predictions.write_text(json.dumps({"cases": cases}), encoding="utf-8")
    assert score(predictions, labels) == {
        "correct_flakes": 1,
        "flakes": 10,
        "stable_false_positives": 1,
        "timeouts": 0,
        "unknown_flakes": 9,
    }


def test_missing_prediction_stays_in_denominator(tmp_path: Path) -> None:
    import json

    from flakehunter.benchmark import score

    labels = tmp_path / "expected.json"
    labels.write_text(json.dumps(["timing"] * 10 + ["stable"] * 10))
    path = tmp_path / "out.json"
    path.write_text('{"cases":[]}')
    assert score(path, labels)["unknown_flakes"] == 10
