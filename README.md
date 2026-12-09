# kairos240

**Exact time in whole ticks.** Thirds, fifths, tenths and sixteenths without rounding
errors on a grid of 240 ticks per unit, or on any finer grid that is a multiple of 240,
and a clear error instead of a silent guess when a value cannot be exact.

> Status: alpha (`0.1.0`). The API may still change before 1.0.

## Install

```sh
pip install kairos240
```

or `uv add kairos240`. Requires Python 3.11 or newer; no other dependencies.

## The problem

Binary floating point cannot store 1/3, 1/5 or 1/10 exactly. Step through a timeline
in tenths and you never quite arrive:

```python
>>> position = 0.0
>>> for _ in range(10):
...     position += 0.1
>>> position
0.9999999999999999

```

Music (triplets next to sixteenths), animation and video (24 fps next to 30 fps) hit
this constantly: positions drift, and "is this event on the beat?" stops being a
reliable question.

## The fix

Kairos counts whole **ticks**, by default 1/240 of a unit you choose: a beat, a second,
a bar.

```python
>>> from kairos240 import Ticks
>>> position = Ticks(0)
>>> for _ in range(10):
...     position += Ticks.of(1, 10)
>>> position == Ticks.of(1)
True

```

A bar mixing triplets, sixteenths and quintuplets lasts exactly four beats:

```python
>>> beat = Ticks.of(1)
>>> bar = [beat / 3] * 3 + [beat / 4] * 4 + [beat / 5] * 5 + [beat]
>>> sum(bar, Ticks(0)) == beat * 4
True

```

And a value that cannot be exact is refused, not rounded:

```python
>>> Ticks.of(1, 7)
Traceback (most recent call last):
    ...
kairos240.NotRepresentableError: 1/7 of a unit is not a whole number of ticks at 240 ticks per unit; a fraction is exact only when its reduced denominator divides 240

```

## Why 240?

240 = 2⁴ · 3 · 5 is the smallest number divisible by 12, 15, 16 and 60. A fraction of
a unit is exact if and only if its reduced denominator divides 240:

| Exact | Not exact |
|---|---|
| 1/2, 1/3, 1/4, 1/5, 1/6, 1/8, 1/10, 1/12, 1/15, 1/16, 1/20, 1/24, 1/30, 1/40, 1/48, 1/60, 1/80, 1/120, 1/240 | 1/7, 1/9, 1/25, 1/32, ... |

With a quarter-note unit, a thirty-second note is 30 ticks. When 240 is not fine enough,
pick a finer timebase.

## Timebases

A `Timebase` says how many ticks make one unit. It is always a multiple of 240, so every
subdivision above stays exact on every timebase. A value always moves without loss to a
timebase whose ticks per unit is a multiple of its own; the presets form such a chain:
240, 480, 960, then flicks.

| Preset | Ticks per unit | For |
|---|---|---|
| `Timebase.DEFAULT` | 240 | musical subdivisions: triplets and quintuplets, not septuplets |
| `Timebase.PPQN_480`, `Timebase.PPQN_960` | 480, 960 | MIDI files at those resolutions |
| `Timebase.FLICKS` | 705,600,000 per second | 24, 25, 30, 48, 50, 60, 72, 90, 100, 120 and 144 fps, 23.976, 29.97 and 59.94 fps, and audio sample rates from 8 to 192 kHz |

Any other positive multiple of 240 works too, e.g. `Timebase(3840)`.

```python
>>> from kairos240 import Timebase
>>> Ticks(1, timebase=Timebase.PPQN_960).to_fraction()  # one tick of a 960 PPQN file
Fraction(1, 960)
>>> frame = Ticks.of(1, 25, timebase=Timebase.FLICKS)  # a PAL frame, with seconds as units
>>> sample = Ticks.of(1, 48_000, timebase=Timebase.FLICKS)
>>> frame / sample  # samples per frame, exactly
Fraction(1920, 1)

```

Values on different timebases compare exactly, but adding them needs an explicit
conversion, which is exact or refused:

```python
>>> Ticks(240) == Ticks(960, timebase=Timebase.PPQN_960)
True
>>> Ticks(1) + Ticks(4, timebase=Timebase.PPQN_960)
Traceback (most recent call last):
    ...
kairos240.TimebaseMismatchError: cannot combine values at 240 and 960 ticks per unit; convert one with .to_timebase() first
>>> Ticks(1).to_timebase(Timebase.PPQN_960) + Ticks(4, timebase=Timebase.PPQN_960)
Ticks(8, timebase=Timebase(960))

```

## Why Kairos?

