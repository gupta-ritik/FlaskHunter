from pathlib import Path


def test_replay_evidence() -> None:
    for name in ["md", "meter"]:
        path = Path("docs/proof") / (name + ".log")
        text = path.read_text(encoding="utf-8")
        assert text.count("1 failed, 1 passed") == 2
        assert sum(line.startswith("1 passed") for line in text.splitlines()) == 2
