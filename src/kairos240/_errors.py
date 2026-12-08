"""Exceptions raised by Kairos."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from fractions import Fraction

    from kairos240._timebase import Timebase


class KairosError(Exception):
    """Base class for every error Kairos raises on purpose."""


class InvalidTimebaseError(KairosError, ValueError):
    """A timebase must be a positive multiple of 240 ticks per unit."""


class NotRepresentableError(KairosError, ValueError):
    """A value is not a whole number of ticks, so it cannot be stored exactly."""

    units: Fraction
    """The value, in units, that could not be stored."""

    timebase: Timebase
    """The timebase whose grid the value missed."""

    def __init__(self, units: Fraction, timebase: Timebase) -> None:
        """Describe *units* and the rule that makes a value exact on *timebase*."""
        self.units = units
        self.timebase = timebase
        ticks = printable(timebase.ticks_per_unit)
        super().__init__(
            f"{printable(units)} of a unit is not a whole number of ticks at {ticks} ticks "
            f"per unit; a fraction is exact only when its reduced denominator divides {ticks}"
        )

    def __reduce__(self) -> tuple[type[NotRepresentableError], tuple[Fraction, Timebase]]:
        """Pickle by the original values, so the error survives crossing processes."""
        return type(self), (self.units, self.timebase)


def printable(number: int | Fraction) -> str:
    """Show *number*, or a placeholder when Python refuses to print integers that large."""
    try:
        return str(number)
    except ValueError:
        return "<number too large to print>"


class TimebaseMismatchError(KairosError, ValueError):
    """Values on different timebases were combined without converting one first."""

    timebases: tuple[Timebase, Timebase]
    """The two timebases that met."""

    def __init__(self, left: Timebase, right: Timebase) -> None:
        """Name both timebases and how to reconcile them."""
        self.timebases = (left, right)
        super().__init__(
            f"cannot combine values at {printable(left.ticks_per_unit)} and "
            f"{printable(right.ticks_per_unit)} ticks per unit; "
            "convert one with .to_timebase() first"
        )

    def __reduce__(self) -> tuple[type[TimebaseMismatchError], tuple[Timebase, Timebase]]:
        """Pickle by the two timebases, so the error survives crossing processes."""
        return type(self), self.timebases
