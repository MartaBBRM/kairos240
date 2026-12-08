"""The timebase shared by every Kairos value.

Kairos stores time as one int on a fixed grid of 240 ticks per unit, not as arbitrary
Fractions: an int stays compact, compares and hashes fast and is closed under addition,
while Fraction denominators grow as values are combined. 240 = 2**4 * 3 * 5 is the
smallest number divisible by 12, 15, 16 and 60, so the common subdivisions are exact.

Known gaps, by design: sevenths, ninths and thirty-seconds of the unit, and 25 fps with a
one-second unit. A configurable timebase would be an additive extension, worth adding
only once a real use case needs it.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar, Final

from kairos240._errors import InvalidTimebaseError

TICKS_PER_UNIT: Final = 240
"""Ticks in one unit. The unit (a beat, a second, a bar) is the caller's choice."""


@dataclass(frozen=True, slots=True)
class Timebase:
    """How many ticks make one unit: always a positive multiple of 240.

    Every timebase is a multiple of the default grid of 240, so halves, thirds, quarters,
    fifths, sixths, eighths, tenths, twelfths, fifteenths and sixteenths of a unit are
    exact on all of them, and any value can move to a finer timebase without loss.

    Example:
        >>> Timebase(960)
        Timebase(960)
        >>> Timebase.PPQN_960 == Timebase(960)
        True
    """

    DEFAULT: ClassVar[Timebase]
    """240 ticks per unit: every subdivision from halves to sixteenths, tuplets included."""

    PPQN_480: ClassVar[Timebase]
    """480 ticks per quarter note, a common MIDI resolution."""

    PPQN_960: ClassVar[Timebase]
    """960 ticks per quarter note, a common MIDI resolution."""

    FLICKS: ClassVar[Timebase]
    """705,600,000 ticks per second: 24, 25, 30, 48, 50, 60, 90, 100, 120 and 144 frames per
    second and audio sample rates from 8 kHz to 192 kHz all land on whole ticks."""

    ticks_per_unit: int
    """The number of ticks in one unit."""

    def __post_init__(self) -> None:
        """Refuse anything that is not a positive multiple of 240."""
        value = self.ticks_per_unit
        if not isinstance(value, int) or isinstance(value, bool):
            msg = f"ticks per unit must be an int, got {type(value).__name__}"
            raise TypeError(msg)
        # pragma below: mutating `<= 0` to `<= 1` changes nothing, since 1 fails the modulo.
        if value <= 0 or value % TICKS_PER_UNIT:  # pragma: no mutate
            msg = (
                f"a timebase must be a positive multiple of {TICKS_PER_UNIT} ticks per unit, "
                f"got {value}"
            )
            raise InvalidTimebaseError(msg)
        # int.__index__ unwraps subclasses without calling methods they may override.
        object.__setattr__(self, "ticks_per_unit", int.__index__(value))

    def __repr__(self) -> str:
        """Return code that rebuilds this timebase."""
        return f"Timebase({self.ticks_per_unit})"


Timebase.DEFAULT = Timebase(TICKS_PER_UNIT)
Timebase.PPQN_480 = Timebase(480)
Timebase.PPQN_960 = Timebase(960)
Timebase.FLICKS = Timebase(705_600_000)
