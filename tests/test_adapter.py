from pathlib import Path

import pytest


def test_compare_uses_same_evidence(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from flakehunter import ollama

    path = tmp_path / "input.json"
    path.write_text(
        '{"cases":[{"case":0,"evidence":{"control":["pass"]}}]}', encoding="utf-8"
    )
    calls = []

    def fake(model: str, evidence: dict[str, list[str]]) -> str:
        calls.append((model, evidence))
        return "unknown"

    monkeypatch.setattr(ollama, "rank", fake)
    outputs = ollama.compare(path, ["one", "two"])
    assert calls == [("one", {"control": ["pass"]}), ("two", {"control": ["pass"]})]
    assert len(outputs) == 2


@pytest.mark.parametrize("error", [TimeoutError(), ValueError()])
def test_bad_response(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, error: Exception
) -> None:
    import json

    from flakehunter import ollama

    def reject(model: str, evidence: dict[str, list[str]]) -> str:
        raise error

    monkeypatch.setattr(ollama, "rank", reject)
    path = tmp_path / "frozen.json"
    path.write_text('{"cases":[{"case":0,"evidence":{}}]}', encoding="utf-8")
    expected = "timeout" if isinstance(error, TimeoutError) else "unknown"
    for result in ollama.compare(path, ["one", "two"]):
        assert (
            json.loads(result.read_text(encoding="utf-8"))["cases"][0]["cause"]
            == expected
        )


def test_unavailable_model(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    import json

    from flakehunter import ollama

    class Offline:
        def __init__(self, host: str, port: int, timeout: int):
            assert host == "127.0.0.1"

        def request(self, *args: object) -> None:
            raise ConnectionRefusedError

        def close(self) -> None:
            pass

    monkeypatch.setattr(ollama, "HTTPConnection", Offline)
    path = tmp_path / "input.json"
    path.write_text('{"cases":[{"case":0,"evidence":{}}]}')
    for file in ollama.compare(path, ["first", "second"]):
        assert json.loads(file.read_text())["cases"][0]["cause"] == "unavailable"
