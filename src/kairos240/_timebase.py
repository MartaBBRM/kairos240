"""The timebase shared by every Kairos value.

Kairos stores time as one int on a fixed grid of 240 ticks per unit, not as arbitrary
Fractions: an int stays compact, compares and hashes fast and is closed under addition,
while Fraction denominators grow as values are combined. 240 = 2**4 * 3 * 5 is the
smallest number divisible by 12, 15, 16 and 60, so the common subdivisions are exact.

Known gaps, by design: sevenths, ninths and thirty-seconds of the unit, and 25 fps with a
one-second unit. A configurable timebase would be an additive extension, worth adding
only once a real use case needs it.
"""

from dataclasses import dataclass
from typing import Final

TICKS_PER_UNIT: Final = 240
"""Ticks in one unit. The unit (a beat, a second, a bar) is the caller's choice."""


@dataclass(frozen=True, slots=True)
class Timebase:
    """How many ticks make one unit: always a positive multiple of 240."""

    ticks_per_unit: int
    """The number of ticks in one unit."""

    def __post_init__(self) -> None:
        """Refuse anything that is not a positive multiple of 240."""
        raise NotImplementedError

    def __repr__(self) -> str:
        """Return code that rebuilds this timebase."""
        raise NotImplementedError
