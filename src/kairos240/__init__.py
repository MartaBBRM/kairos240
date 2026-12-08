"""Kairos: exact time in whole ticks.

Binary floating point cannot store a third, a fifth or a tenth exactly, so timelines
built on floats drift. Kairos counts time in whole ticks on a timebase, 240 ticks per unit
by default or any multiple of 240, which makes every fraction whose denominator divides
the ticks per unit exact, and refuses everything else instead of rounding it.
"""

from kairos240._errors import (
    InvalidTimebaseError,
    KairosError,
    NotRepresentableError,
    TimebaseMismatchError,
)
from kairos240._ticks import Ticks
from kairos240._timebase import TICKS_PER_UNIT, Timebase

__version__ = "0.2.0.dev0"

__all__ = [
    "TICKS_PER_UNIT",
    "InvalidTimebaseError",
    "KairosError",
    "NotRepresentableError",
    "Ticks",
    "Timebase",
    "TimebaseMismatchError",
    "__version__",
]

# Report errors as `kairos240.X` in tracebacks rather than `kairos240._errors.X`.
# (Only the exceptions: renaming Ticks would hide its methods' doctests from pytest.)
for _error in (KairosError, InvalidTimebaseError, NotRepresentableError, TimebaseMismatchError):
    _error.__module__ = __name__
del _error
