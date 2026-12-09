"""Invariants that must hold for every value, not just the examples we thought of."""

from collections.abc import Callable
from fractions import Fraction

import pytest
from hypothesis import given
from hypothesis import strategies as st

from kairos240 import NotRepresentableError, Ticks, Timebase

DIVISORS_OF_240 = (1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 16, 20, 24, 30, 40, 48, 60, 80, 120, 240)

counts = st.integers(min_value=-(10**30), max_value=10**30)
ticks = st.builds(Ticks, counts)
nonzero_ticks = ticks.filter(bool)
positive_ticks = st.builds(Ticks, st.integers(min_value=1, max_value=10**30))
negative_ticks = st.builds(Ticks, st.integers(min_value=-(10**30), max_value=-1))
factors = st.integers(min_value=-(10**6), max_value=10**6)
nonzero_factors = factors.filter(bool)
denominators = st.integers(min_value=1, max_value=10**4)
off_grid_fractions = st.fractions(max_denominator=10**4).filter(
    lambda value: value.denominator not in DIVISORS_OF_240
)


@st.composite
def off_grid_scalings(draw: st.DrawFn) -> tuple[Ticks, Fraction]:
    """A count that is not a multiple of d, scaled by 1/d: the result falls between ticks."""
    denominator = draw(st.integers(min_value=2, max_value=10**4))
    whole = draw(st.integers(min_value=-(10**12), max_value=10**12))
    remainder = draw(st.integers(min_value=1, max_value=denominator - 1))
    return Ticks(denominator * whole + remainder), Fraction(1, denominator)


@given(ticks)
def test_fraction_round_trip(value: Ticks) -> None:
    assert Ticks.from_fraction(value.to_fraction()) == value


@given(st.integers(), st.sampled_from(DIVISORS_OF_240))
def test_every_divisor_of_240_is_exact(numerator: int, denominator: int) -> None:
    assert Ticks.of(numerator, denominator).to_fraction() == Fraction(numerator, denominator)


@given(off_grid_fractions)
def test_a_denominator_that_does_not_divide_240_is_refused(value: Fraction) -> None:
    with pytest.raises(NotRepresentableError):
        Ticks.from_fraction(value)


@given(st.sampled_from(DIVISORS_OF_240))
def test_n_equal_parts_make_a_whole(parts: int) -> None:
    assert Ticks.of(1, parts) * parts == Ticks.of(1)


@given(ticks, ticks, ticks)
def test_addition_is_an_abelian_group(a: Ticks, b: Ticks, c: Ticks) -> None:
    assert a + b == b + a
    assert (a + b) + c == a + (b + c)
    assert a + Ticks(0) == a
    assert a + -a == Ticks(0)
    assert a - b == a + -b


@given(ticks, ticks)
def test_order_agrees_with_the_fractions(a: Ticks, b: Ticks) -> None:
    assert (a < b) == (a.to_fraction() < b.to_fraction())
    assert (a == b) == (a.to_fraction() == b.to_fraction())


@given(ticks, ticks, factors)
def test_multiplication_distributes(a: Ticks, b: Ticks, k: int) -> None:
    assert (a + b) * k == a * k + b * k


@given(st.integers(min_value=-(10**12), max_value=10**12), factors, denominators)
def test_scaling_that_stays_on_the_grid_is_exact(whole: int, k: int, d: int) -> None:
    assert Ticks(d * whole) * Fraction(k, d) == Ticks(whole * k)


@given(off_grid_scalings())
def test_scaling_that_leaves_the_grid_is_refused(scaling: tuple[Ticks, Fraction]) -> None:
    value, factor = scaling
    with pytest.raises(NotRepresentableError):
        value * factor


@given(ticks, nonzero_factors)
def test_division_undoes_multiplication(a: Ticks, k: int) -> None:
    assert (a * k) / k == a


@given(ticks, nonzero_ticks)
def test_ratio_of_ticks_is_the_ratio_of_their_fractions(a: Ticks, b: Ticks) -> None:
    assert a / b == a.to_fraction() / b.to_fraction()


