# FlakeHunter

## Install from this checkout (Python 3.12)

Use a fresh virtual environment. The distribution is **flakehunter-ci**.
The PyPI project named flakehunter is an unrelated tool for Allure reports.

```sh
python -m pip install . pytest
flakehunter --version
flakehunter investigate --history tests/fixtures/slice/history --repo demo_repo
```

## Judge walkthrough (no GitHub login)

Run `python -m flakehunter.demo` from a trusted checkout after the install
above. Start Docker Desktop in Linux mode first. The build downloads the
pytest image dependencies. The paired trials run offline. This command runs
only the bundled fixture and never posts a comment or opens a PR.

1. Inspect the history diagnosis. The predecessor mutates shared options.
   The target failed five times after it and passed five times alone.
2. Inspect the unchanged edit. Its first trigger failed after two matching
   base failures and two passing controls. The runner stopped in 7.02 seconds
   and proposed metadata only. Required tests remain enabled.
3. Inspect the cleanup edit. It restores the original mapping in a finally
   block. After the same base checks, 35 ordered trials, 15 standalone
   controls and the three-test suite passed in 78.52 seconds.
4. Open the [captured reports and draft previews](docs/proof). Each trial
   includes the node list, arm, elapsed seconds and outcome. Fresh runs write
   to reports/. Keep both files from each run together. To regenerate a
   preview use `flakehunter propose REPORT` on its original checkout.

Individual Docker paths are `flakehunter verify --reject` (expected exit 1)
and `flakehunter verify` (expected exit 0). For a direct replay run the
two pytest commands emitted by investigate from demo_repo. The synthetic
fixture and template do not evaluate model-written patches. No live PRs or
two-model pass rates are claimed. The same base and node share one delivery
branch, so rehearse live paths on distinct reviewed bases.

## Read-only GitHub Action

On Ubuntu use checkout with persist-credentials disabled and contents: read.
After release use the approved tag in place of the SHA below. The input is
a directory of trusted, downloaded reports in the [history format](docs/history-format.md).

```yaml
- uses: gupta-ritik/FlaskHunter@FULL_REVIEWED_COMMIT_SHA
  with:
    history: tests/fixtures/slice/history
```

## Release procedure for maintainers

Check the candidate name again on PyPI. Configure trusted publishing for
flakehunter-ci, release.yml and the protected release environment with a
required reviewer and version-tag restrictions. Get explicit approval before
tagging a reviewed commit. Dispatch Build and smoke release on the matching
version tag with publish disabled first. Review the wheel, source archive and
smoke log. Only after publication approval enable publish and approve the
environment. After publishing, repeat the install smoke in a clean environment
with the exact PyPI version. Never install both similarly named distributions
in the same environment.

FlakeHunter is a Python 3.12 project for investigating flaky pytest tests from

GitHub Actions history.

In a Python 3.12 virtual environment with pip 25.1 or newer, run:

```sh

python -m pip install -e . --group dev

flakehunter --version

ruff check .

mypy src tests

pytest

```

## Run the local demo

```sh

flakehunter investigate --history tests/fixtures/slice/history --repo demo_repo

```

The demo test passes alone. Its predecessor mutates module-level options, so

running the predecessor first reproduces the captured `AssertionError`. The CLI

runs each condition in five fresh pytest processes and saves its report under

`reports/` in the current directory. The report includes the working directory,

exact replay arguments, and exit code, outcome, signature, and time for each

trial.

Two matching trigger failures paired with clean controls confirm order

dependence at 0.80 confidence. A single matched pair scores 0.50 and leaves

the cause unknown.

2027-01-01 - #9 - add offline paired benchmark and independent scoring. Run flakehunter benchmark then flakehunter score FILE from the checkout. Controlled synthetic cases only. Timing is simulated and network uses mocks. Checks: Ruff clean, mypy 13 files clean, 19 tests passed. See branch feat/corpus.

