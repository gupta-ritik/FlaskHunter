"""Optional local hypothesis ranking on frozen synthetic evidence."""

import json
from http.client import HTTPConnection, HTTPException
from pathlib import Path
from time import monotonic
from uuid import uuid4

from flakehunter.benchmark import PROBES


def rank(model: str, evidence: dict[str, list[str]]) -> str:
    return request_model(model, evidence, "cause", PROBES)


def draft(model: str, evidence: dict[str, list[str]]) -> str:
    """Request a bounded template selection. Never execute generated text."""
    return request_model(model, evidence, "template", ("restore_options",))


def request_model(
    model: str, evidence: dict[str, list[str]], field: str, choices: tuple[str, ...]
) -> str:
    prompt = (
        "Return JSON with key cause. Select the single arm with repeated "
        "failure and passing controls, or unknown. " + json.dumps(evidence)
    )
    if field == "template":
        prompt = (
            "Choose restore_options for order dependence in the bundled options test or unknown. Return JSON key template. "
            + json.dumps(evidence)
        )
    connection = HTTPConnection("127.0.0.1", 11434, timeout=60)
    try:
        connection.request(
            "POST",
            "/api/generate",
            json.dumps(
                {
                    "model": model,
                    "prompt": prompt,
                    "stream": False,
                    "format": "json",
                    "options": {"num_ctx": 4096, "temperature": 0, "num_predict": 100},
                }
            ),
            {"Content-Type": "application/json"},
        )
        response = connection.getresponse()
        if response.status != 200:
            raise RuntimeError(f"Ollama returned HTTP {response.status}")
        answer = json.loads(json.loads(response.read(65536))["response"])[field]
        return answer if answer in choices else "unknown"
    finally:
        connection.close()


def compare(path: Path, models: list[str]) -> list[Path]:
    if len(models) != 2 or len(set(models)) != 2:
        raise ValueError("Provide two distinct local model names")
    cases = json.loads(path.read_text(encoding="utf-8"))["cases"]
    outputs = []
    for model in models:
        rows = []
        for case in cases:
            started = monotonic()
            try:
                cause = rank(model, case["evidence"])
            except (ValueError, KeyError, TypeError):
                cause = "unknown"
            except TimeoutError:
                cause = "timeout"
            except (OSError, RuntimeError, HTTPException):
                cause = "unavailable"
            rows.append(
                {
                    "case": case["case"],
                    "cause": cause,
                    "elapsed_s": monotonic() - started,
                }
            )
        output = path.with_name(f"ranking-{uuid4().hex}.json")
        output.write_text(
            json.dumps({"model": model, "source": path.name, "cases": rows}, indent=2),
            encoding="utf-8",
        )
        outputs.append(output)
    return outputs
