"""Exceptions raised by Kairos."""

from fractions import Fraction


class KairosError(Exception):
    """Base class for every error Kairos raises on purpose."""


class NotRepresentableError(KairosError, ValueError):
    """A value is not a whole number of ticks, so it cannot be stored exactly."""

    def __init__(self, units: Fraction) -> None:
        """Describe *units* and the denominators that would have been exact."""
        raise NotImplementedError