2027-01-01 - #6 - isolate bundled order probes in Docker. docker build -t flakehunter-replay:local sandbox then flakehunter probe isolation or control or trigger. Isolation and control passed, trigger failed with shared state was changed as expected. Only the bundled order case uses sandboxed pytest. Other families use synthetic probes. Checks: Ruff clean after SIM117 fix, mypy clean 15 files, 20 passed. See branch feat/docker-probes.

2027-01-01 - #7 - bound the paired Docker investigation with LangGraph. Run flakehunter diagnose after building the sandbox. Two trigger failures and two passing controls in 5 seconds. LangGraph provides explicit bounded routing. Fixed README encoding after an install failure. Skill instructions replayed manually. Only the bundled case is supported. Checks: Ruff clean, mypy 17 clean, pytest 22 passed. See branch feat/diagnosis.
2027-01-01 - #8 - compare two local Ollama rankings on frozen evidence. Run flakehunter compare FILE MODEL_A MODEL_B with Ollama on loopback. Offline ranking tests include timeout and invalid responses. Template selection is advisory. Only Intel graphics detected, no RTX measurements or live model comparison. Checks: Ruff clean, mypy 19 clean, 28 tests passed. See branch feat/local-model.

## Linux smoke test

Build from this checkout with `docker build -t flakehunter-phase1:local .`.
Run `docker run --rm --network none --cap-drop ALL flakehunter-phase1:local`.
Expect five trigger failures and five passing controls. The image contains
only the captured replay fixture and CLI. The default container disappears
after exit. Mount a writable volume at /app/reports to retain the JSON.

2027-01-01 - #10 - verify cleanup with real isolated pytest trials. Build the replay image then run flakehunter verify. The demo recorded two matched failures and two controls then 35 plus 15 passes and the suite in 68.391 seconds. The unchanged candidate failed its first trigger. Initial whitespace parsing and temporary pytest discovery failures were fixed. Checks: Ruff passed, mypy 21 clean, pytest 31 passed.

2027-01-01 - #11 - prepare opt-in verified demo draft delivery. Run flakehunter propose REPORT locally immediately after verification on the same commit. Both dry runs succeeded. Configure FLAKEHUNTER_DRAFT_TOKEN for the main-only dispatch step. Live write and deduplication on GitHub remain unverified. Checks: Ruff clean, mypy 23 clean, pytest 38 passed.

2027-01-01 - #13 - schedule read-only benchmark with separate scoring and retained evidence. PRs and 02:15 UTC daily runs separate prediction from scoring. See Actions summary and run.json. Host predictions rescored 10 of 10 with no stable flags and 28.52 seconds maximum. Encoding corrected after a local metadata error. Scheduled comparison pending default branch installation. Checks: Ruff clean, mypy 25 clean, pytest 39 passed.

2027-01-01 - #14 - build and smoke the Python distribution and read-only Action. PyPI flakehunter was occupied. Candidate flakehunter-ci returned 404. Clean Python 3.12.14 installed the local wheel and reported version 0.1.0 with five matching failures and five passing controls. Publication and published smoke pending explicit approval. Checks: Ruff clean, mypy 26 clean, pytest 40 passed.

2027-01-01 - #12 - rehearse fix and quarantine drafts offline and recover missed review requests. Run python -m flakehunter.demo from the checkout with Docker. Captured both controls in docs/proof. Candidate passed all 50 plus suite. Unchanged control rejected on first trial. No live PR pair or hardware comparison yet. Checks: Ruff clean, mypy 28 clean, pytest 42 passed.

2027-01-01 - #15 - audit lifecycle evidence and replay two pinned upstream failures. Run python docs/upstream/run.py after building the sandbox. Both upstream controls passed twice and each ordered failure matched twice. See the evidence index for raw logs, benchmark, two manual skill replays, review fixes and gaps. Public release and live draft URLs pending. Checks: Ruff passed, mypy 29 clean, pytest 43 passed.
