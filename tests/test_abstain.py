from flakehunter.benchmark import diagnose


def test_abstain() -> None:
    assert diagnose({}) == "unknown"