Counting time in whole ticks is not new: MIDI files and audio software have done it for
decades. But a bare integer protects nothing: no rule stops a value from slipping off the
grid. Kairos makes the grid part of the type, so exactness is a guarantee rather than a
convention, and anything that would have to be rounded is refused.

`fractions.Fraction` is exact too, but it has no grid at all: 1/7 is as welcome as 1/4,
and denominators grow as values are combined. A `Ticks` value is a single `int`: compact,
fast to compare and trivial to store.

It also started as an exploration of number bases beyond ten.

## Use it for

- **MIDI and sequencers**: positions in PPQN ticks. A file's resolution fits any timebase
  it divides, e.g. 96 PPQN on 480.
- **Rhythm games**: judging whether a hit landed on a triplet or a sixteenth without an
  epsilon.
- **Fixed-step loops**: 60 or 120 updates per second on the default timebase, 144 on
  flicks, counted exactly.
- **Animation and video**: frame positions at mixed frame rates, 29.97 fps included, on
  flicks.
- **Audio**: sample positions at 44.1 and 48 kHz on flicks, on the same timeline as
  video frames.

```python
>>> Ticks.of(1, 96, timebase=Timebase.PPQN_480).count  # one tick of a 96 PPQN file
5
>>> Ticks.of(1, 120).count  # one update at 120 Hz, on the default timebase
2
>>> Ticks.of(1, 72, timebase=Timebase.FLICKS).count  # one frame on a 72 Hz display
9800000
>>> Ticks.of(1, 144, timebase=Timebase.FLICKS).count  # one update at 144 Hz
4900000
>>> Ticks.of(1001, 30_000, timebase=Timebase.FLICKS).count  # one 29.97 fps frame
23543520
>>> Ticks.of(1, 44_100, timebase=Timebase.FLICKS).count  # one sample at 44.1 kHz
16000
>>> Ticks.of(1, 48_000, timebase=Timebase.FLICKS).count  # one sample at 48 kHz
14700

```

The default timebase refuses what it cannot hold exactly: `Ticks.of(1, 144)` raises
`NotRepresentableError`. Need septuplets? Pick a timebase divisible by 7:

```python
>>> Ticks.of(1, 7, timebase=Timebase(1680)).count  # one septuplet
240

```

Not for: dates, time zones or measuring how long something took. Use `datetime` and
`time.perf_counter()` for those.

## API at a glance

| | |
|---|---|
| `Ticks(count, *, timebase=Timebase.DEFAULT)` | a whole number of ticks |
| `Ticks.of(numerator, denominator=1, *, timebase=...)` | a fraction of a unit, read like `Fraction` |
| `Ticks.from_fraction(units, *, timebase=...)` / `ticks.to_fraction()` | to and from `int` or `Fraction` units |
| `ticks.to_timebase(timebase)` | the same value on another timebase, exactly or refused |
| `Timebase(ticks_per_unit)` | any positive multiple of 240; presets above |
| `+`, `-`, unary `+` and `-`, `abs()` | between `Ticks` on the same timebase |
| `ticks * k`, `ticks / k` | by an `int` or `Fraction`; leaving the grid raises |
| `ticks / other_ticks` | their exact ratio, as a `Fraction` |
| `//`, `%`, `divmod()` | whole steps and the remainder (same timebase), e.g. bars and beats |
| comparisons, `hash()`, `bool()` | like numbers, across timebases; only zero is false |

Floats are refused everywhere: they cannot say which fraction they meant. Errors
(`NotRepresentableError`, `TimebaseMismatchError`, `InvalidTimebaseError`) subclass
`kairos240.KairosError` and `ValueError`, so either can be caught.
`NotRepresentableError.units` and `.timebase` hold the value that did not fit and the grid
it missed.

## Why the name Kairos?

Kairos was the Greek god of the right moment. The word may first have meant an opening:
the narrow gap an arrow must fly through to find its mark. Kairos helps every event land
on its moment, exactly.

## Development

Requires [uv](https://docs.astral.sh/uv/).

```sh
uv sync
make install-hooks  # checks on commit, the full gate on push
make gate           # lint, strict type checks, tests with coverage and doctests
```

`make mutate` runs mutation testing and `make gate-matrix` runs the tests on every
supported Python. To propose a change, see
[`CONTRIBUTING.md`](https://github.com/MartaBBRM/kairos240/blob/main/CONTRIBUTING.md). For what changed in each
release, see [`CHANGELOG.md`](https://github.com/MartaBBRM/kairos240/blob/main/CHANGELOG.md).

## License

[MIT](https://github.com/MartaBBRM/kairos240/blob/main/LICENSE) © 2026 Marta Błahuta
