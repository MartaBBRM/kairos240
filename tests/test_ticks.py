import pickle
import sys
from collections.abc import Iterator
from enum import IntEnum
from fractions import Fraction

import pytest

from kairos240 import (
    InvalidTimebaseError,
    NotRepresentableError,
    Ticks,
    Timebase,
    TimebaseMismatchError,
)

NOT_REPRESENTABLE = (
    "of a unit is not a whole number of ticks at 240 ticks per unit; a fraction is exact "
    "only when its reduced denominator divides 240"
)


class TestConstruction:
    def test_a_unit_is_240_ticks(self) -> None:
        assert Ticks.of(1) == Ticks(240)

    def test_of_reads_like_a_fraction(self) -> None:
        assert Ticks.of(1, 3) == Ticks(80)
        assert Ticks.of(-3, 16) == Ticks(-45)
        assert Ticks.of(2, 4) == Ticks.of(1, 2)

    def test_from_fraction_accepts_ints_and_fractions(self) -> None:
        assert Ticks.from_fraction(2) == Ticks(480)
        assert Ticks.from_fraction(Fraction(5, 6)) == Ticks(200)

    def test_to_fraction_is_reduced(self) -> None:
        assert Ticks(80).to_fraction() == Fraction(1, 3)
        assert Ticks(0).to_fraction() == Fraction(0)

    @pytest.mark.parametrize(
        ("numerator", "denominator", "shown"),
        [(1, 7, "1/7"), (1, 9, "1/9"), (1, 32, "1/32"), (5, 480, "1/96")],
    )
    def test_unrepresentable_values_are_rejected_with_the_reduced_fraction(
        self, numerator: int, denominator: int, shown: str
    ) -> None:
        with pytest.raises(NotRepresentableError) as error:
            Ticks.of(numerator, denominator)

        assert str(error.value) == f"{shown} {NOT_REPRESENTABLE}"

    def test_the_error_keeps_the_value_and_survives_pickling(self) -> None:
        with pytest.raises(NotRepresentableError) as error:
            Ticks.of(2, 14)

        restored = pickle.loads(pickle.dumps(error.value))  # noqa: S301 (our own data)

        assert error.value.units == Fraction(1, 7)
        assert restored.units == Fraction(1, 7)
        assert restored.timebase == Timebase.DEFAULT
        assert str(restored) == str(error.value)

    def test_a_zero_denominator_is_a_zero_division(self) -> None:
        with pytest.raises(ZeroDivisionError):
            Ticks.of(1, 0)

    @pytest.mark.parametrize(
        ("count", "message"),
        [
            (1.5, "tick count must be an int, got float"),
            (True, "tick count must be an int, got bool"),
            ("80", "tick count must be an int, got str"),
        ],
    )
    def test_count_must_be_an_int(self, count: object, message: str) -> None:
        with pytest.raises(TypeError) as error:
            Ticks(count)  # type: ignore[arg-type]

        assert str(error.value) == message

    @pytest.mark.parametrize(
        ("value", "message"),
        [
            (0.5, "expected an int or a Fraction, got float"),
            (True, "expected an int or a Fraction, got bool"),
            ("1/3", "expected an int or a Fraction, got str"),
        ],
    )
    def test_floats_and_strings_are_refused_not_guessed(self, value: object, message: str) -> None:
        with pytest.raises(TypeError) as error:
            Ticks.from_fraction(value)  # type: ignore[arg-type]

        assert str(error.value) == message

    @pytest.mark.parametrize(("numerator", "denominator"), [(0.5, 1), (1, 2.0), ("1", 3)])
    def test_of_takes_integers_only(self, numerator: object, denominator: object) -> None:
        with pytest.raises(TypeError) as error:
            Ticks.of(numerator, denominator)  # type: ignore[arg-type]

        assert str(error.value) == "numerator and denominator must be ints"


