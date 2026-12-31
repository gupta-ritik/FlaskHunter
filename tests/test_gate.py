from flakehunter.gate import accepted


def test_missing_trial_blocks_fix() -> None:
    assert not accepted(["match", "pass"] * 2, ["pass"] * 49, "pass")
    assert not accepted(["match", "pass"] * 2, ["pass"] * 50, "skip")
    assert not accepted(["error", "pass"] * 2, ["pass"] * 50, "pass")


def test_every_position_required() -> None:
    base = ["match", "pass"] * 2
    assert accepted(base, ["pass"] * 50, "pass")
    for bad in ("fail", "skip", "xfail", "timeout", "error", "missing"):
        assert not accepted(base, ["pass"] * 49 + [bad], "pass")
