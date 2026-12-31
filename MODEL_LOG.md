# Model & Reasoning-Effort Log

Every Codex task, the model and reasoning effort used, and why.
Policy: start at the lowest suitable effort; escalate only for design decisions,
trust boundaries, or after a failed attempt (see docs/PLAN.md §9).

| Date | Stage | Task | Model | Effort | Why this choice | Result |
|---|---|---|---|---|---|---|
| 2026-11-23 | Understand | Research pytest plugins (read-only) | GPT-6.2 Sol | Medium | Needs accurate tool knowledge, no code | Clear sure/suspect split; one-factor-per-experiment rule adopted |
| 2026-11-24 | Build | Project skeleton + CI | GPT-6.2 Sol | Light | Boilerplate, no design decisions | ruff/mypy/pytest passed; CI green on first run |
| 2026-11-24 | Document | AGENTS.md via /init | GPT-6.2 Sol | Light | Simple doc from existing files | Accurate but missing safety rules; I added them by hand |
| 2026-11-24 | Plan | PLAN/issues/ADRs draft | GPT-6.2 Sol | High | Sets architecture and scope; mistakes are costly | Rigorous but over-scoped for 4 weeks |
| 2026-11-24 | Plan | Apply my review edits | GPT-6.2 Sol | Medium | Edits to an existing plan, no new design | v1/v1.1 split, vertical slice, WSL2 risk, real-flake target, 2-model comparison, TL;DR added |
| 2026-11-24 | Plan | Create GitHub issues, labels, milestones (gh CLI) | GPT-6.2 Sol | Medium | Multi-step CLI work; must avoid duplicates and wrong labels | 13 issues created (#3–#15), no duplicates; issues.md linked |
| 2026-11-24 | Build | W1-2 history ingestion + candidate detection (#4) | GPT-6.2 Sol | Medium | Cross-file parsing + detection logic, test-first | Tests failed first (missing module), then 8 passed; ruff + mypy clean |
| 2026-11-24 | Test | Remove locked sandbox temp folders | GPT-6.2 Sol | Light | Narrow cleanup task, no design | Folders removed; prevented with `testpaths` + AGENTS.md rule |
| 2026-11-24 | Build | W1-3 rules-only replay and report (#5) | GPT-6 (Codex) | Unavailable | Match the captured signature across paired subprocess runs and preserve replay evidence | Tests failed before implementation. Ruff and mypy passed, and pytest reported 16 passes. See [W1-3 evidence](EVIDENCE.md#3-build). |

2027-01-01 | #3 evidence reconciliation | Codex, model ID and actual effort unavailable | Recommended Light for checking references. No observed setting change. Docker route check exited 0. See [audit](EVIDENCE.md#2027-01-01--3-evidence-reconciliation).

2027-01-01 - #9 - add offline paired benchmark and independent scoring. Run flakehunter benchmark then flakehunter score FILE from the checkout. Controlled synthetic cases only. Timing is simulated and network uses mocks. Checks: Ruff clean, mypy 13 files clean, 19 tests passed. See branch feat/corpus. Codex model and actual effort unavailable. No observed change. Reason: integrated verification.
2027-01-01 - #6 - isolate bundled order probes in Docker. docker build -t flakehunter-replay:local sandbox then flakehunter probe isolation or control or trigger. Isolation and control passed, trigger failed with shared state was changed as expected. Only the bundled order case uses sandboxed pytest. Other families use synthetic probes. Checks: Ruff clean after SIM117 fix, mypy clean 15 files, 20 passed. See branch feat/docker-probes. Codex model and actual effort unavailable. No observed change. Reason: integrated verification.
2027-01-01 - #7 - bound the paired Docker investigation with LangGraph. Run flakehunter diagnose after building the sandbox. Two trigger failures and two passing controls in 5 seconds. LangGraph provides explicit bounded routing. Fixed README encoding after an install failure. Skill instructions replayed manually. Only the bundled case is supported. Checks: Ruff clean, mypy 17 clean, pytest 22 passed. See branch feat/diagnosis. Codex model and actual effort unavailable. No observed change. Reason: integrated verification.

2027-01-01 | #8 Ollama | Codex model and effort hidden, no observed change | Adapter failure handling requires offline tests. See tests/test_adapter.py and PR #24. No hardware measurements.

2027-01-01 - #10 - verify cleanup with real isolated pytest trials. Build the replay image then run flakehunter verify. The demo recorded two matched failures and two controls then 35 plus 15 passes and the suite in 68.391 seconds. The unchanged candidate failed its first trigger. Initial whitespace parsing and temporary pytest discovery failures were fixed. Checks: Ruff passed, mypy 21 clean, pytest 31 passed. Codex model and effort unavailable. No observed effort change. Reason: integrated verification.

2027-01-01 - #11 - prepare opt-in verified demo draft delivery. Run flakehunter propose REPORT locally immediately after verification on the same commit. Both dry runs succeeded. Configure FLAKEHUNTER_DRAFT_TOKEN for the main-only dispatch step. Live write and deduplication on GitHub remain unverified. Checks: Ruff clean, mypy 23 clean, pytest 38 passed. Codex model and effort unavailable. No observed effort change. Reason: integrated verification.

2027-01-01 - #13 - schedule read-only benchmark with separate scoring and retained evidence. PRs and 02:15 UTC daily runs separate prediction from scoring. See Actions summary and run.json. Host predictions rescored 10 of 10 with no stable flags and 28.52 seconds maximum. Encoding corrected after a local metadata error. Scheduled comparison pending default branch installation. Checks: Ruff clean, mypy 25 clean, pytest 39 passed. Codex model and effort unavailable. No observed effort change. Reason: integrated verification.

2027-01-01 - #14 - build and smoke the Python distribution and read-only Action. PyPI flakehunter was occupied. Candidate flakehunter-ci returned 404. Clean Python 3.12.14 installed the local wheel and reported version 0.1.0 with five matching failures and five passing controls. Publication and published smoke pending explicit approval. Checks: Ruff clean, mypy 26 clean, pytest 40 passed. Codex model and effort unavailable. No observed effort change. Reason: integrated verification.

2027-01-01 - #12 - rehearse fix and quarantine drafts offline and recover missed review requests. Run python -m flakehunter.demo from the checkout with Docker. Captured both controls in docs/proof. Candidate passed all 50 plus suite. Unchanged control rejected on first trial. No live PR pair or hardware comparison yet. Checks: Ruff clean, mypy 28 clean, pytest 42 passed. Codex model and effort unavailable. No observed effort change. Reason: integrated verification.

2027-01-01 - #15 - audit lifecycle evidence and replay two pinned upstream failures. Run python docs/upstream/run.py after building the sandbox. Both upstream controls passed twice and each ordered failure matched twice. See the evidence index for raw logs, benchmark, two manual skill replays, review fixes and gaps. Public release and live draft URLs pending. Checks: Ruff passed, mypy 29 clean, pytest 43 passed. Codex model and effort unavailable. No observed effort change. Reason: integrated verification.
