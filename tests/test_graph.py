from flakehunter.graph import investigate


def test_abstain_on_bad_control() -> None:
    assert investigate(lambda arm: 1)["cause"] == "unknown"


def test_two_pairs() -> None:
    assert investigate(lambda arm: int(arm == "trigger"))["cause"] == "order_dependence"
