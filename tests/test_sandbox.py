import pytest

from flakehunter.sandbox import run_probe


def test_invalid_arm() -> None:
    with pytest.raises(ValueError):
        run_probe("--privileged")
