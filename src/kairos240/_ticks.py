"""Exact positions and durations as whole ticks of 1/240 of a unit."""

from __future__ import annotations

from dataclasses import dataclass, field
from fractions import Fraction
from typing import TypeGuard, overload

from kairos240._errors import NotRepresentableError
from kairos240._timebase import TICKS_PER_UNIT, Timebase


def _is_int(value: object) -> TypeGuard[int]:
    """Ints, but not bools: a flag is not a count."""
    return isinstance(value, int) and not isinstance(value, bool)


def _is_exact(value: object) -> TypeGuard[int | Fraction]:
    """Ints and Fractions are exact; floats only approximate most fractions."""
    return _is_int(value) or isinstance(value, Fraction)


def _whole_ticks(units: Fraction) -> int:
    """Convert units to ticks, refusing anything that falls between two ticks."""
    ticks = units * TICKS_PER_UNIT
    if ticks.denominator != 1:
        raise NotRepresentableError(units, Timebase.DEFAULT)
    return ticks.numerator


@dataclass(frozen=True, slots=True, order=True)
class Ticks:
    """A whole number of ticks, each 1/240 of a unit.

    The unit is yours to choose: a quarter note, a second, a bar. Every fraction of it
    whose denominator divides 240 is exact; anything else raises
    :class:`~kairos240.NotRepresentableError` instead of being rounded.

    To store a value, keep :attr:`count`: it is a plain ``int``. Pickles name the
    private module ``kairos240._ticks`` and are not guaranteed to load across versions
    before 1.0.

    Example:
        >>> third = Ticks.of(1, 3)
        >>> third
        Ticks(80)
        >>> third + Ticks.of(1, 6) == Ticks.of(1, 2)
        True
    """

    count: int
    """The number of ticks."""

    timebase: Timebase = field(default=Timebase.DEFAULT, kw_only=True)
    """How many ticks make one unit."""

    def __post_init__(self) -> None:
        """Refuse anything that is not an int, and store subclasses as a plain int."""
        if not _is_int(self.count):
            msg = f"tick count must be an int, got {type(self.count).__name__}"
            raise TypeError(msg)
        # int.__index__ unwraps subclasses without calling methods they may override.
        object.__setattr__(self, "count", int.__index__(self.count))
        if self.timebase != Timebase.DEFAULT:
            raise NotImplementedError

    @classmethod
    def of(
        cls, numerator: int, denominator: int = 1, *, timebase: Timebase = Timebase.DEFAULT
    ) -> Ticks:
        """Build the value numerator/denominator of a unit, read like a fraction.

        Example:
            >>> Ticks.of(3, 16)
            Ticks(45)
            >>> Ticks.of(2)
            Ticks(480)
        """
        if not (_is_int(numerator) and _is_int(denominator)):
            msg = "numerator and denominator must be ints"
            raise TypeError(msg)
        return cls.from_fraction(Fraction(numerator, denominator), timebase=timebase)

    @classmethod
    def from_fraction(
        cls, units: int | Fraction, *, timebase: Timebase = Timebase.DEFAULT
    ) -> Ticks:
        """Build a value from an exact number of units.

        Example:
            >>> from fractions import Fraction
            >>> Ticks.from_fraction(Fraction(5, 6))
            Ticks(200)
        """
        if not _is_exact(units):
            msg = f"expected an int or a Fraction, got {type(units).__name__}"
            raise TypeError(msg)
        if timebase != Timebase.DEFAULT:
            raise NotImplementedError
        return cls(_whole_ticks(Fraction(units)))

    def to_fraction(self) -> Fraction:
        """Return the value in units, as a reduced fraction.

        Example:
            >>> Ticks(80).to_fraction()
            Fraction(1, 3)
        """
        return Fraction(self.count, TICKS_PER_UNIT)

    def to_timebase(self, timebase: Timebase) -> Ticks:
        """Return the same value on another timebase, exactly or not at all."""
        raise NotImplementedError

    def __add__(self, other: Ticks) -> Ticks:
        """Add two values."""
        if not isinstance(other, Ticks):
            return NotImplemented
        return Ticks(self.count + other.count)

    def __sub__(self, other: Ticks) -> Ticks:
        """Subtract two values."""
        if not isinstance(other, Ticks):
            return NotImplemented
        return Ticks(self.count - other.count)

    def __pos__(self) -> Ticks:
        """Return the value unchanged, as ``+x`` does for numbers.

        Example:
            >>> +Ticks(-5)
            Ticks(-5)
        """
        return self

    def __neg__(self) -> Ticks:
        """Negate."""
        return Ticks(-self.count)

    def __abs__(self) -> Ticks:
        """Absolute value."""
        return Ticks(abs(self.count))

    def __mul__(self, factor: int | Fraction) -> Ticks:
        """Scale by an exact factor; leaving the tick grid raises.

        Example:
            >>> from fractions import Fraction
            >>> beat = Ticks.of(1)
            >>> beat * Fraction(2, 3)  # a quarter-note triplet, when the unit is a beat
            Ticks(160)
        """
        if not _is_exact(factor):
            return NotImplemented
        return Ticks(_whole_ticks(self.to_fraction() * Fraction(factor)))

    __rmul__ = __mul__

    @overload
    def __truediv__(self, other: Ticks) -> Fraction: ...
    @overload
    def __truediv__(self, other: int | Fraction) -> Ticks: ...
    def __truediv__(self, other: Ticks | int | Fraction) -> Fraction | Ticks:
        """Divide by a number (giving ticks) or by ticks (giving their exact ratio).

        Example:
            >>> Ticks.of(1) / 16
            Ticks(15)
            >>> Ticks.of(1, 3) / Ticks.of(1, 4)
            Fraction(4, 3)
        """
        if isinstance(other, Ticks):
            return Fraction(self.count, other.count)
        if not _is_exact(other):
            return NotImplemented
        return Ticks(_whole_ticks(self.to_fraction() / Fraction(other)))

    def __floordiv__(self, other: Ticks) -> int:
        """Count the whole steps of *other* that fit."""
        if not isinstance(other, Ticks):
            return NotImplemented
        return self.count // other.count

    def __mod__(self, other: Ticks) -> Ticks:
        """Return what is left after the whole steps of *other*."""
        if not isinstance(other, Ticks):
            return NotImplemented
        return Ticks(self.count % other.count)

    def __divmod__(self, other: Ticks) -> tuple[int, Ticks]:
        """Return the whole steps of *other* and the remainder.

        Example:
            >>> bar = Ticks.of(4)
            >>> divmod(Ticks.of(9, 2), bar)  # one whole bar, then half a beat
            (1, Ticks(120))
        """
        if not isinstance(other, Ticks):
            return NotImplemented
        return self // other, self % other

    def __bool__(self) -> bool:
        """Only zero is false."""
        return bool(self.count)

    def __repr__(self) -> str:
        """Return code that rebuilds this value.

        Like ``repr`` of an ``int``, this raises ``ValueError`` above Python's integer
        string conversion limit (see ``sys.set_int_max_str_digits``); arithmetic is
        unaffected.
        """
        return f"Ticks({self.count})"

    def __str__(self) -> str:
        """Return the value in units, as a fraction.

        Example:
            >>> print(Ticks(80))
            1/3
        """
        return str(self.to_fraction())
