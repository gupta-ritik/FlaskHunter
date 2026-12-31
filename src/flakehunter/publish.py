"""Dry-run first, fixed-path draft delivery for the trusted demo workflow."""

import json
import os
import subprocess
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from flakehunter.gate import BLOCK, FILE, FIRST, FIX, MATRIX, SUITE, TARGET, digest


def decision(report: dict[str, Any]) -> str:
    records = report["records"]
    arms = ["trigger", "control"] * 2 + MATRIX + ["suite"]
    if (
        not 5 <= len(records) <= len(arms)
        or report.get("matrix") != MATRIX
        or report.get("node") != TARGET
    ):
        raise ValueError("Incomplete reproduction or wrong matrix")
    for row, arm in zip(records, arms):
        expected = {"trigger": [FIRST, TARGET], "control": [TARGET], "suite": SUITE}[
            arm
        ]
        if row["arm"] != arm or row["nodes"] != expected:
            raise ValueError("Unexpected execution order")
    outcomes = [row["outcome"] for row in records]
    if outcomes[:4] != ["match", "pass"] * 2:
        raise ValueError("Base not confirmed")
    if report["passed"] is False:
        return "quarantine"
    if (
        report["passed"] is not True
        or outcomes[4:] != ["pass"] * 51
        or not 0 < report["elapsed_s"] <= 600
    ):
        raise ValueError("Invalid verification")
    return "fix"


def api(endpoint: str, data: dict[str, Any] | None = None) -> Any:
    cmd = ["gh", "api", "repos/{owner}/{repo}/" + endpoint]
    if data is not None:
        cmd.extend(["--input", "-"])
    return json.loads(
        subprocess.check_output(
            cmd,
            input=json.dumps(data).encode() if data is not None else None,
            timeout=30,
        )
    )


def request_review(number: int) -> None:
    endpoint = f"issues/{number}/comments"
    page = 1
    while True:
        rows = api(f"{endpoint}?per_page=100&page={page}")
        if any((row.get("body") or "").strip() == "@codex review" for row in rows):
            return
        if len(rows) < 100:
            break
        page += 1
    api(endpoint, {"body": "@codex review"})


def propose(path: Path, publish: bool = False) -> Path:
    report = json.loads(path.read_text(encoding="utf-8"))
    kind = decision(report)
    sha = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    source = Path("demo_repo", FILE).read_bytes()
    edit = source.decode().replace("\r\n", "\n")
    candidate = edit.replace(BLOCK, FIX)
    if (
        report["base_sha"] != sha
        or report["base_digest"] != digest(source)
        or edit.count(BLOCK) != 1
        or report["candidate_digest"]
        not in (
            {digest(candidate.encode())}
            if kind == "fix"
            else {digest(candidate.encode()), digest(edit.encode())}
        )
    ):
        raise ValueError("Stale checkout or candidate")
    owner = os.environ.get("GITHUB_REPOSITORY_OWNER", "gupta-ritik")
    expiry = (datetime.now(UTC).date() + timedelta(days=14)).isoformat()
    branch = "flakehunter/" + sha[:16] + "-order"
    filename = (
        "demo_repo/" + FILE if kind == "fix" else ".flakehunter/quarantine/order.json"
    )
    content = (
        candidate
        if kind == "fix"
        else json.dumps(
            {
                "owner": owner,
                "expires": expiry,
                "node": TARGET,
                "recheck": "flakehunter verify",
            },
            indent=2,
        )
        + "\n"
    )
    body = (
        f"Draft {kind} for `{TARGET}` at {sha}. Two matching base failures and two clean controls. "
        f"Candidate passes: {sum(r['outcome'] == 'pass' for r in report['records'][4:54])}/50. "
        f"Suite: {report['records'][-1]['outcome'] if len(report['records']) == 55 else 'incomplete'}. "
        f"Recheck with `flakehunter verify`. Owner @{owner}. Review by {expiry}."
    )
    run = os.getenv("GITHUB_RUN_ID")
    if run:
        body += f" [Runner evidence](https://github.com/{os.environ['GITHUB_REPOSITORY']}/actions/runs/{run})"
    proposal = {
        "title": f"test: {kind} shared state in demo",
        "body": body,
        "head": branch,
        "base": "main",
        "draft": True,
    }
    out = path.with_suffix(".proposal.json")
    out.write_text(
        json.dumps({"pr": proposal, "path": filename, "content": content}, indent=2),
        encoding="utf-8",
    )
    if publish:
        if (
            not run
            or os.getenv("GITHUB_SHA") != sha
            or os.getenv("GITHUB_REF") != "refs/heads/main"
            or os.getenv("GITHUB_EVENT_NAME") != "workflow_dispatch"
            or not os.getenv("GH_TOKEN")
        ):
            raise ValueError("Publication requires an opted-in main run")
        if api("git/ref/heads/main")["object"]["sha"] != sha:
            raise ValueError("Branch moved")
        existing = api(f"pulls?state=all&head={owner}:{branch}")
        if existing:
            if existing[0]["state"] == "open":
                request_review(existing[0]["number"])
            return out
        base = api("git/commits/" + sha)["tree"]["sha"]
        tree = api(
            "git/trees",
            {
                "base_tree": base,
                "tree": [
                    {
                        "path": filename,
                        "mode": "100644",
                        "type": "blob",
                        "content": content,
                    }
                ],
            },
        )["sha"]
        commit = api(
            "git/commits",
            {"message": proposal["title"], "tree": tree, "parents": [sha]},
        )["sha"]
        refs = api("git/matching-refs/heads/" + branch)
        if not refs:
            api("git/refs", {"ref": "refs/heads/" + branch, "sha": commit})
        else:
            prior = api("git/commits/" + refs[0]["object"]["sha"])
            if prior["tree"]["sha"] != tree or [p["sha"] for p in prior["parents"]] != [
                sha
            ]:
                raise ValueError("Existing branch differs")
        pr = api("pulls", proposal)
        request_review(pr["number"])
        print(pr["html_url"])
    return out
