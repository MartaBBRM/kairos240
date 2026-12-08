# Changelog

Notable changes to kairos240. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and versions follow
[Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.1.0] - 2026-12-09

First public release.

### Added

- `Ticks`: an exact position or duration as a whole number of ticks, with arithmetic,
  comparisons and hashing; values that cannot be exact are refused, never rounded.
- `Timebase`: 240 ticks per unit by default, or any positive multiple of 240, with
  presets for 480 and 960 PPQN and for flicks.
- Exact conversion between timebases, and exact comparison across them.
- `KairosError` and its subclasses `NotRepresentableError`, `TimebaseMismatchError` and
  `InvalidTimebaseError`, all also `ValueError`.

[Unreleased]: https://github.com/MartaBBRM/kairos240/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/MartaBBRM/kairos240/releases/tag/v0.1.0
