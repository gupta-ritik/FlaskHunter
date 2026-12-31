import pytest

from flakehunter.sandbox import run_probe


def test_invalid_arm() -> None:
    with pytest.raises(ValueError):
        run_probe("--privileged")


def test_timeout_cleanup(monkeypatch: pytest.MonkeyPatch) -> None:
    import subprocess

    calls: list[list[str]] = []

    def fake(argv: list[str], **kwargs: object) -> subprocess.CompletedProcess[bytes]:
        calls.append(argv)
        if argv[1] == "run":
            raise subprocess.TimeoutExpired(argv, 30)
        return subprocess.CompletedProcess(argv, 0)

    monkeypatch.setattr(subprocess, "run", fake)
    assert run_probe("control") == 124
    assert "--network=none" in calls[0]
    assert calls[1] == ["docker", "rm", "-f", calls[0][3]]


def test_report_errors(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    import subprocess

    def fake(argv: list[str], **kwargs: object) -> subprocess.CompletedProcess[bytes]:
        return subprocess.CompletedProcess(argv, 125, b"", b"daemon unavailable")

    monkeypatch.setattr(subprocess, "run", fake)
    assert run_probe("control") == 125
    assert "daemon unavailable" in capsys.readouterr().err
