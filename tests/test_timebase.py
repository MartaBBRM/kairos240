import pytest

from kairos240 import TICKS_PER_UNIT, InvalidTimebaseError, Timebase


class _Int(int):
    pass


@pytest.mark.xfail(strict=True, raises=NotImplementedError)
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


@pytest.mark.xfail(strict=True, raises=NotImplementedError)
class TestInvalidTimebases:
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
    @pytest.mark.xfail(strict=True, raises=AttributeError)
    def test_the_default_is_240_ticks_per_unit(self) -> None:
        assert Timebase.DEFAULT.ticks_per_unit == TICKS_PER_UNIT  # type: ignore[attr-defined]

    @pytest.mark.xfail(strict=True, raises=AttributeError)
    def test_midi_resolutions(self) -> None:
        assert Timebase.PPQN_480.ticks_per_unit == 480  # type: ignore[attr-defined]
        assert Timebase.PPQN_960.ticks_per_unit == 960  # type: ignore[attr-defined]

    @pytest.mark.xfail(strict=True, raises=AttributeError)
    def test_flicks_are_705_600_000_per_second(self) -> None:
        assert Timebase.FLICKS.ticks_per_unit == 705_600_000  # type: ignore[attr-defined]

    @pytest.mark.xfail(strict=True, raises=AttributeError)
    @pytest.mark.parametrize(
        "rate",
        [
            24,
            25,
            30,
            48,
            50,
            60,
            90,
            100,
            120,
            144,
            8_000,
            16_000,
            22_050,
            44_100,
            48_000,
            96_000,
            192_000,
        ],
    )
    def test_flicks_hold_every_common_frame_and_sample_rate(self, rate: int) -> None:
        assert Timebase.FLICKS.ticks_per_unit % rate == 0  # type: ignore[attr-defined]
