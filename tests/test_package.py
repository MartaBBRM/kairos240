from importlib.metadata import version

import kairos240
from kairos240 import (
    InvalidTimebaseError,
    KairosError,
    NotRepresentableError,
    Ticks,
    TimebaseMismatchError,
)


def test_installed_version_matches_source() -> None:
    assert version("kairos240") == kairos240.__version__


def test_errors_can_be_caught_as_kairos_errors_or_as_value_errors() -> None:
    assert issubclass(NotRepresentableError, KairosError)
    assert issubclass(NotRepresentableError, ValueError)
    assert issubclass(InvalidTimebaseError, KairosError)
    assert issubclass(InvalidTimebaseError, ValueError)
    assert issubclass(TimebaseMismatchError, KairosError)
    assert issubclass(TimebaseMismatchError, ValueError)


def test_errors_are_reported_under_the_package_name() -> None:
    assert KairosError.__module__ == "kairos240"
    assert InvalidTimebaseError.__module__ == "kairos240"
    assert NotRepresentableError.__module__ == "kairos240"
    assert TimebaseMismatchError.__module__ == "kairos240"


def test_pickles_name_the_module_documented_as_unstable() -> None:
    # The Ticks docstring warns that pickles name kairos240._ticks; moving the class
    # must update that warning, so this test pins the path.
    assert Ticks.__module__ == "kairos240._ticks"
