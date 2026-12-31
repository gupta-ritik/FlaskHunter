# Two upstream order failures

From the checkout with Docker in Linux mode and Python 3.12:

```sh
docker build -t flakehunter-replay:local sandbox
python docs/upstream/run.py
```

The [driver](run.py) verifies the SHA-256 of each downloaded archive before
building. It supplies only the two archives and the trusted harness to the
[build](Dockerfile). No upstream project installation or configuration runs
during that build. Upstream pytest runs as UID 65534 with no network, no host
mount or credentials and a disposable working directory. The [script](replay.sh)
uses a clean pytest configuration and records two control and trigger pairs per
project. If an archive hash changes, inspect the source before updating it.
New output goes under reports/. The archived runs used Linux Python 3.12.16
and pytest 8.4.2. A first PowerShell pipe added a carriage return after the
script and yielded a shell error. Copying LF-normalized source into the image
resolved it. Both cases exited zero in the final harness.

## mdutils: working directory

[Revision](https://github.com/didix21/mdutils/tree/2ef859ecc1e4f1a3e24f4150c96f61180bc57ceb)
- Target: `tests/test_mdutils.py::TestMdUtils::test_create_md_file`
- Predecessor: `tests/test_fileutils/test_fileutils.py::TestMarkdownFile::test_create_file`
- Alone 2/2 passed. After the predecessor 2/2 failed with FileNotFoundError
  for Test_file.md. The predecessor changes the current directory inside a
  temporary directory which disappears before the victim writes a file.
  [Raw log](../proof/md.log) and [upstream discussion](https://github.com/didix21/mdutils/pull/76).

## pyMeterBus: shared debug flag

[Revision](https://github.com/ganehag/pyMeterBus/tree/bc853aa38ac6b10301bdf97f13ac25b36985316f)
- Target: `tests/test_globals.py::TestSequenceFunctions::test_debug_default_value`
- Predecessor: `tests/test_globals.py::TestSequenceFunctions::test_debug_set_true`
- Alone 2/2 passed. After the predecessor 2/2 failed with AssertionError:
  True != False. The predecessor enables debug and leaves the flag set.
  [Raw log](../proof/meter.log) and [upstream discussion](https://github.com/ganehag/pyMeterBus/pull/25).

Both nodes were selected from the [IDoFT Python list](https://github.com/TestingResearchIllinois/idoft/blob/main/py-data.csv).
These are deliberately ordered replays of unmodified tests. They measure
reproducibility only. They contribute no points to the synthetic classifier
score. No changes were submitted upstream.
