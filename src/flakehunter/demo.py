"""Rehearse both delivery outcomes offline, using only trusted demo inputs."""

import json
import subprocess
import sys
from pathlib import Path
from typing import Any

from flakehunter.gate import verify
from flakehunter.publish import decision, propose


def check(report: dict[str, Any], expected: str) -> None:
    if report.get("passed") is not (expected == "fix") or decision(report) != expected:
        raise ValueError(f"Expected {expected}")


def main() -> None:
    root = Path.cwd()
    if not (root / "demo_repo/pytest.ini").is_file():
        raise ValueError("Start from the project root")
    subprocess.run(
        ["docker", "build", "-t", "flakehunter-replay:local", "sandbox"],
        check=True,
        timeout=300,
    )
    subprocess.run(
        [
            sys.executable,
            "-c",
            "from flakehunter.cli import app; app()",
            "investigate",
            "--history",
            "tests/fixtures/slice/history",
            "--repo",
            "demo_repo",
        ],
        check=True,
        timeout=360,
    )
    for kind in ("quarantine", "fix"):
        path = verify(root, reject=kind == "quarantine")
        report = json.loads(path.read_text(encoding="utf-8"))
        check(report, kind)
        preview = propose(path)
        print(f"{kind}: {report['elapsed_s']:.2f}s | {path.name}")
        print(json.loads(preview.read_text(encoding="utf-8"))["pr"]["body"])


if __name__ == "__main__":
    main()
