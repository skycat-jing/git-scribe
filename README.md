# git-scribe

Turn Conventional Commits into grouped release notes and a CHANGELOG.md section.
Standard library only, Python 3.9+.

## What it does

- Reads commit messages with `git log` and keeps the Conventional Commits
  (`feat:`, `fix(scope):`, `feat!:`, `BREAKING CHANGE:` in the body).
- Groups them under Features, Bug Fixes, Performance, Refactoring, Documentation,
  Tests, Build, CI, Chores, Reverts, with a Breaking Changes section first.
- Prints a Markdown section for the given version, or inserts it at the top of an
  existing CHANGELOG.md (below the `# Changelog` title).

## Install

```console
$ pip install .
```

or run it from the source tree:

```console
$ PYTHONPATH=src python3 -m git_scribe --help
```

## Usage

```console
$ git-scribe release --tag v1.0.0
$ git-scribe release --tag v1.0.0 --range v0.9.0..HEAD --write CHANGELOG.md
$ git-scribe release --repo ./my-project --tag v1.0.0 --date 2026-01-01
```

| Option | Meaning |
| --- | --- |
| `--repo PATH` | Git repository path (default `.`). |
| `--range REV` | Revision range passed to `git log` (default `HEAD`, whole history). |
| `--tag VERSION` | Version label for the section, e.g. `v1.0.0` (required). |
| `--date YYYY-MM-DD` | Release date; defaults to today. |
| `--write FILE` | Insert the section into this CHANGELOG.md instead of printing it. |

Exit code is 0 on success, 2 when `git log` fails (for example, not a repository).

## Example output

```markdown
## [v1.0.0] - 2026-01-01

### Breaking Changes

- **api:** drop old endpoint

### Features

- add login

### Bug Fixes

- **cli:** handle empty input
```

## Tests

```console
$ PYTHONPATH=src python3 -m unittest discover -s tests
```

14 tests cover commit parsing, grouping, changelog insertion and the CLI
(including a temporary git repository).

## License

MIT