class TestArithmetic:
    def test_addition_and_subtraction(self) -> None:
        assert Ticks.of(1, 3) + Ticks.of(1, 6) == Ticks.of(1, 2)
        assert Ticks.of(1, 2) - Ticks.of(2, 3) == Ticks.of(-1, 6)

    def test_negation_and_absolute_value(self) -> None:
        assert -Ticks(5) == Ticks(-5)
        assert abs(Ticks(-5)) == Ticks(5)

    def test_unary_plus_returns_the_same_value(self) -> None:
        assert +Ticks(-5) == Ticks(-5)

    def test_multiplication_by_ints_and_fractions(self) -> None:
        assert Ticks.of(1, 8) * 3 == Ticks.of(3, 8)
        assert 3 * Ticks.of(1, 8) == Ticks.of(3, 8)
        assert Ticks.of(1, 4) * Fraction(2, 3) == Ticks.of(1, 6)

    def test_division_by_a_number_gives_ticks(self) -> None:
        assert Ticks.of(1) / 16 == Ticks(15)
        assert Ticks.of(1, 2) / Fraction(3, 2) == Ticks.of(1, 3)

    def test_division_by_ticks_gives_their_exact_ratio(self) -> None:
        assert Ticks.of(1, 3) / Ticks.of(1, 4) == Fraction(4, 3)

    def test_division_with_remainder_counts_whole_steps(self) -> None:
        bar = Ticks.of(4)
        position = Ticks.of(9, 2)

        assert divmod(position, bar) == (1, Ticks.of(1, 2))
        assert position // bar == 1
        assert position % bar == Ticks.of(1, 2)

    def test_leaving_the_grid_raises(self) -> None:
        with pytest.raises(NotRepresentableError) as error:
            Ticks(1) / 2

        assert str(error.value) == f"1/480 {NOT_REPRESENTABLE}"

    def test_dividing_by_an_int_follows_the_sign_and_keeps_the_timebase(self) -> None:
        assert Ticks(-6) / 2 == Ticks(-3)
        assert Ticks(6) / -2 == Ticks(-3)
        with pytest.raises(NotRepresentableError):
            Ticks(6) / -4
        with pytest.raises(NotRepresentableError) as error:
            Ticks(-1, timebase=Timebase.PPQN_960) / 2

        assert error.value.units == Fraction(-1, 1920)
        assert error.value.timebase == Timebase.PPQN_960

    def test_dividing_by_zero_raises_zero_division(self) -> None:
        with pytest.raises(ZeroDivisionError):
            Ticks(1) / 0
        with pytest.raises(ZeroDivisionError):
            Ticks(1) / Ticks(0)
        with pytest.raises(ZeroDivisionError):
            divmod(Ticks(1), Ticks(0))

    @pytest.mark.parametrize("other", [0.5, True, "2"])
    def test_floats_bools_and_strings_are_not_numbers_here(self, other: object) -> None:
        with pytest.raises(TypeError):
            Ticks(1) * other  # type: ignore[operator]
        with pytest.raises(TypeError):
            other * Ticks(1)  # type: ignore[arg-type]
        with pytest.raises(TypeError):
            Ticks(1) / other  # type: ignore[operator]

    def test_ticks_only_add_up_and_divide_into_steps_with_ticks(self) -> None:
        with pytest.raises(TypeError):
            Ticks(1) + 1  # type: ignore[operator]
        with pytest.raises(TypeError):
            Ticks(1) - 1  # type: ignore[operator]
        with pytest.raises(TypeError):
            Ticks(1) // 1  # type: ignore[operator]
        with pytest.raises(TypeError):
            Ticks(1) % 1  # type: ignore[operator]
        with pytest.raises(TypeError):
            divmod(Ticks(1), 1)  # type: ignore[operator]

    def test_ticks_times_ticks_has_no_meaning(self) -> None:
        with pytest.raises(TypeError):
            Ticks(1) * Ticks(1)  # type: ignore[operator]


class TestValueBehaviour:
    def test_ordering(self) -> None:
        assert Ticks.of(1, 4) < Ticks.of(1, 3) <= Ticks.of(1, 3)
        assert max(Ticks(3), Ticks(-7), Ticks(12)) == Ticks(12)

    def test_equal_values_hash_equally(self) -> None:
        assert {Ticks.of(1, 2), Ticks(120)} == {Ticks(120)}

    def test_ticks_do_not_order_against_plain_numbers(self) -> None:
        with pytest.raises(TypeError):
            Ticks(1) < 1  # type: ignore[operator]  # noqa: B015

    def test_ticks_never_equal_plain_numbers(self) -> None:
        assert Ticks(0) != 0
        assert Ticks(240) != Fraction(1)

    def test_only_zero_is_falsy(self) -> None:
        assert not Ticks(0)
        assert Ticks(-1)

    def test_repr_round_trips_and_str_shows_the_fraction(self) -> None:
        assert repr(Ticks(80)) == "Ticks(80)"
        assert str(Ticks(80)) == "1/3"
        assert str(Ticks(-480)) == "-2"

    def test_values_are_immutable(self) -> None:
        ticks = Ticks(1)
        with pytest.raises(AttributeError):
            ticks.count = 2  # type: ignore[misc]


