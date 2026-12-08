"""Outside-in: the problems Kairos exists to solve, written as a user would meet them."""

from fractions import Fraction

import pytest

from kairos240 import NotRepresentableError, Ticks, Timebase


def test_stepping_by_tenths_lands_exactly_where_floats_drift() -> None:
    float_position = 0.0
    position = Ticks(0)
    for _ in range(10):
        float_position += 0.1
        position += Ticks.of(1, 10)

    assert float_position != 1.0  # the problem: 0.9999999999999999
    assert position == Ticks.of(1)  # the fix


def test_a_bar_of_mixed_subdivisions_lasts_exactly_four_beats() -> None:
    beat = Ticks.of(1)  # the unit is a quarter note
    triplet_eighths = [beat / 3] * 3
    sixteenths = [beat / 4] * 4
    quintuplets = [beat / 5] * 5
    bar = [*triplet_eighths, *sixteenths, *quintuplets, beat]

    assert sum(bar, Ticks(0)) == beat * 4


def test_film_and_video_frames_meet_every_sixth_of_a_second() -> None:
    second = Ticks.of(1)
    film_frames = {second / 24 * n for n in range(25)}
    video_frames = {second / 30 * n for n in range(31)}

    every_sixth_of_a_second = {
        Ticks(0),
        Ticks(40),
        Ticks(80),
        Ticks(120),
        Ticks(160),
        Ticks(200),
        Ticks(240),
    }
    assert film_frames & video_frames == every_sixth_of_a_second


def test_a_pal_frame_is_rejected_instead_of_rounded() -> None:
    with pytest.raises(NotRepresentableError) as error:
        Ticks.of(1, 25)

    assert str(error.value) == (
        "1/25 of a unit is not a whole number of ticks at 240 ticks per unit; "
        "a fraction is exact only when its reduced denominator divides 240"
    )


@pytest.mark.xfail(strict=True, raises=NotImplementedError)
def test_a_480_ppqn_midi_file_keeps_its_finest_positions() -> None:
    finest = Ticks(1, timebase=Timebase.PPQN_480)  # one tick of the file
    triplet = Ticks.of(1, 3)  # written on the default grid

    assert finest.to_fraction() == Fraction(1, 480)
    assert triplet.to_timebase(Timebase.PPQN_480) + finest == Ticks(161, timebase=Timebase.PPQN_480)


@pytest.mark.xfail(strict=True, raises=NotImplementedError)
def test_pal_frames_and_audio_samples_meet_on_flicks() -> None:
    second = Ticks.of(1, timebase=Timebase.FLICKS)
    pal_frame = second / 25
    sample = second / 48_000

    assert pal_frame / sample == 1920  # samples per PAL frame at 48 kHz
