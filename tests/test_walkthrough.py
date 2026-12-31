from pathlib import Path

from flakehunter import demo


def test_dry_demo_rejects_false_success(tmp_path: Path) -> None:
    import pytest

    with pytest.raises(ValueError, match="Expected quarantine"):
        demo.check({"passed": True, "records": []}, "quarantine")
