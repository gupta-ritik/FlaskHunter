from flakehunter.trends import summary


def test_summary_has_timing() -> None:
    assert "2.50" in summary(
        {
            "correct_flakes": 8,
            "flakes": 10,
            "stable_false_positives": 0,
            "timeouts": 0,
            "unknown_flakes": 2,
        },
        [2.5],
        "sha",
        "image",
    )
