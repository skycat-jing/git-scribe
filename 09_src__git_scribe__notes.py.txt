"""Render release notes and update a CHANGELOG.md."""

from __future__ import annotations

import datetime as _dt
import os
from typing import List, Optional

from .commits import Commit, group_by_type


def render_notes(commits: List[Commit], version: str, date: Optional[str] = None) -> str:
    date = date or _dt.date.today().isoformat()
    lines = [f"## [{version}] - {date}", ""]
    breaking = [c for c in commits if c.breaking]
    if breaking:
        lines.append("### Breaking Changes")
        lines.append("")
        for commit in breaking:
            lines.append(commit.line())
        lines.append("")
    for title, items in group_by_type(commits):
        lines.append(f"### {title}")
        lines.append("")
        for commit in items:
            lines.append(commit.line())
        lines.append("")
    if not commits:
        lines.append("No Conventional Commit entries found.")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def update_changelog(existing: str, section: str) -> str:
    """Insert a new section after the top heading, keeping older entries below."""
    if not existing.strip():
        return "# Changelog\n\n" + section
    lines = existing.splitlines()
    insert_at = None
    for index, line in enumerate(lines):
        if line.startswith("# "):
            insert_at = index + 1
            break
    if insert_at is None:
        return section + "\n" + existing
    head = "\n".join(lines[:insert_at]).rstrip()
    tail = "\n".join(lines[insert_at:]).lstrip("\n")
    parts = [head, "", section.rstrip(), ""]
    if tail:
        parts.append(tail)
    return "\n".join(parts).rstrip() + "\n"


def write_changelog(path: str, section: str) -> None:
    existing = ""
    if os.path.isfile(path):
        with open(path, "r", encoding="utf-8") as handle:
            existing = handle.read()
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(update_changelog(existing, section))
