"""Download two pinned source archives. Run the tests only inside Docker."""

import hashlib
import subprocess
import tempfile
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[2]
CASES = {
    "md": (
        "didix21/mdutils",
        "2ef859ecc1e4f1a3e24f4150c96f61180bc57ceb",
        "785CDFE1335AF8C9277F5BF65F87FA306C67AE32E49031D3E12D9343D7E08621",
    ),
    "meter": (
        "ganehag/pyMeterBus",
        "bc853aa38ac6b10301bdf97f13ac25b36985316f",
        "0377174B5A6A179185934D4D5ADFA898DB759F84AE8AC1918204E7F4F13070FB",
    ),
}


def main() -> None:
    with tempfile.TemporaryDirectory(
        dir=ROOT / "tests", prefix=".archive-"
    ) as directory:
        context = Path(directory)
        for filename in ("Dockerfile", "replay.sh"):
            source = Path(__file__).with_name(filename)
            (context / filename).write_bytes(
                source.read_bytes().replace(b"\r\n", b"\n")
            )
        for case, (repo, sha, expected) in CASES.items():
            with urlopen(
                f"https://codeload.github.com/{repo}/tar.gz/{sha}", timeout=60
            ) as response:
                data = response.read(32 * 1024 * 1024)
            if hashlib.sha256(data).hexdigest().upper() != expected:
                raise ValueError(
                    f"Archive changed for {repo}. Inspect upstream before replay."
                )
            (context / f"{case}.tar.gz").write_bytes(data)
        subprocess.run(
            ["docker", "build", "-t", "fh-upstream:local", str(context)],
            timeout=300,
            check=True,
        )
    folder = ROOT / "reports"
    folder.mkdir(exist_ok=True)
    for case in CASES:
        cmd = [
            "docker",
            "run",
            "--rm",
            "--network=none",
            "--cap-drop=ALL",
            "--read-only",
            "--tmpfs",
            "/tmp:rw,nosuid,noexec,size=64m",
            "--pids-limit=64",
            "--memory=256m",
            "--cpus=1",
            "--security-opt=no-new-privileges",
            "fh-upstream:local",
            case,
        ]
        result = subprocess.run(cmd, check=True, capture_output=True, timeout=90)
        (folder / f"{case}.log").write_bytes(result.stdout)
        print(case, "two passing controls and two matching failures")


if __name__ == "__main__":
    main()
