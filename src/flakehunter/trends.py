"""Record deterministic evaluation metadata after predictions are frozen."""

import json
import os
from pathlib import Path


def summary(
    scores: dict[str, int], durations: list[float], sha: str, image: str
) -> str:
    lines = [
        "## Rules-only benchmark",
        "",
        f"Commit `{sha}` - image `{image}`",
        "",
        "| Metric | Value |",
        "|---|---:|",
    ]
    lines.extend(f"| {key} | {value} |" for key, value in scores.items())
    lines.append(f"| Maximum seconds | {max(durations):.2f} |")
    return "\n".join(lines) + "\n"


def record(folder: Path) -> None:
    (path,) = folder.glob("predictions-*.json")
    rows = json.loads(path.read_text(encoding="utf-8"))["cases"]
    scores = json.loads((folder / "score.json").read_text(encoding="utf-8"))
    times = [float(row["elapsed_s"]) for row in rows]
    sha = os.environ["GITHUB_SHA"]
    image = (folder / "image.txt").read_text(encoding="utf-8").strip()
    details = {
        "schema": 1,
        "sha": sha,
        "image": image,
        "config": "rules-paired-2",
        "run": os.environ["GITHUB_RUN_ID"],
        "score": scores,
        "seconds": times,
    }
    (folder / "run.json").write_text(json.dumps(details, indent=2), encoding="utf-8")
    with Path(os.environ["GITHUB_STEP_SUMMARY"]).open("a", encoding="utf-8") as output:
        output.write(summary(scores, times, sha, image))


if __name__ == "__main__":
    record(Path("reports"))
