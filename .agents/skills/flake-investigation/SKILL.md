---
name: flake-investigation
description: Replay the bundled order failure in isolated Linux containers and report paired evidence.
---

From the checkout build with `docker build -t flakehunter-replay:local sandbox`.
Run `flakehunter probe isolation` and stop on nonzero exit.
Run `flakehunter diagnose`. Quote the trigger and control outcomes and cause.
If the signature differs or evidence is incomplete, report unknown.
Keep the report local. Classification alone cannot verify an edit.
