from pathlib import Path

import pytest

from flakehunter.publish import decision


def test_fail_closed() -> None:
    with pytest.raises(ValueError):
        decision({"passed": True, "records": []})


def test_deduplicate_and_fail_on_no_access(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    import json
    import subprocess

    from flakehunter import publish
    from flakehunter.gate import BLOCK, FILE, FIRST, FIX, MATRIX, SUITE, TARGET, digest

    monkeypatch.chdir(tmp_path)
    source = Path("demo_repo", FILE)
    source.parent.mkdir(parents=True)
    source.write_bytes(BLOCK.encode())
    arms = ["trigger", "control"] * 2 + MATRIX + ["suite"]
    records = [
        {
            "arm": arm,
            "nodes": {"trigger": [FIRST, TARGET], "control": [TARGET], "suite": SUITE}[
                arm
            ],
            "outcome": "match" if i in (0, 2) else "pass",
        }
        for i, arm in enumerate(arms)
    ]
    path = tmp_path / "proof.json"
    path.write_text(
        json.dumps(
            {
                "records": records,
                "node": TARGET,
                "matrix": MATRIX,
                "base_digest": digest(BLOCK.encode()),
                "candidate_digest": digest(FIX.encode()),
                "passed": True,
                "base_sha": "abc",
                "elapsed_s": 50,
            }
        )
    )
    monkeypatch.setattr(subprocess, "check_output", lambda *args, **kwargs: "abc")
    for key, value in {
        "GITHUB_REF": "refs/heads/main",
        "GITHUB_RUN_ID": "123",
        "GITHUB_EVENT_NAME": "workflow_dispatch",
        "GITHUB_REPOSITORY": "example/demo",
        "GITHUB_SHA": "abc",
        "GH_TOKEN": "offline-placeholder",
    }.items():
        monkeypatch.setenv(key, value)
    calls: list[str] = []

    def fake(endpoint: str) -> object:
        calls.append(endpoint)
        if endpoint.startswith("pulls?"):
            return [{"number": 2, "state": "open"}]
        if endpoint.startswith("issues/2/comments?"):
            return [{"body": "@codex review"}]
        return {"object": {"sha": "abc"}}

    monkeypatch.setattr(publish, "api", fake)
    assert publish.propose(path, True).exists()
    assert len(calls) == 3 and calls[-1].startswith("issues/2/comments?")
    monkeypatch.delenv("GH_TOKEN")
    with pytest.raises(ValueError):
        publish.propose(path, True)
    assert len(calls) == 3 and calls[-1].startswith("issues/2/comments?")


def test_recover_review(monkeypatch: pytest.MonkeyPatch) -> None:
    from flakehunter import publish

    writes: list[str] = []
    comments: list[dict[str, str]] = []

    def api(endpoint: str, data: dict[str, str] | None = None) -> object:
        if data:
            writes.append(endpoint)
            comments.append(data)
        return comments

    monkeypatch.setattr(publish, "api", api)
    publish.request_review(123)
    publish.request_review(123)
    assert writes == ["issues/123/comments"]
