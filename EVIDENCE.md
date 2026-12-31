# Judge index - 1 January 2027

The checked-out PR stack contains more than main. See [the walkthrough](README.md#judge-walkthrough-no-github-login).
This index supersedes status notes in the historical diary below.

| Stage | Artifact | Result and limits |
|---|---|---|
| Understand | [Research](docs/PLAN.md), [exploration](screenshots/01-understand-readonly.png) | Developer costs motivated paired controls. Interviews and production incident still unavailable. |
| Plan | [Design decisions](docs/decisions.md), [scope](docs/issues.md) | Bounded replay and a 50-run threshold. |
| Build | [History](https://github.com/gupta-ritik/FlaskHunter/pull/18), [replay](https://github.com/gupta-ritik/FlaskHunter/pull/19), [gate](src/flakehunter/gate.py) | Two merged implementation PRs. Subsequent work is stacked for review. |
| Test | [Measurements](docs/proof/docker-score.json), [cases](docs/proof/docker-cases.json), [Actions](https://github.com/gupta-ritik/FlaskHunter/actions/runs/53033045103) | Ten of ten synthetic causes correct, 0/10 stable flags, no timeouts or unknown flakes. Slowest of 20 cases took 9.43 s. These are controlled probes. |
| Review | [Review screenshot](screenshots/04-codex-review.png), [gate discussion](https://github.com/gupta-ritik/FlaskHunter/pull/25/files), [draft retry](tests/test_publish.py) | Added subprocess and CLI regression cases and review recovery on retry. No claim of approval. |
| Document | [Judge command](src/flakehunter/demo.py), [case logs](docs/proof), [settings](MODEL_LOG.md) | Rehearsed both delivery paths. Actual effort hidden on several tasks. |
| Ship | [Linux install and action smoke](https://github.com/gupta-ritik/FlaskHunter/actions/runs/53033045176), [release procedure](README.md#release-procedure-for-maintainers) | Clean wheel replay passed. No approved public release or published package. |
| Automate | [Workflow](.github/workflows/benchmark.yml), [skill](.agents/skills/flake-investigation/SKILL.md), [first run](docs/proof/replay-1.txt), [repeat](docs/proof/replay-2.txt) | Followed skill commands twice, both 2/2 trigger and 2/2 control pairs. PR benchmark succeeded. Automatic skill discovery and scheduled trend remain unverified. |

## Verification and impact

[Candidate](docs/proof/gate-fddbf301e2ad41d4836fc5210c0fcfa9.json)
passed 50/50 trials and suite after paired reproduction.
[Unchanged edit](docs/proof/gate-e6dcfb5ba60e494c90c0c8f982d7b19e.json)
failed the first trial. Two earlier runner attempts recorded base errors
because pytest varied its assertion indentation. The classifier now strips
that padding. Those infrastructure errors are excluded from candidate totals.
Live verified fix and quarantine PRs: zero evidenced. Ollama results and GPU
comparison remain unavailable. The [upstream runs](docs/upstream/README.md)
are separate from both the score and the fix claims.

## Historical diary

# FlakeHunter — Codex Evidence Pack



Project: an agent that finds flaky pytest tests, diagnoses the root cause by

re-running them in isolation, and opens a verified fix PR or a quarantine PR.

Challenge: Build with Codex — One-Month Challenge.

Codex surface used: Codex extension in VS Code (Windows), "Ask for approval" mode.

Model log: see MODEL_LOG.md for model and reasoning effort per task.

Project tracking: https://github.com/gupta-ritik/FlaskHunter/issues (13 issues, #3–#15)



---



## 1. Understand

**Date:** 2026-11-23

**What I did:** Asked Codex, in read-only mode, to explain pytest-randomly,

pytest-repeat, freezegun and pytest-socket and how FlakeHunter could use each,

separating "I am sure" from "I suspect".

**Effort:** Medium (needed accurate tool knowledge; no code written).

**Result:** Codex mapped each root cause to a tool: test order/shared state →

pytest-randomly, timing/accumulated state → pytest-repeat, clock/timezone →

freezegun, network → pytest-socket. It also suggested changing one factor per

experiment, which became a design rule for FlakeHunter.

**Verification:** Confirmed no files were changed (Explorer showed only LICENSE).

**Evidence:** screenshots/01-understand-readonly.png

**Environment check (W1-1, #3) · 2026-11-24:** Confirmed the sandbox prerequisites

on the reference laptop: WSL 2.7.14 with `docker-desktop` running on WSL 2,

Docker 29.7.2 with Linux containers (`OSType: linux`), and network isolation

verified — `docker run --rm --network=none alpine ip route` printed no routes.

Docker VM memory is 7.5 GB, so Ollama will run on the Windows host, not in Docker.

**Evidence:** screenshots/07-docker-wsl-check.png





## 2. Plan

**Date:** 2026-11-24

**What I did:** Codex drafted docs/PLAN.md, docs/issues.md and docs/decisions.md

(effort High).

**My review:** The plan was rigorous but too heavy for a solo 4-week build.

**My edits:** Split v1 vs v1.1 scope; added a week-1 vertical slice; added the

Windows Docker/WSL2 risk; added a real-world flaky-test reproduction target;

added verified problem statistics; changed the single model to a 2-model

comparison; added a TL;DR for judges.

**PR:** #16 docs: add plan, issues and ADRs with review edits (merged)

**Evidence:** docs/PLAN.md, docs/issues.md, docs/decisions.md



**Project tracking (2026-11-24):** Used Codex with the GitHub CLI (effort Medium)

to turn docs/issues.md into 13 GitHub issues (W1-1 … W4-3, #3–#15) with

lifecycle and effort labels, a v1 label, and four weekly milestones. Codex

listed existing issues first to avoid duplicates, and I approved each gh

command. docs/issues.md now links each task to its real issue number.

From now on every implementation PR references its issue with "Fixes #N".

**Evidence:** https://github.com/gupta-ritik/FlaskHunter/issues ·

screenshots/05-issues-board.png



## 3. Build



### Project skeleton

**Date:** 2026-11-24

**What I did:** Asked Codex to create the project skeleton: src layout, Typer

CLI with --version, pyproject.toml, one test, CI workflow, .gitignore, README.

**Effort:** Light (boilerplate, no design decisions).

**Result:** 9 files created (+111 lines). Codex ran ruff (all checks passed),

mypy (no issues in 3 source files) and pytest (1 passed).

**My review:** Checked the diff with "View changes" before committing; confirmed

virtual-env and cache folders were git-ignored.

**Commit:** ba14af2 — chore: project skeleton with CI

**Evidence:** screenshots/02-skeleton-checks.png



### W1-2 · Ingest CI history and detect flaky candidates

**Date:** 2026-11-24 · **Issue:** #4 · **PR:** #18 · **Effort:** Medium

**What I did:** Codex implemented local pytest JUnit ingestion,

comparable-attempt grouping (same SHA + same environment), deduplication of

repeated uploads, and the `flakehunter history` CLI. Work was test-first.

**Test-first evidence:** The first test run stopped at collection because the

history module did not exist yet. After implementation, ruff and mypy passed

and pytest reported 8 passing tests.

**Replay:** `flakehunter history tests/fixtures/history` produced one candidate

(one pass, one fail) and warned about the folder with missing metadata.

A separate offline replay used two real pytest-generated reports (one passing,

one failing) with matching SHA and environment. After copying the failed report

into the same attempt folder, the CLI still reported one pass and one fail for

`test_probe.py::test_ci_probe` (deduplication works) and preserved its

`AssertionError` signature.

**My check:** Ran `flakehunter history tests/fixtures/history` myself: exactly

1 candidate (`tests/test_sample.py::TestCases::test_flaky[case.a]`, 1 pass /

1 fail, `AssertionError: value differs`). Confirmed the pass/fail pair on

different environments and the stable failure were NOT flagged.

**Evidence:** screenshots/06-w1-2-candidates.png ·

[acceptance criteria](docs/issues.md#w1-2--ingest-comparable-github-actions-test-results--4) ·

[history format](docs/history-format.md) · [fixture tests](tests/test_history.py)



**W1-3 rules-only replay (2026-11-24).** The test-first run failed with a

missing CLI command and two missing modules. Two locally captured pytest JUnit

reports produced one candidate. The trigger reproduced

`AssertionError: shared state was changed` in all five runs and the control

passed all five. The report classified `order_dependence` with confidence

0.80. Both stable demo tests passed, and the main suite collected 16 passing

tests under `tests/`. Ruff and mypy passed.



**Replay:** `flakehunter investigate --history tests/fixtures/slice/history --repo demo_repo`.

**Evidence:** [captured JUnit history](tests/fixtures/slice/history),

[demo tests](demo_repo/tests/test_order.py), and [integration test](tests/test_slice.py).



## 4. Test

**CI:** First GitHub Actions run (CI #1) passed in 19s on main.

**Evidence:** screenshots/03-ci-green.png

**Test-first practice:** W1-2 tests were written and shown failing before the

implementation (see Build › W1-2).

**Windows sandbox issue (2026-11-24):** A Codex run left three temp folders with

mangled names (`Usersritik.guptaDesktopFlaskHunter.venvhistory-pytest-*`) in the

repo root, owned by the sandbox user. pytest collection failed with

"Access is denied" and my user could not delete them, even with `takeown`.

Codex removed them. Prevented recurrence by restricting pytest to

`testpaths = ["tests"]`, git-ignoring `/Users*/`, and adding an AGENTS.md rule

(use `tmp_path`, never absolute Windows paths for `--basetemp`).

Result: ruff clean, mypy clean, 8 passed.

_To do: flaky demo repo + benchmark (benchmark/measure_flakiness.py results)._



## 5. Review

**Date:** 2026-11-24

**PR:** #2 docs: add AGENTS.md with agent rules and evidence

**What I did:** Requested @codex review via the Codex GitHub integration (manual trigger).

**Result:** "Didn't find any major issues" 👍 on commit 88b1e30.

**My action:** No changes needed; merged.

**Lesson:** First attempt accidentally closed the PR ("Close with comment") and

showed main and branch identical because files weren't committed — learned to

check `git status` before pushing.

**Evidence:** screenshots/04-codex-review.png



| PR | Change | Codex review result | My action |

|---|---|---|---|

| #2 | AGENTS.md + evidence | No major issues 👍 | Merged |

| #16 | Plan, issues, ADRs | <result> | Merged |

| #17 | Link issues | <result> | Merged |

| #18 | W1-2 history ingestion (Fixes #4) | <result> | <action> |



## 6. Document

**Date:** 2026-11-24

**What I did:** Generated AGENTS.md with /init (effort Light).

**My edits:** The generated file was accurate but missing safety rules. I added:

agent rules (tests for every change, never delete failing tests, no internet in

unit tests, no unexplained dependencies, smallest change, run all checks before

finishing), conventional-commit prefixes, a Windows venv activation note, and

corrected the description of EVIDENCE.md. I left out a benchmark rule because

benchmark/ does not exist yet ("only what is true today").

**PR:** #2 (merged after @codex review)

**Evidence:** AGENTS.md, docs/history-format.md (W1-2 input format)



## 7. Ship

_To do: PyPI release, GitHub Action, setup instructions in README._



## 8. Automate

_To do: nightly scheduled workflow running FlakeHunter on its own repo and the demo repo._



---







## Codex capabilities used (running list)

- [x] Read-only exploration (Understand)

- [x] Approval mode for file edits and commands

- [x] /init for AGENTS.md

- [x] AGENTS.md as standing instructions

- [x] @codex review on pull requests

- [x] Codex + GitHub CLI for project tracking (issues, labels, milestones)

- [x] Test-first implementation (failing tests shown before code)

- [ ] Skills (.agents/skills/*/SKILL.md)

- [ ] Scheduled tasks / GitHub Actions automation
### 2027-01-01 · #3 evidence reconciliation

[Problem research and comparison](docs/PLAN.md#1-problem-and-evidence) ·
[Decisions](docs/decisions.md) · [Issue criteria](docs/issues.md) ·
[Day-one environment record](screenshots/07-docker-wsl-check.png) ·
[History PR](https://github.com/gupta-ritik/FlaskHunter/pull/18) ·
[Replay PR](https://github.com/gupta-ritik/FlaskHunter/pull/19).

Maintainer adoption is an assumption. Two interviews and an anonymized
production incident are missing. Captured demo XML is synthetic.
On January 1, Docker reported Linux and
`docker run --rm --network=none alpine:3.22 ip route` exited 0 with empty
stdout. This checks the route table only. The earlier WSL record uses Alpine
and lists no WSL distribution inventory here. See the screenshot above.


2027-01-01 - #9 - add offline paired benchmark and independent scoring. Run flakehunter benchmark then flakehunter score FILE from the checkout. Controlled synthetic cases only. Timing is simulated and network uses mocks. Checks: Ruff clean, mypy 13 files clean, 19 tests passed. See branch feat/corpus.

2027-01-01 - #6 - isolate bundled order probes in Docker. docker build -t flakehunter-replay:local sandbox then flakehunter probe isolation or control or trigger. Isolation and control passed, trigger failed with shared state was changed as expected. Only the bundled order case uses sandboxed pytest. Other families use synthetic probes. Checks: Ruff clean after SIM117 fix, mypy clean 15 files, 20 passed. See branch feat/docker-probes.

2027-01-01 - #7 - bound the paired Docker investigation with LangGraph. Run flakehunter diagnose after building the sandbox. Two trigger failures and two passing controls in 5 seconds. LangGraph provides explicit bounded routing. Fixed README encoding after an install failure. Skill instructions replayed manually. Only the bundled case is supported. Checks: Ruff clean, mypy 17 clean, pytest 22 passed. See branch feat/diagnosis.
2027-01-01 - #8 - compare two local Ollama rankings on frozen evidence. Run flakehunter compare FILE MODEL_A MODEL_B with Ollama on loopback. Offline ranking tests include timeout and invalid responses. Template selection is advisory. Only Intel graphics detected, no RTX measurements or live model comparison. Checks: Ruff clean, mypy 19 clean, 28 tests passed. See branch feat/local-model.

2027-01-01 - #10 - verify cleanup with real isolated pytest trials. Build the replay image then run flakehunter verify. The demo recorded two matched failures and two controls then 35 plus 15 passes and the suite in 68.391 seconds. The unchanged candidate failed its first trigger. Initial whitespace parsing and temporary pytest discovery failures were fixed. Checks: Ruff passed, mypy 21 clean, pytest 31 passed.

2027-01-01 - #11 - prepare opt-in verified demo draft delivery. Run flakehunter propose REPORT locally immediately after verification on the same commit. Both dry runs succeeded. Configure FLAKEHUNTER_DRAFT_TOKEN for the main-only dispatch step. Live write and deduplication on GitHub remain unverified. Checks: Ruff clean, mypy 23 clean, pytest 38 passed.

2027-01-01 - #13 - schedule read-only benchmark with separate scoring and retained evidence. PRs and 02:15 UTC daily runs separate prediction from scoring. See Actions summary and run.json. Host predictions rescored 10 of 10 with no stable flags and 28.52 seconds maximum. Encoding corrected after a local metadata error. Scheduled comparison pending default branch installation. Checks: Ruff clean, mypy 25 clean, pytest 39 passed.

2027-01-01 - #14 - build and smoke the Python distribution and read-only Action. PyPI flakehunter was occupied. Candidate flakehunter-ci returned 404. Clean Python 3.12.14 installed the local wheel and reported version 0.1.0 with five matching failures and five passing controls. Publication and published smoke pending explicit approval. Checks: Ruff clean, mypy 26 clean, pytest 40 passed.

2027-01-01 - #12 - rehearse fix and quarantine drafts offline and recover missed review requests. Run python -m flakehunter.demo from the checkout with Docker. Captured both controls in docs/proof. Candidate passed all 50 plus suite. Unchanged control rejected on first trial. No live PR pair or hardware comparison yet. Checks: Ruff clean, mypy 28 clean, pytest 42 passed.

2027-01-01 - #15 - audit lifecycle evidence and replay two pinned upstream failures. Run python docs/upstream/run.py after building the sandbox. Both upstream controls passed twice and each ordered failure matched twice. See the evidence index for raw logs, benchmark, two manual skill replays, review fixes and gaps. Public release and live draft URLs pending. Checks: Ruff passed, mypy 29 clean, pytest 43 passed.
