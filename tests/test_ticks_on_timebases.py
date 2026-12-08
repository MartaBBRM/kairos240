import operator
import pickle
from collections.abc import Callable
from fractions import Fraction

import pytest

from kairos240 import NotRepresentableError, Ticks, Timebase, TimebaseMismatchError

PPQN_960 = Timebase.PPQN_960
MISMATCH = (
    "cannot combine values at 240 and 960 ticks per unit; convert one with .to_timebase() first"
)


class TestTheDefaultTimebase:
    def test_values_are_on_240_ticks_per_unit_unless_told_otherwise(self) -> None:
        assert Ticks(1).timebase == Timebase.DEFAULT
        assert Ticks.of(1, 3).timebase == Timebase.DEFAULT

    def test_repr_stays_short_on_the_default_timebase(self) -> None:
        assert repr(Ticks(80)) == "Ticks(80)"

    def test_repr_does_not_depend_on_a_reassigned_preset(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setattr(Timebase, "DEFAULT", Timebase(480))

        assert repr(Ticks(1)) == "Ticks(1)"


class TestTicksOnATimebase:
    def test_a_value_keeps_its_timebase(self) -> None:
        assert Ticks(1, timebase=PPQN_960).timebase == PPQN_960

    def test_of_and_from_fraction_take_a_timebase(self) -> None:
        assert Ticks.of(1, 3, timebase=PPQN_960).count == 320
        assert Ticks.from_fraction(Fraction(1, 960), timebase=PPQN_960).count == 1

    def test_a_finer_timebase_holds_what_240_cannot(self) -> None:
        assert Ticks(1, timebase=PPQN_960).to_fraction() == Fraction(1, 960)

    def test_flicks_hold_a_pal_frame_and_an_audio_sample(self) -> None:
        assert Ticks.of(1, 25, timebase=Timebase.FLICKS).count == 28_224_000
        assert Ticks.of(1, 44_100, timebase=Timebase.FLICKS).count == 16_000

    def test_an_off_grid_value_names_the_timebase_it_missed(self) -> None:
        with pytest.raises(NotRepresentableError) as error:
            Ticks.of(1, 7, timebase=PPQN_960)

        assert error.value.timebase == PPQN_960
        assert str(error.value) == (
            "1/7 of a unit is not a whole number of ticks at 960 ticks per unit; "
            "a fraction is exact only when its reduced denominator divides 960"
        )

    def test_repr_names_a_timebase_other_than_the_default(self) -> None:
        assert repr(Ticks(1, timebase=PPQN_960)) == "Ticks(1, timebase=Timebase(960))"


class TestComparingAcrossTimebases:
    def test_the_same_moment_is_equal_on_any_timebase(self) -> None:
        assert Ticks(240) == Ticks(960, timebase=PPQN_960)
        assert hash(Ticks(240)) == hash(Ticks(960, timebase=PPQN_960))
        assert Ticks(1) != Ticks(1, timebase=PPQN_960)

    def test_zero_and_negative_values_hash_alike_on_any_timebase(self) -> None:
        assert hash(Ticks(0)) == hash(Ticks(0, timebase=Timebase.FLICKS))
        assert hash(Ticks(-80)) == hash(Ticks(-320, timebase=PPQN_960))

    def test_values_a_float_cannot_tell_apart_still_hash_apart(self) -> None:
        # Pins that hashing stays in exact ints: 2**60 + 1 and 2**60 + 3 are one float.
        assert hash(Ticks(2**60 + 1)) != hash(Ticks(2**60 + 3))
        coarse, finer = Timebase(240 * (2**60 + 1)), Timebase(240 * (2**60 + 3))
        assert hash(Ticks(1, timebase=coarse)) != hash(Ticks(1, timebase=finer))

    def test_order_follows_the_moment_not_the_count(self) -> None:
        assert Ticks(1, timebase=PPQN_960) < Ticks(1)
        assert Ticks(5, timebase=PPQN_960) > Ticks(1)
        assert Ticks(4, timebase=PPQN_960) <= Ticks(1) <= Ticks(4, timebase=PPQN_960)

    def test_the_ratio_of_two_values_is_exact_across_timebases(self) -> None:
        assert Ticks(480, timebase=PPQN_960) / Ticks(240) == Fraction(1, 2)


class TestArithmeticOnATimebase:
    def test_results_stay_on_the_timebase(self) -> None:
        a = Ticks(6, timebase=PPQN_960)
        b = Ticks(4, timebase=PPQN_960)

        assert a + b == Ticks(10, timebase=PPQN_960)
        assert a - b == Ticks(2, timebase=PPQN_960)
        assert -a == Ticks(-6, timebase=PPQN_960)
        assert abs(-a) == a
        assert +a == a
        assert a * 3 == Ticks(18, timebase=PPQN_960)
        assert a / 2 == Ticks(3, timebase=PPQN_960)
        assert a % b == Ticks(2, timebase=PPQN_960)
        assert divmod(a, b) == (1, Ticks(2, timebase=PPQN_960))
        assert a // b == 1

    def test_results_report_the_timebase_they_are_on(self) -> None:
        a = Ticks(6, timebase=PPQN_960)
        b = Ticks(4, timebase=PPQN_960)

        assert (a + b).timebase == PPQN_960
        assert (a - b).timebase == PPQN_960
        assert (-a).timebase == PPQN_960
        assert abs(a).timebase == PPQN_960
        assert (a * 3).timebase == PPQN_960
        assert (a / 2).timebase == PPQN_960
        assert (a % b).timebase == PPQN_960

    def test_scaling_off_the_grid_names_the_timebase(self) -> None:
        with pytest.raises(NotRepresentableError) as error:
            Ticks(1, timebase=PPQN_960) / 2

        assert error.value.timebase == PPQN_960


class TestMixingTimebases:
    @pytest.mark.parametrize(
        "combine",
        [operator.add, operator.sub, operator.floordiv, operator.mod, divmod],
        ids=["add", "subtract", "floor-divide", "modulo", "divmod"],
    )
    def test_values_on_different_timebases_need_a_conversion_first(
        self, combine: Callable[[Ticks, Ticks], object]
    ) -> None:
        with pytest.raises(TimebaseMismatchError) as error:
            combine(Ticks(1), Ticks(4, timebase=PPQN_960))

        assert str(error.value) == MISMATCH

    def test_the_mismatch_error_survives_pickling(self) -> None:
        with pytest.raises(TimebaseMismatchError) as error:
            Ticks(1) + Ticks(4, timebase=PPQN_960)

        restored = pickle.loads(pickle.dumps(error.value))  # noqa: S301 (our own data)

        assert restored.timebases == (Timebase.DEFAULT, PPQN_960)
        assert str(restored) == MISMATCH


class TestConvertingBetweenTimebases:
    def test_moving_to_a_finer_timebase_is_exact(self) -> None:
        assert Ticks.of(1, 3).to_timebase(PPQN_960) == Ticks(320, timebase=PPQN_960)
        assert Ticks.of(1, 3).to_timebase(PPQN_960).timebase == PPQN_960

    def test_moving_back_to_a_coarser_timebase_is_exact_when_the_value_fits(self) -> None:
        assert Ticks(320, timebase=PPQN_960).to_timebase(Timebase.DEFAULT) == Ticks(80)

    def test_a_finer_timebase_that_is_not_a_multiple_may_refuse(self) -> None:
        with pytest.raises(NotRepresentableError) as error:
            Ticks(1, timebase=Timebase.PPQN_480).to_timebase(Timebase(720))

        assert error.value.units == Fraction(1, 480)

    def test_a_value_that_does_not_fit_the_coarser_timebase_is_refused(self) -> None:
        with pytest.raises(NotRepresentableError) as error:
            Ticks(1, timebase=PPQN_960).to_timebase(Timebase.DEFAULT)

        assert error.value.units == Fraction(1, 960)
        assert error.value.timebase == Timebase.DEFAULT


class TestTheTimebaseArgument:
    @pytest.mark.parametrize(
        "build",
        [
            pytest.param(lambda timebase: Ticks(1, timebase=timebase), id="Ticks"),
            pytest.param(lambda timebase: Ticks.of(1, 3, timebase=timebase), id="of"),
            pytest.param(
                lambda timebase: Ticks.from_fraction(Fraction(1, 3), timebase=timebase),
                id="from_fraction",
            ),
            pytest.param(lambda timebase: Ticks(1).to_timebase(timebase), id="to_timebase"),
        ],
    )
    def test_must_be_a_timebase_on_every_entry_point(
        self, build: Callable[[object], Ticks]
    ) -> None:
        with pytest.raises(TypeError) as error:
            build(960)

        assert str(error.value) == "timebase must be a Timebase, got int"
