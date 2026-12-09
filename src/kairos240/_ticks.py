"""Exact positions and durations as whole ticks on a timebase."""

from __future__ import annotations

from dataclasses import dataclass, field
from fractions import Fraction
from functools import total_ordering
from math import gcd
from typing import final, overload

from kairos240._checks import is_exact, is_int
from kairos240._errors import NotRepresentableError, TimebaseMismatchError
from kairos240._timebase import TICKS_PER_UNIT, Timebase


def _require_timebase(timebase: object) -> None:
    """Refuse anything that is not a Timebase, with a message that says so."""
    if not isinstance(timebase, Timebase):
        msg = f"timebase must be a Timebase, got {type(timebase).__name__}"
        raise TypeError(msg)


def _whole_ticks(units: Fraction, timebase: Timebase) -> int:
    """Convert units to ticks, refusing anything that falls between two ticks."""
    ticks = units * timebase.ticks_per_unit
    if ticks.denominator != 1:
        raise NotRepresentableError(units, timebase)
    return ticks.numerator


@final
@total_ordering
@dataclass(frozen=True, slots=True, eq=False)
class Ticks:
    """A whole number of ticks on a timebase: 240 ticks per unit unless told otherwise.

    The unit is yours to choose: a quarter note, a second, a bar. Every fraction of it
    whose denominator divides the timebase's ticks per unit is exact; anything else raises
    :class:`~kairos240.NotRepresentableError` instead of being rounded.

    Values compare by the moment they stand for, on any timebase. Arithmetic that
    produces ticks needs both values on the same timebase: convert one with
    :meth:`to_timebase` first.

    To store a value, keep :attr:`count` and the timebase's ``ticks_per_unit``: both are
    plain ``int`` values. Pickles name the private module ``kairos240._ticks`` and are
    not guaranteed to load across versions before 1.0.

    The class is final: arithmetic returns plain ``Ticks``, so a subclass would not
    survive it.

    Example:
        >>> third = Ticks.of(1, 3)
        >>> third
        Ticks(80)
        >>> third + Ticks.of(1, 6) == Ticks.of(1, 2)
        True
        >>> third.to_timebase(Timebase.PPQN_960)
        Ticks(320, timebase=Timebase(960))
    """

    count: int
    """The number of ticks."""

    timebase: Timebase = field(default=Timebase.DEFAULT, kw_only=True)
    """How many ticks make one unit."""

    def __post_init__(self) -> None:
        """Refuse a count that is not an int or a timebase that is not a Timebase."""
        if not is_int(self.count):
            msg = f"tick count must be an int, got {type(self.count).__name__}"
            raise TypeError(msg)
        _require_timebase(self.timebase)
        # int.__index__ unwraps subclasses without calling methods they may override.
        object.__setattr__(self, "count", int.__index__(self.count))

    @classmethod
    def of(
        cls, numerator: int, denominator: int = 1, *, timebase: Timebase = Timebase.DEFAULT
    ) -> Ticks:
        """Build the value numerator/denominator of a unit, read like a fraction.

        A zero denominator raises ``ZeroDivisionError``, as ``Fraction`` does.

        Example:
            >>> Ticks.of(3, 16)
            Ticks(45)
            >>> Ticks.of(2)
            Ticks(480)
            >>> Ticks.of(1, 25, timebase=Timebase.FLICKS)  # a PAL frame, in flicks
            Ticks(28224000, timebase=Timebase(705600000))
        """
        if not (is_int(numerator) and is_int(denominator)):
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
        if not is_exact(units):
            msg = f"expected an int or a Fraction, got {type(units).__name__}"
            raise TypeError(msg)
        _require_timebase(timebase)
        return cls(_whole_ticks(Fraction(units), timebase), timebase=timebase)

    def to_fraction(self) -> Fraction:
        """Return the value in units, as a reduced fraction.

        Example:
            >>> Ticks(80).to_fraction()
            Fraction(1, 3)
        """
        return Fraction(self.count, self.timebase.ticks_per_unit)

    def to_timebase(self, timebase: Timebase) -> Ticks:
        """Return the same value on another timebase, exactly or not at all.

        Moving to a timebase whose ticks per unit is a multiple of this one's always
        works. Otherwise (a coarser timebase, or 720 from 480) it raises
        :class:`~kairos240.NotRepresentableError` when the value falls between its ticks.

        Example:
            >>> Ticks(320, timebase=Timebase.PPQN_960).to_timebase(Timebase.DEFAULT)
            Ticks(80)
        """
        return Ticks.from_fraction(self.to_fraction(), timebase=timebase)

    def _with_count(self, count: int) -> Ticks:
        """Return *count* ticks on this value's timebase."""
        return Ticks(count, timebase=self.timebase)

    def _require_same_timebase(self, other: Ticks) -> None:
        """Refuse to combine values on different timebases.

        There is deliberately no implicit common timebase: the result could land on a grid
        neither value was on and nobody chose (480 and 720 meet at 1440), so converting
        stays explicit, as when combining a Decimal with a Fraction.
        """
        if other.timebase != self.timebase:
            raise TimebaseMismatchError(self.timebase, other.timebase)

    # __eq__ and __lt__ cross-multiply inline: a shared helper returning a tuple cost
    # about a third of each comparison.
    def __eq__(self, other: object) -> bool:
        """Equal when both stand for the same moment, whatever their timebases."""
        if not isinstance(other, Ticks):
            return NotImplemented
        return (
            self.count * other.timebase.ticks_per_unit == other.count * self.timebase.ticks_per_unit
        )

    def __lt__(self, other: Ticks) -> bool:
        """Earlier than *other*, whatever their timebases."""
        if not isinstance(other, Ticks):
            return NotImplemented
        return (
            self.count * other.timebase.ticks_per_unit < other.count * self.timebase.ticks_per_unit
        )

    def __hash__(self) -> int:
        """Hash the moment, so equal values on different timebases hash equally.

        The reduced pair (numerator, denominator) names the moment on any timebase,
        without building a Fraction.
        """
        ticks_per_unit = self.timebase.ticks_per_unit
        common = gcd(self.count, ticks_per_unit)
        return hash((self.count // common, ticks_per_unit // common))

    def __add__(self, other: Ticks) -> Ticks:
        """Add two values on the same timebase."""
        if not isinstance(other, Ticks):
            return NotImplemented
        self._require_same_timebase(other)
        return self._with_count(self.count + other.count)

    def __sub__(self, other: Ticks) -> Ticks:
        """Subtract two values on the same timebase."""
        if not isinstance(other, Ticks):
            return NotImplemented
        self._require_same_timebase(other)
        return self._with_count(self.count - other.count)

    def __pos__(self) -> Ticks:
        """Return the value unchanged, as ``+x`` does for numbers.

        Example:
            >>> +Ticks(-5)
            Ticks(-5)
        """
        return self

    def __neg__(self) -> Ticks:
        """Negate."""
        return self._with_count(-self.count)

    def __abs__(self) -> Ticks:
        """Absolute value."""
        return self._with_count(abs(self.count))

    def __mul__(self, factor: int | Fraction) -> Ticks:
        """Scale by an exact factor; leaving the tick grid raises.

        Example:
            >>> from fractions import Fraction
            >>> beat = Ticks.of(1)
            >>> beat * Fraction(2, 3)  # a quarter-note triplet, when the unit is a beat
            Ticks(160)
        """
        if is_int(factor):
            # An int keeps the value on the grid: no Fraction needed. int.__index__ keeps a
            # subclass from taking over the multiplication.
            return self._with_count(self.count * int.__index__(factor))
        if not isinstance(factor, Fraction):
            return NotImplemented
        return self._with_count(_whole_ticks(self.to_fraction() * Fraction(factor), self.timebase))

    __rmul__ = __mul__

    @overload
    def __truediv__(self, other: Ticks) -> Fraction: ...
    @overload
    def __truediv__(self, other: int | Fraction) -> Ticks: ...
    def __truediv__(self, other: Ticks | int | Fraction) -> Fraction | Ticks:
        """Divide by a number (giving ticks) or by ticks (giving their exact ratio).

        The ratio of two values is exact even across timebases.

        Example:
            >>> Ticks.of(1) / 16
            Ticks(15)
            >>> Ticks.of(1, 3) / Ticks.of(1, 4)
            Fraction(4, 3)
        """
        if isinstance(other, Ticks):
            return self.to_fraction() / other.to_fraction()
        if is_int(other):
            divisor = int.__index__(other)
            count, remainder = divmod(self.count, divisor)
            if remainder:
                raise NotRepresentableError(
                    Fraction(self.count, self.timebase.ticks_per_unit * divisor), self.timebase
                )
            return self._with_count(count)
        if not isinstance(other, Fraction):
            return NotImplemented
        return self._with_count(_whole_ticks(self.to_fraction() / Fraction(other), self.timebase))

    def __floordiv__(self, other: Ticks) -> int:
        """Count the whole steps of *other* (on the same timebase) that fit."""
        if not isinstance(other, Ticks):
            return NotImplemented
        self._require_same_timebase(other)
        return self.count // other.count

    def __mod__(self, other: Ticks) -> Ticks:
        """Return what is left after the whole steps of *other* (on the same timebase)."""
        if not isinstance(other, Ticks):
            return NotImplemented
        self._require_same_timebase(other)
        return self._with_count(self.count % other.count)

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
        """Return code that rebuilds this value; the default timebase is left out.

        Like ``repr`` of an ``int``, this raises ``ValueError`` above Python's integer
        string conversion limit (see ``sys.set_int_max_str_digits``); arithmetic is
        unaffected.
        """
        if self.timebase.ticks_per_unit == TICKS_PER_UNIT:
            return f"Ticks({self.count})"
        return f"Ticks({self.count}, timebase={self.timebase!r})"

    def __str__(self) -> str:
        """Return the value in units, as a fraction.

        Example:
            >>> print(Ticks(80))
            1/3
        """
        return str(self.to_fraction())
