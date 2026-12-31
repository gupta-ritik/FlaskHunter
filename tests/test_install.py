from importlib.metadata import version


def test_install_name() -> None:
    from flakehunter import __version__
    assert version("flakehunter-ci") == __version__