class TestValuesBeyondPythonsPrintingLimit:
    """Python refuses to turn ints of more than 4300 digits into text, by default."""

    huge = 10**5000

    @pytest.fixture(autouse=True)
    def default_printing_limit(self) -> Iterator[None]:
        # The limit is configurable (PYTHONINTMAXSTRDIGITS); pin the default for these tests.
        previous = sys.get_int_max_str_digits()
        sys.set_int_max_str_digits(4300)
        yield
        sys.set_int_max_str_digits(previous)

    def test_an_unprintable_value_is_still_refused_as_not_representable(self) -> None:
        with pytest.raises(NotRepresentableError) as error:
            Ticks.of(1, self.huge)

        assert error.value.units == Fraction(1, self.huge)
        assert str(error.value) == f"<number too large to print> {NOT_REPRESENTABLE}"

    def test_an_unprintable_timebase_is_refused_as_invalid(self) -> None:
        with pytest.raises(InvalidTimebaseError) as error:
            Timebase(self.huge + 1)

        assert str(error.value) == (
            "a timebase must be a positive multiple of 240 ticks per unit, "
            "got <number too large to print>"
        )

    def test_an_unprintably_fine_timebase_still_explains_an_off_grid_value(self) -> None:
        timebase = Timebase(240 * self.huge)

        with pytest.raises(NotRepresentableError) as error:
            Ticks.of(1, 7, timebase=timebase)

        assert str(error.value) == (
            "1/7 of a unit is not a whole number of ticks at <number too large to print> "
            "ticks per unit; a fraction is exact only when its reduced denominator divides "
            "<number too large to print>"
        )

    def test_an_unprintably_fine_timebase_still_explains_a_mismatch(self) -> None:
        timebase = Timebase(240 * self.huge)

        with pytest.raises(TimebaseMismatchError) as error:
            Ticks(1) + Ticks(1, timebase=timebase)

        assert str(error.value) == (
            "cannot combine values at 240 and <number too large to print> ticks per unit; "
            "convert one with .to_timebase() first"
        )

    def test_printing_ticks_follows_the_same_limit_as_printing_ints(self) -> None:
        value = Ticks(self.huge)

        assert value + Ticks(1) == Ticks(self.huge + 1)
        with pytest.raises(ValueError, match="Exceeds the limit"):
            repr(value)


class _LyingInt(int):
    """An int subclass whose arithmetic lies."""

    def __add__(self, other: object) -> int:
        return 42

    def __mul__(self, other: object) -> int:
        return 42


class _HijackingInt(int):
    """An int subclass that hijacks being multiplied or divided into."""

    def __rmul__(self, other: object) -> int:
        return 42

    def __rdivmod__(self, other: object) -> tuple[int, int]:
        return (42, 0)


class _LyingFraction(Fraction):
    """A Fraction subclass that hijacks being multiplied or divided into."""

    def __rmul__(self, other: object) -> Fraction:  # type: ignore[override]
        return Fraction(42)

    def __rtruediv__(self, other: object) -> Fraction:  # type: ignore[override]
        return Fraction(42)


class _Beat(IntEnum):
    DOWNBEAT = 240


class TestSubclassesOfNumbers:
    """Values are stored and combined as plain ints and Fractions, whatever came in."""

    def test_an_int_subclass_cannot_change_the_arithmetic(self) -> None:
        assert Ticks(_LyingInt(1)) + Ticks(1) == Ticks(2)
        assert type(Ticks(_LyingInt(1)).count) is int

    def test_an_int_enum_member_is_stored_as_a_plain_int(self) -> None:
        assert type(Ticks(_Beat.DOWNBEAT).count) is int

    def test_an_int_subclass_cannot_change_scaling(self) -> None:
        assert Ticks(3) * _HijackingInt(2) == Ticks(6)
        assert Ticks(6) / _HijackingInt(2) == Ticks(3)

    def test_a_fraction_subclass_cannot_change_scaling(self) -> None:
        assert Ticks(1) * _LyingFraction(2) == Ticks(2)
        assert Ticks(2) / _LyingFraction(2) == Ticks(1)
