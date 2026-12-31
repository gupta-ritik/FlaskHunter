"""Real paired verification of the trusted demo cleanup template."""

import hashlib
import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from time import monotonic
from uuid import uuid4

from flakehunter.sandbox import docker_args

FILE = "tests/test_order.py"
TARGET = FILE + "::test_starts_clean"
FIRST = FILE + "::test_changes_state"
SUITE = [FIRST, TARGET, FILE + "::test_explicit_format"]
MATRIX = ["trigger"] * 35 + ["control"] * 15
BLOCK = '''    DEFAULT_OPTIONS["format"] = "json"
    assert options_for("json")["format"] == "json"'''
FIX = """    previous = DEFAULT_OPTIONS.copy()
    try:
        DEFAULT_OPTIONS["format"] = "json"
        assert options_for("json")["format"] == "json"
    finally:
        DEFAULT_OPTIONS.clear()
        DEFAULT_OPTIONS.update(previous)"""


def accepted(base: list[str], trials: list[str], suite: str) -> bool:
    return base == ["match", "pass"] * 2 and trials == ["pass"] * 50 and suite == "pass"


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def verify(root: Path, reject: bool = False) -> Path:
    started = monotonic()
    image = subprocess.check_output(
        [
            "docker",
            "image",
            "inspect",
            "--format",
            "{{.Id}}",
            "flakehunter-replay:local",
        ],
        text=True,
        timeout=15,
    ).strip()
    sha = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=root, text=True, timeout=10
    ).strip()
    history = root / "tests/fixtures/slice/history"
    from flakehunter.history import detect_candidates, load_history

    signatures = [
        c.signatures
        for c in detect_candidates(load_history(history))
        if c.node_id == TARGET
    ]
    signature = "AssertionError: shared state was changed"
    if signatures != [[signature]]:
        raise ValueError("Missing or ambiguous history")
    records = []
    with tempfile.TemporaryDirectory(prefix=".fh-", dir=root / "tests") as tmp:
        repo = Path(tmp) / "suite"
        for rel in [FILE, "demo_state/__init__.py", "pytest.ini"]:
            (repo / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(root / "demo_repo" / rel, repo / rel)
        source = (repo / FILE).read_bytes()
        edit = source.decode().replace("\r\n", "\n")
        if edit.count(BLOCK) != 1:
            raise ValueError("Unexpected base")
        candidate = (edit if reject else edit.replace(BLOCK, FIX)).encode()

        def trial(arm: str) -> str:
            nodes = {"trigger": [FIRST, TARGET], "control": [TARGET], "suite": SUITE}[
                arm
            ]
            name = "fh-" + uuid4().hex
            args = [
                *docker_args(name),
                "--mount",
                f"type=bind,source={repo},target=/work,readonly",
                "--workdir=/work",
                "--entrypoint=python",
                image,
                "-B",
                "-m",
                "pytest",
                "-v",
                "--color=no",
                "-p",
                "no:cacheprovider",
                *nodes,
            ]
            now = monotonic()
            outcome = "timeout"
            remaining = 600 - (now - started)
            if remaining > 0:
                try:
                    result = subprocess.run(
                        args,
                        check=False,
                        capture_output=True,
                        timeout=min(30, remaining),
                    )
                    output = result.stdout.decode(errors="replace")
                    outcome = "error"
                    if (
                        result.returncode == 0
                        and all(node + " PASSED" in output for node in nodes)
                        and f"{len(nodes)} passed" in output
                    ):
                        outcome = "pass"
                    elif (
                        result.returncode == 1
                        and arm == "trigger"
                        and FIRST + " PASSED" in output
                        and TARGET + " FAILED" in output
                        and any(
                            line.startswith("E ") and line[1:].strip() == signature
                            for line in output.splitlines()
                        )
                    ):
                        outcome = "match"
                except subprocess.TimeoutExpired:
                    subprocess.run(["docker", "rm", "-f", name], timeout=10, check=True)
            records.append(
                {
                    "arm": arm,
                    "nodes": nodes,
                    "outcome": outcome,
                    "elapsed_s": monotonic() - now,
                }
            )
            return outcome

        base = [trial(arm) for arm in ["trigger", "control"] * 2]
        runs = []
        suite = "incomplete"
        if base == ["match", "pass"] * 2:
            (repo / FILE).write_bytes(candidate)
            for arm in MATRIX:
                runs.append(trial(arm))
                if runs[-1] != "pass":
                    break
            if runs == ["pass"] * 50:
                suite = trial("suite")
    passed = accepted(base, runs, suite) and monotonic() - started <= 600
    path = root / "reports" / f"gate-{uuid4().hex}.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(
        json.dumps(
            {
                "base_sha": sha,
                "image": image,
                "node": TARGET,
                "signature": signature,
                "matrix": MATRIX,
                "records": records,
                "base_digest": digest(source),
                "candidate_digest": digest(candidate),
                "passed": passed,
                "elapsed_s": monotonic() - started,
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    return path
