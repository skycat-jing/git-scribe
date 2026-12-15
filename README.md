# git-scribe

> Automated release notes and semantic changelog generator for open source maintainers.

git-scribe analyzes commit history and PR metadata using Conventional Commits to automatically format polished release notes and update CHANGELOG.md.

## Key Features
- Conventional Commit Parser: Automatically categorizes feat, fix, perf, and breaking changes.
- Automated CHANGELOG: Updates CHANGELOG.md and creates GitHub release drafts with a single command.
- Zero Configuration: Works out of the box with standard Git repositories.

## Quick Start
```bash
pip install git-scribe
git-scribe release --version 1.0.0
```

## License
MIT License
