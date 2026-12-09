"""Timebases: how many ticks make one unit.

Kairos stores time as one int on a fixed grid, not as arbitrary Fractions: an int stays
compact, compares and hashes fast and is closed under addition, while Fraction
denominators grow as values are combined. The default grid has 240 ticks per unit;
240 = 2**4 * 3 * 5 is the smallest number divisible by 12, 15, 16 and 60, so the common
subdivisions are exact.

Every timebase is a multiple of 240, so it keeps all of those subdivisions exact. A value
always moves without loss to a timebase whose ticks per unit is a multiple of its own.
Values the default grid cannot hold, such as one tick of a 960 PPQN MIDI file or a 25 fps
frame with seconds as units, use such a finer timebase.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar, Final, final

from kairos240._checks import is_int
from kairos240._errors import InvalidTimebaseError, printable

TICKS_PER_UNIT: Final = 240
"""Ticks per unit on the default timebase; every timebase is a multiple of it."""


@final
@dataclass(frozen=True, slots=True)
class Timebase:
    """How many ticks make one unit: always a positive multiple of 240.

    Every timebase is a multiple of the default grid of 240, so halves, thirds, quarters,
    fifths, sixths, eighths, tenths, twelfths, fifteenths and sixteenths of a unit are
    exact on all of them. Each preset's ticks per unit is a multiple of the one before
    (240, 480, 960, flicks), so values move up that chain without loss.

    The class is final: a subclass would never equal the timebase it copies, so values on
    it could not be combined with anything.

    Example:
        >>> Timebase(960)
        Timebase(960)
        >>> Timebase.PPQN_960 == Timebase(960)
        True
    """

    DEFAULT: ClassVar[Timebase]
    """240 ticks per unit: triplets and quintuplets are exact; septuplets need a timebase
    divisible by 7."""

    PPQN_480: ClassVar[Timebase]
    """480 ticks per quarter note, a common MIDI resolution."""

    PPQN_960: ClassVar[Timebase]
    """960 ticks per quarter note, a common MIDI resolution."""

    FLICKS: ClassVar[Timebase]
    """705,600,000 ticks per second: frames at 24, 25, 30, 48, 50, 60, 72, 90, 100, 120 and
    144 fps and at 23.976, 29.97 and 59.94 fps, and audio sample rates from 8 kHz to
    192 kHz, all last a whole number of ticks."""

    ticks_per_unit: int
    """The number of ticks in one unit."""

    def __post_init__(self) -> None:
        """Refuse anything that is not a positive multiple of 240."""
        value = self.ticks_per_unit
        if not is_int(value):
            msg = f"ticks per unit must be an int, got {type(value).__name__}"
            raise TypeError(msg)
        # int.__index__ unwraps subclasses without calling methods they may override, so
        # the checks below run on the real number.
        value = int.__index__(value)
        if value < TICKS_PER_UNIT or value % TICKS_PER_UNIT:
            msg = (
                f"a timebase must be a positive multiple of {TICKS_PER_UNIT} ticks per unit, "
                f"got {printable(value)}"
            )
            raise InvalidTimebaseError(msg)
        object.__setattr__(self, "ticks_per_unit", value)

    def __repr__(self) -> str:
        """Return code that rebuilds this timebase."""
        return f"Timebase({self.ticks_per_unit})"


Timebase.DEFAULT = Timebase(TICKS_PER_UNIT)
Timebase.PPQN_480 = Timebase(480)
Timebase.PPQN_960 = Timebase(960)
Timebase.FLICKS = Timebase(705_600_000)
