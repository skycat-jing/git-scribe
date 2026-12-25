"""Parse Conventional Commit messages."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import List, Optional

HEADER = re.compile(
    r"^(?P<type>[a-zA-Z]+)(?:\((?P<scope>[^)]+)\))?(?P<breaking>!)?:\s*(?P<summary>.+)$"
)

TYPE_TITLES = {
    "feat": "Features",
    "fix": "Bug Fixes",
    "perf": "Performance",
    "refactor": "Refactoring",
    "docs": "Documentation",
    "test": "Tests",
    "build": "Build",
    "ci": "CI",
    "chore": "Chores",
    "revert": "Reverts",
}

TYPE_ORDER = ["feat", "fix", "perf", "refactor", "docs", "test", "build", "ci", "chore", "revert"]


@dataclass
class Commit:
    type: str
    scope: Optional[str]
    summary: str
    breaking: bool
    body: str = ""
    sha: Optional[str] = None

    def line(self) -> str:
        prefix = f"**{self.scope}:** " if self.scope else ""
        suffix = f" ({self.sha[:7]})" if self.sha else ""
        return f"- {prefix}{self.summary}{suffix}"


def parse_commit(message: str, sha: Optional[str] = None) -> Optional[Commit]:
    """Return a Commit for a Conventional Commit header, or None if it does not match."""
    if not message:
        return None
    header, _, body = message.partition("\n")
    match = HEADER.match(header.strip())
    if not match:
        return None
    commit_type = match.group("type").lower()
    if commit_type not in TYPE_TITLES:
        return None
    breaking = bool(match.group("breaking")) or "BREAKING CHANGE:" in body
    return Commit(
        type=commit_type,
        scope=match.group("scope"),
        summary=match.group("summary").strip(),
        breaking=breaking,
        body=body.strip(),
        sha=sha,
    )


def parse_messages(messages: List[str]) -> List[Commit]:
    commits: List[Commit] = []
    for message in messages:
        commit = parse_commit(message)
        if commit is not None:
            commits.append(commit)
    return commits


def group_by_type(commits: List[Commit]) -> List[tuple]:
    """Return [(title, [Commit])] in TYPE_ORDER; types with no commits are omitted."""
    buckets = {key: [] for key in TYPE_ORDER}
    for commit in commits:
        buckets.setdefault(commit.type, []).append(commit)
    ordered = []
    for key in TYPE_ORDER:
        if buckets.get(key):
            ordered.append((TYPE_TITLES.get(key, key.title()), buckets[key]))
    return ordered
