"""Fixed Docker probes for the bundled order fixture."""

import subprocess
from uuid import uuid4

TARGET = "test_order.py::test_starts_clean"
ARMS = {
    "control": [TARGET],
    "trigger": ["test_order.py::test_changes_state", TARGET],
    "isolation": ["test_isolation.py"],
}


def run_probe(arm: str) -> int:
    if arm not in ARMS:
        raise ValueError("Unknown probe")
    name = "fh-" + uuid4().hex
    argv = [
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
        "flakehunter-replay:local",
        *ARMS[arm],
    ]
    try:
        return subprocess.run(argv, timeout=30, check=False).returncode
    except subprocess.TimeoutExpired:
        subprocess.run(["docker", "rm", "-f", name], timeout=10, check=True)
        return 124