@given(ticks, nonzero_ticks)
def test_divmod_splits_into_whole_steps_and_a_remainder(a: Ticks, b: Ticks) -> None:
    steps, remainder = divmod(a, b)

    assert b * steps + remainder == a
    assert steps == a // b
    assert remainder == a % b


@given(ticks, positive_ticks)
def test_the_remainder_of_a_positive_step_lies_below_it(a: Ticks, b: Ticks) -> None:
    assert Ticks(0) <= a % b < b


@given(ticks, negative_ticks)
def test_the_remainder_of_a_negative_step_takes_its_sign(a: Ticks, b: Ticks) -> None:
    assert b < a % b <= Ticks(0)


@given(ticks)
def test_repr_evaluates_back_to_the_same_value(value: Ticks) -> None:
    assert eval(repr(value), {"Ticks": Ticks}) == value  # noqa: S307


@given(counts)
def test_equal_values_built_differently_hash_equally(count: int) -> None:
    assert hash(Ticks(count)) == hash(Ticks.from_fraction(Fraction(count, 240)))


timebases = st.builds(Timebase, st.integers(min_value=1, max_value=10**6).map(lambda k: k * 240))
ticks_on_any_timebase = st.builds(Ticks, counts, timebase=timebases)
refinements = st.integers(min_value=1, max_value=1000)


@given(ticks_on_any_timebase)
def test_fraction_round_trip_on_any_timebase(value: Ticks) -> None:
    assert Ticks.from_fraction(value.to_fraction(), timebase=value.timebase) == value


@given(ticks_on_any_timebase, refinements)
def test_a_finer_timebase_holds_the_same_moment(value: Ticks, k: int) -> None:
    finer = Timebase(value.timebase.ticks_per_unit * k)

    assert value.to_timebase(finer) == value
    assert value.to_timebase(finer).to_timebase(value.timebase) == value
    assert hash(value.to_timebase(finer)) == hash(value)


@given(ticks, timebases)
def test_every_value_on_the_default_grid_fits_every_timebase(
    value: Ticks, timebase: Timebase
) -> None:
    assert value.to_timebase(timebase).to_fraction() == value.to_fraction()


@given(ticks_on_any_timebase, ticks_on_any_timebase)
def test_comparisons_across_timebases_follow_the_fractions(a: Ticks, b: Ticks) -> None:
    assert (a == b) == (a.to_fraction() == b.to_fraction())
    assert (a < b) == (a.to_fraction() < b.to_fraction())


@given(ticks_on_any_timebase)
def test_repr_rebuilds_a_value_on_any_timebase(value: Ticks) -> None:
    rebuilt = eval(repr(value), {"Ticks": Ticks, "Timebase": Timebase})  # noqa: S307

    assert rebuilt == value
    assert rebuilt.timebase == value.timebase


def _outcome(operation: Callable[[], Ticks]) -> tuple[object, ...]:
    """What an operation gives: the ticks it returns, or the error it raises and its fields."""
    try:
        result = operation()
    except NotRepresentableError as error:
        return ("refused", error.units, error.timebase)
    except ZeroDivisionError:
        return ("division by zero",)
    return ("ticks", result.count, result.timebase)


@st.composite
def int_scalings(draw: st.DrawFn) -> tuple[Ticks, int]:
    """A value and an int; half the time the value is a multiple of it, so it divides."""
    factor = draw(factors)
    value = draw(ticks_on_any_timebase)
    if draw(st.booleans()):
        value = Ticks(value.count * factor, timebase=value.timebase)
    return value, factor


@given(int_scalings())
def test_scaling_by_an_int_matches_scaling_by_the_same_fraction(
    scaling: tuple[Ticks, int],
) -> None:
    # Ints skip Fraction for speed; the grid rule must come out the same both ways.
    value, k = scaling

    assert _outcome(lambda: value * k) == _outcome(lambda: value * Fraction(k))
    assert _outcome(lambda: value / k) == _outcome(lambda: value / Fraction(k))
