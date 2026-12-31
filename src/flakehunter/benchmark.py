"""Paired, offline synthetic experiments with a separate scoring step."""

import json
import subprocess
import sys
from pathlib import Path
from time import monotonic
from uuid import uuid4

PROBES = (
    "order_dependence",
    "shared_state",
    "timing",
    "clock_timezone",
    "randomness",
    "network",
)


def diagnose(matches: dict[str, list[bool]]) -> str:
    leaders = [name for name, results in matches.items() if sum(results) >= 2]
    return leaders[0] if len(leaders) == 1 else "unknown"


def benchmark(root: Path, docker: bool) -> Path:
    command = [sys.executable, "-IB", str(root / "benchmark/probe.py")]
    if docker:
        command = [
            "docker",
            "run",
            "--rm",
            "--network=none",
            "--read-only",
            "--cap-drop=ALL",
            "--security-opt=no-new-privileges",
            "--pids-limit=64",
            "--memory=256m",
            "--cpus=1",
            "--user=65534:65534",
            "flakehunter-probe:local",
        ]
    predictions = []
    for case in range(20):
        started = monotonic()
        evidence: dict[str, list[str]] = {}
        matches: dict[str, list[bool]] = {}
        try:
            for probe in PROBES:
                end = min(started + 570, monotonic() + 90)
                matches[probe] = []
                for _ in range(2):
                    for arm in ("control", probe):
                        remaining = end - monotonic()
                        if remaining <= 0:
                            raise TimeoutError
                        result = subprocess.run(
                            [*command, str(case), arm],
                            capture_output=True,
                            text=True,
                            timeout=remaining,
                            check=False,
                        )
                        if result.returncode not in (0, 1) or result.stderr:
                            raise RuntimeError("Probe infrastructure failure")
                        outcome = result.stdout.strip() if result.returncode else "pass"
                        evidence.setdefault(arm, []).append(outcome)
                    matches[probe].append(
                        evidence["control"][-1] == "pass"
                        and evidence[probe][-1] not in ("", "pass")
                        and evidence[probe][0] == evidence[probe][-1]
                    )
            cause = diagnose(matches)
            if any(value != "pass" for value in evidence["control"]):
                cause = "unknown"
        except (TimeoutError, subprocess.TimeoutExpired):
            cause = "timeout"
        predictions.append(
            {
                "case": case,
                "cause": cause,
                "elapsed_s": monotonic() - started,
                "evidence": evidence,
            }
        )
    reports = root / "reports"
    reports.mkdir(exist_ok=True)
    path = reports / f"predictions-{uuid4().hex}.json"
    path.write_text(
        json.dumps({"command": command, "cases": predictions}, indent=2),
        encoding="utf-8",
    )
    return path


def score(path: Path, labels: Path) -> dict[str, int]:
    expected = json.loads(labels.read_text(encoding="utf-8"))
    cases = json.loads(path.read_text(encoding="utf-8"))["cases"]
    indexed = {row["case"]: row["cause"] for row in cases}
    if (
        len(expected) != 20
        or len(indexed) != len(cases)
        or not indexed.keys() <= set(range(20))
    ):
        raise ValueError("Expected unique case IDs from 0 to 19")
    pairs = [(indexed.get(i, "unknown"), label) for i, label in enumerate(expected)]
    return {
        "correct_flakes": sum(
            actual == label for actual, label in pairs if label != "stable"
        ),
        "flakes": len(expected) - expected.count("stable"),
        "stable_false_positives": sum(
            actual not in ("unknown", "timeout")
            for actual, label in pairs
            if label == "stable"
        ),
        "timeouts": sum(actual == "timeout" for actual, _ in pairs),
        "unknown_flakes": sum(
            actual == "unknown" and label != "stable" for actual, label in pairs
        ),
    }
