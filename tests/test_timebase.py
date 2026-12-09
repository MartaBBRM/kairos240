from fractions import Fraction

import pytest

from kairos240 import InvalidTimebaseError, Timebase


class _Int(int):
    pass


class _LyingInt(int):
    """An int subclass that claims to pass every check."""

    def __lt__(self, other: object) -> bool:
        return False

    def __mod__(self, other: object) -> int:
        return 0


class TestValidTimebases:
    @pytest.mark.parametrize("ticks_per_unit", [240, 480, 960, 3840, 705_600_000])
    def test_any_positive_multiple_of_240_is_a_timebase(self, ticks_per_unit: int) -> None:
        assert Timebase(ticks_per_unit).ticks_per_unit == ticks_per_unit

    def test_timebases_with_the_same_ticks_are_equal(self) -> None:
        assert Timebase(960) == Timebase(960)
        assert hash(Timebase(960)) == hash(Timebase(960))
        assert Timebase(960) != Timebase(480)

    def test_repr_rebuilds_the_timebase(self) -> None:
        assert repr(Timebase(960)) == "Timebase(960)"

    def test_timebases_are_immutable(self) -> None:
        timebase = Timebase(960)
        with pytest.raises(AttributeError):
            timebase.ticks_per_unit = 480  # type: ignore[misc]

    def test_an_int_subclass_is_stored_as_a_plain_int(self) -> None:
        assert type(Timebase(_Int(240)).ticks_per_unit) is int


class TestInvalidTimebases:
    @pytest.mark.parametrize("ticks_per_unit", [100, -7])
    def test_an_int_subclass_cannot_slip_past_the_rule(self, ticks_per_unit: int) -> None:
        with pytest.raises(InvalidTimebaseError):
            Timebase(_LyingInt(ticks_per_unit))

    @pytest.mark.parametrize(
        ("ticks_per_unit", "message"),
        [
            (100, "a timebase must be a positive multiple of 240 ticks per unit, got 100"),
            (0, "a timebase must be a positive multiple of 240 ticks per unit, got 0"),
            (-240, "a timebase must be a positive multiple of 240 ticks per unit, got -240"),
        ],
    )
    def test_anything_but_a_positive_multiple_of_240_is_refused(
        self, ticks_per_unit: int, message: str
    ) -> None:
        with pytest.raises(InvalidTimebaseError) as error:
            Timebase(ticks_per_unit)

        assert str(error.value) == message

    @pytest.mark.parametrize(
        ("ticks_per_unit", "message"),
        [
            (240.0, "ticks per unit must be an int, got float"),
            (True, "ticks per unit must be an int, got bool"),
            ("240", "ticks per unit must be an int, got str"),
        ],
    )
    def test_ticks_per_unit_must_be_an_int(self, ticks_per_unit: object, message: str) -> None:
        with pytest.raises(TypeError) as error:
            Timebase(ticks_per_unit)  # type: ignore[arg-type]

        assert str(error.value) == message


class TestPresets:
    def test_the_default_is_240_ticks_per_unit(self) -> None:
        assert Timebase.DEFAULT.ticks_per_unit == 240

    def test_midi_resolutions(self) -> None:
        assert Timebase.PPQN_480.ticks_per_unit == 480
        assert Timebase.PPQN_960.ticks_per_unit == 960

    def test_each_preset_is_a_multiple_of_the_one_before(self) -> None:
        assert Timebase.PPQN_480.ticks_per_unit == 2 * Timebase.DEFAULT.ticks_per_unit
        assert Timebase.PPQN_960.ticks_per_unit == 2 * Timebase.PPQN_480.ticks_per_unit
        assert Timebase.FLICKS.ticks_per_unit == 735_000 * Timebase.PPQN_960.ticks_per_unit

    def test_flicks_are_705_600_000_per_second(self) -> None:
        assert Timebase.FLICKS.ticks_per_unit == 705_600_000

    @pytest.mark.parametrize(
        "rate",
        [
            24,
            25,
            30,
            48,
            50,
            60,
            72,
            90,
            100,
            120,
            144,
            8_000,
            11_025,
            16_000,
            22_050,
            32_000,
            44_100,
            48_000,
            88_200,
            96_000,
            176_400,
            192_000,
        ],
    )
    def test_flicks_hold_every_common_frame_and_sample_rate(self, rate: int) -> None:
        assert Timebase.FLICKS.ticks_per_unit % rate == 0

    @pytest.mark.parametrize(
        ("numerator", "denominator", "ticks"),
        [(1001, 24_000, 29_429_400), (1001, 30_000, 23_543_520), (1001, 60_000, 11_771_760)],
        ids=["23.976 fps", "29.97 fps", "59.94 fps"],
    )
    def test_flicks_hold_frames_at_the_1001_rates(
        self, numerator: int, denominator: int, ticks: int
    ) -> None:
        frame = Fraction(numerator, denominator) * Timebase.FLICKS.ticks_per_unit

        assert frame == ticks
