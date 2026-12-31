import json
import shutil
import subprocess
from pathlib import Path

import pytest
from typer.testing import CliRunner

from flakehunter.cli import app
from flakehunter.gate import FIRST, TARGET, accepted


def test_missing_trial_blocks_fix() -> None:
    assert not accepted(["match", "pass"] * 2, ["pass"] * 49, "pass")
    assert not accepted(["match", "pass"] * 2, ["pass"] * 50, "skip")
    assert not accepted(["error", "pass"] * 2, ["pass"] * 50, "pass")


def test_every_position_required() -> None:
    base = ["match", "pass"] * 2
    assert accepted(base, ["pass"] * 50, "pass")
    for bad in ("fail", "skip", "xfail", "timeout", "error", "missing"):
        assert not accepted(base, ["pass"] * 49 + [bad], "pass")


@pytest.mark.parametrize("mode", ["clean", "skip", "timeout", "missing", "wrong"])
def test_cli_gate(mode: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root = Path(__file__).resolve().parents[1]
    for rel in ["demo_repo", "tests/fixtures/slice/history"]:
        shutil.copytree(
            root / rel,
            tmp_path / rel,
            ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"),
        )
    monkeypatch.chdir(tmp_path)
    count = 0
    monkeypatch.setattr(subprocess, "check_output", lambda *a, **kw: "fixture")

    def fake(args: list[str], **kwargs: object) -> subprocess.CompletedProcess[bytes]:
        nonlocal count
        if args[1] == "rm":
            return subprocess.CompletedProcess(args, 0)
        count += 1
        nodes = args[args.index("no:cacheprovider") + 1 :]
        if count in (1, 3):
            sig = "other" if mode == "wrong" else "shared state was changed"
            return subprocess.CompletedProcess(
                args,
                1,
                f"{FIRST} PASSED\n{TARGET} FAILED\nE   AssertionError: {sig}".encode(),
            )
        if count == 5:
            if mode == "timeout":
                raise subprocess.TimeoutExpired(args, 1)
            if mode in ("skip", "missing"):
                return subprocess.CompletedProcess(
                    args, 0, f"{FIRST} PASSED\n{TARGET} {mode}".encode()
                )
        output = "\n".join(node + " PASSED" for node in nodes)
        return subprocess.CompletedProcess(
            args, 0, f"{output}\n{len(nodes)} passed".encode()
        )

    monkeypatch.setattr(subprocess, "run", fake)
    result = CliRunner().invoke(app, ["verify"])
    assert result.exit_code == (0 if mode == "clean" else 1), result.output
    report = json.loads(next((tmp_path / "reports").glob("gate-*.json")).read_text())
    assert len(report["records"]) == (
        55 if mode == "clean" else 4 if mode == "wrong" else 5
    )
