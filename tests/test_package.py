from importlib.metadata import version

import pytest

import kairos240
from kairos240 import KairosError, NotRepresentableError


def test_installed_version_matches_source() -> None:
    assert version("kairos240") == kairos240.__version__


def test_errors_can_be_caught_as_kairos_errors_or_as_value_errors() -> None:
    assert issubclass(NotRepresentableError, KairosError)
    assert issubclass(NotRepresentableError, ValueError)


@pytest.mark.xfail(strict=True, raises=AssertionError)
def test_errors_are_reported_under_the_package_name() -> None:
    assert KairosError.__module__ == "kairos240"
    assert NotRepresentableError.__module__ == "kairos240"
