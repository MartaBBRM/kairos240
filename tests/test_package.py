from importlib.metadata import version

import kairos240


def test_installed_version_matches_source() -> None:
    assert version("kairos240") == kairos240.__version__
