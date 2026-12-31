"""Fixed Docker probes for the bundled order fixture."""

import subprocess
import sys
from uuid import uuid4

TARGET = "test_order.py::test_starts_clean"
ARMS = {
    "control": [TARGET],
    "trigger": ["test_order.py::test_changes_state", TARGET],
    "isolation": ["test_isolation.py"],
}


def docker_args(name: str) -> list[str]:
    return  [
        "docker",
        "run",
        "--name",
        name,
        "--rm",
        "--pull=never",
        "--network=none",
        "--cap-drop=ALL",
        "--read-only",
        "--tmpfs",
        "/tmp:rw,noexec,nosuid,size=32m",
        "--security-opt=no-new-privileges",
        "--user=65534:65534",
        "--pids-limit=64",
        "--memory=256m",
        "--cpus=1",
    ]


def run_probe(arm: str) -> int:
    if arm not in ARMS:
        raise ValueError("Unknown probe")
    name = "fh-" + uuid4().hex
    argv = [*docker_args(name), "flakehunter-replay:local", *ARMS[arm]]
    try:
        result = subprocess.run(argv, timeout=30, check=False, capture_output=True)
        if result.returncode:
            print(
                (result.stderr or result.stdout)[-2048:].decode(errors="replace"),
                file=sys.stderr,
            )
        if result.returncode == 1 and (
            arm != "trigger"
            or b"E   AssertionError: shared state was changed" not in result.stdout
            or b"1 failed, 1 passed" not in result.stdout
        ):
            return 2
        return result.returncode
    except subprocess.TimeoutExpired:
        subprocess.run(["docker", "rm", "-f", name], timeout=10, check=True)
        return 124
