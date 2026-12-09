# Contributing

Thank you for helping. Bug reports, questions and pull requests are all welcome.

## Before you start

- **Bugs:** open an issue with the smallest code that shows the problem, what you
  expected and what happened.
- **New features or API changes:** open an issue first, so we can agree on the shape
  before you spend time on code. The public API is deliberately small.

## Making a change

```sh
uv sync
make install-hooks  # checks on commit, the full gate on push
make gate           # must pass before you open a pull request
```

GitHub Actions runs the same gate on every pull request, and the tests on every supported
Python.

- Read [`AGENTS.md`](AGENTS.md) for the conventions and
  [`CODE_REVIEW.md`](CODE_REVIEW.md) for what a review looks at.
- Write the test first and watch it fail for the right reason; say that reason in the
  pull request.
- One logical change per commit, with a message like `fix: refuse ...` or
  `docs: explain ...`: a type, then what the change does, in the imperative.
- Add a line to [`CHANGELOG.md`](CHANGELOG.md) under `Unreleased` for anything a user
  would notice.

## License

By contributing, you agree that your contribution is licensed under the
[MIT License](LICENSE), like the rest of the project.
