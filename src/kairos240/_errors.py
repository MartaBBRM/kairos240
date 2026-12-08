"""Exceptions raised by Kairos."""

from fractions import Fraction

from kairos240._timebase import EXACT_DENOMINATORS, TICKS_PER_UNIT


class KairosError(Exception):
    """Base class for every error Kairos raises on purpose."""


class NotRepresentableError(KairosError, ValueError):
    """A value is not a whole number of ticks, so it cannot be stored exactly."""

    units: Fraction
    """The value, in units, that could not be stored."""

    def __init__(self, units: Fraction) -> None:
        """Describe *units* and the denominators that would have been exact."""
        denominators = ", ".join(map(str, EXACT_DENOMINATORS))
        super().__init__(
            f"{units} of a unit is not a whole number of ticks; exact denominators are "
            f"the divisors of {TICKS_PER_UNIT}: {denominators}"
        )
