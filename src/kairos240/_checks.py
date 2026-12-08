"""Type checks shared by every Kairos value."""

from __future__ import annotations

from fractions import Fraction
from typing import TypeGuard


def is_int(value: object) -> TypeGuard[int]:
    """Ints, but not bools: a flag is not a count."""
    return isinstance(value, int) and not isinstance(value, bool)


def is_exact(value: object) -> TypeGuard[int | Fraction]:
    """Ints and Fractions are exact; floats only approximate most fractions."""
    return is_int(value) or isinstance(value, Fraction)
