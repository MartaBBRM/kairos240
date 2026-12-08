"""Exact positions and durations as whole ticks of 1/240 of a unit."""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction  # noqa: TC003 (used at runtime once implemented)
from typing import Final, overload

TICKS_PER_UNIT: Final = 240
"""Ticks in one unit. The unit (a beat, a second, a bar) is the caller's choice."""


@dataclass(frozen=True, slots=True, order=True)
class Ticks:
    """A whole number of ticks, each 1/240 of a unit."""

    count: int

    def __post_init__(self) -> None:
        """Refuse anything that is not an int."""
        raise NotImplementedError

    @classmethod
    def of(cls, numerator: int, denominator: int = 1) -> Ticks:
        """Build the value numerator/denominator of a unit."""
        raise NotImplementedError

    @classmethod
    def from_fraction(cls, units: int | Fraction) -> Ticks:
        """Build a value from an exact number of units."""
        raise NotImplementedError

    def to_fraction(self) -> Fraction:
        """Return the value in units, as a reduced fraction."""
        raise NotImplementedError

    def __add__(self, other: Ticks) -> Ticks:
        """Add two values."""
        raise NotImplementedError

    def __sub__(self, other: Ticks) -> Ticks:
        """Subtract two values."""
        raise NotImplementedError

    def __neg__(self) -> Ticks:
        """Negate."""
        raise NotImplementedError

    def __abs__(self) -> Ticks:
        """Absolute value."""
        raise NotImplementedError

    def __mul__(self, factor: int | Fraction) -> Ticks:
        """Scale by an exact factor."""
        raise NotImplementedError

    def __rmul__(self, factor: int | Fraction) -> Ticks:
        """Scale by an exact factor written on the left."""
        raise NotImplementedError

    @overload
    def __truediv__(self, other: Ticks) -> Fraction: ...
    @overload
    def __truediv__(self, other: int | Fraction) -> Ticks: ...
    def __truediv__(self, other: Ticks | int | Fraction) -> Fraction | Ticks:
        """Divide by a number (giving ticks) or by ticks (giving their ratio)."""
        raise NotImplementedError

    def __floordiv__(self, other: Ticks) -> int:
        """Count the whole steps of *other* that fit."""
        raise NotImplementedError

    def __mod__(self, other: Ticks) -> Ticks:
        """Return what is left after the whole steps of *other*."""
        raise NotImplementedError

    def __divmod__(self, other: Ticks) -> tuple[int, Ticks]:
        """Return whole steps of *other* and the remainder."""
        raise NotImplementedError

    def __bool__(self) -> bool:
        """Only zero is false."""
        raise NotImplementedError

    def __repr__(self) -> str:
        """Return code that rebuilds this value."""
        raise NotImplementedError

    def __str__(self) -> str:
        """Return the value in units, as a fraction."""
        raise NotImplementedError
