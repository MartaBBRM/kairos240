# kairos240

**Exact time in ticks of 1/240.** Thirds, fifths, tenths and sixteenths without
rounding errors, and a clear error instead of a silent guess when a value cannot be
exact.

> Status: early development (`0.1.0.dev0`). The API may still change.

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

Kairos counts whole **ticks**, each 1/240 of a unit you choose: a beat, a second, a bar.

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
kairos240.NotRepresentableError: 1/7 of a unit is not a whole number of ticks; exact denominators are the divisors of 240: 1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 16, 20, 24, 30, 40, 48, 60, 80, 120, 240

```

## Why 240?

240 = 2⁴ · 3 · 5 is the smallest number divisible by 12, 15, 16 and 60. A fraction of
a unit is exact if and only if its reduced denominator divides 240:

| Exact | Not exact |
|---|---|
| 1/2, 1/3, 1/4, 1/5, 1/6, 1/8, 1/10, 1/12, 1/15, 1/16, 1/20, 1/24, 1/30, 1/40, 1/48, 1/60, 1/80, 1/120, 1/240 | 1/7, 1/9, 1/25, 1/32, ... |

Choose the unit with that in mind. With a quarter-note unit, a thirty-second note is
30 ticks, but MIDI files often use 480 or 960 ticks per quarter note, and their finest
positions do not fit this grid. With a one-second unit, 24, 30 and 60 fps frames are
exact, but 25 fps (PAL) is not.

## Why Kairos?

Counting time in whole ticks is not new: MIDI files and audio software have done it for
decades. But a bare integer protects nothing: no rule stops a value from slipping off the
grid. Kairos makes the grid part of the type, so exactness is a guarantee rather than a
convention, and anything that would have to be rounded is refused.

`fractions.Fraction` is exact too, but it has no grid at all: 1/7 is as welcome as 1/4,
and denominators grow as values are combined. A `Ticks` value is a single `int`: compact,
fast to compare and trivial to store.

It also started as an exploration of number bases beyond ten.

## API at a glance

| | |
|---|---|
| `Ticks(count)` | a whole number of ticks |
| `Ticks.of(numerator, denominator=1)` | a fraction of a unit, read like `Fraction` |
| `Ticks.from_fraction(units)` / `ticks.to_fraction()` | to and from `int` or `Fraction` units |
| `+`, `-`, unary `-`, `abs()` | between `Ticks` |
| `ticks * k`, `ticks / k` | by an `int` or `Fraction`; leaving the grid raises |
| `ticks / other_ticks` | their exact ratio, as a `Fraction` |
| `//`, `%`, `divmod()` | whole steps and the remainder, e.g. bars and beats |
| comparisons, `hash()`, `bool()` | like numbers; only zero is false |

Floats are refused everywhere: they cannot say which fraction they meant. Errors
subclass `kairos240.KairosError` and the matching built-in (`ValueError`), so either can
be caught; `NotRepresentableError.units` holds the value that did not fit.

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
supported Python. Conventions are in [`AGENTS.md`](AGENTS.md) and the review checklist in
[`CODE_REVIEW.md`](CODE_REVIEW.md).

## License

[MIT](LICENSE) © 2026 Marta Błahuta
