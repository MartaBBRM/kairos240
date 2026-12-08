"""Outside-in: the problems Kairos exists to solve, written as a user would meet them."""

import pytest

from kairos240 import NotRepresentableError, Ticks

pytestmark = pytest.mark.xfail(strict=True, raises=NotImplementedError)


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
        "1/25 of a unit is not a whole number of ticks; exact denominators are the "
        "divisors of 240: 1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 16, 20, 24, 30, 40, 48, 60, "
        "80, 120, 240"
    )
