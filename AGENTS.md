# Working on kairos240

Conventions for anyone (human or AI assistant) changing this repository.

## Setup

```sh
uv sync            # create .venv with the package and the dev tools
make install-hooks # pre-commit checks + `make gate` on pre-push
make gate          # lint + types + tests: must pass before every push
```

## Layout

- `src/kairos240/`: the library. Public names are re-exported from `__init__.py`;
  everything else lives in `_private` modules.
- `tests/`: acceptance, example and property-based tests.

Decisions are recorded where they apply: in the docstring or comment next to the code
they shape, so they cannot drift away from it.

## Rules

1. **Zero runtime dependencies.** The standard library only. Dev tools go in the `dev`
   dependency group.
2. **Exact arithmetic.** No `float` in library logic: use `int` and `fractions.Fraction`.
   Reject floats at the API boundary unless a function exists explicitly to convert them.
3. **Fail loudly.** Invalid or unrepresentable input raises the package's own exception
   (subclassing the matching built-in, e.g. `ValueError`). Never truncate or round silently.
4. **Small, symmetric public API.** Everything public is listed in `__all__`. Every
   `to_x` has a `from_x`.
5. **Immutable values.** `@dataclass(frozen=True, slots=True)`; optional arguments are
   keyword-only unless they mirror a standard-library signature (as `Ticks.of` mirrors
   `Fraction`); no boolean flag parameters.
6. **Tests prove behaviour.** Test first (`test:` commit red, `feat:` commit green). Use
   `pytest.mark.xfail(strict=True, raises=...)` for the red step. Property-based tests
   (Hypothesis) for every invariant and round trip; full-value assertions, including
   complete error messages. README examples run as doctests.
7. **Docstrings** open with a one-line summary; every public function and named method
   has an `Example:` section that runs as a doctest.
8. **Commits** follow Conventional Commits, are atomic, explain *why* in the body and
   pass `make gate`. Only content that could be public today goes into history.

See `CODE_REVIEW.md` for the review checklist.
