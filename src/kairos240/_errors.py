"""Exceptions raised by Kairos."""

from __future__ import annotations

from typing import TYPE_CHECKING

from kairos240._timebase import TICKS_PER_UNIT

if TYPE_CHECKING:
    from fractions import Fraction


class KairosError(Exception):
    """Base class for every error Kairos raises on purpose."""


class InvalidTimebaseError(KairosError, ValueError):
    """A timebase must be a positive multiple of 240 ticks per unit."""


class NotRepresentableError(KairosError, ValueError):
    """A value is not a whole number of ticks, so it cannot be stored exactly."""

    units: Fraction
    """The value, in units, that could not be stored."""

    def __init__(self, units: Fraction) -> None:
        """Describe *units* and the denominators that would have been exact."""
        self.units = units
        super().__init__(
            f"{_printable(units)} of a unit is not a whole number of ticks at "
            f"{TICKS_PER_UNIT} ticks per unit; a fraction is exact only when its reduced "
            f"denominator divides {TICKS_PER_UNIT}"
        )

    def __reduce__(self) -> tuple[type[NotRepresentableError], tuple[Fraction]]:
        """Pickle by the original value, so the error survives crossing processes."""
        return type(self), (self.units,)


def _printable(units: Fraction) -> str:
    """Show *units*, or a placeholder when Python refuses to print integers that large."""
    try:
        return str(units)
    except ValueError:
        return "<fraction too large to print>"
