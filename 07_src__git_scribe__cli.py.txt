"""Command line entry point for git-scribe."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from typing import List, Optional

from . import __version__
from .commits import parse_messages
from .notes import render_notes, update_changelog


def read_git_log(repo: str, rev_range: str) -> List[str]:
    """Return full commit messages from git log in a NUL-separated stream."""
    cmd = ["git", "-C", repo, "log", "--format=%H%x1f%B%x1e", rev_range]
    completed = subprocess.run(cmd, capture_output=True, text=True)
    if completed.returncode != 0:
        raise RuntimeError(completed.stderr.strip() or "git log failed")
    messages: List[str] = []
    for record in completed.stdout.split("\x1e"):
        record = record.strip()
        if not record:
            continue
        sha, _, body = record.partition("\x1f")
        messages.append(f"{body.strip()}\x00{sha.strip()}")
    return messages


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="git-scribe",
        description="Group Conventional Commits into release notes and update CHANGELOG.md.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    release = sub.add_parser("release", help="Build a release note section from git history")
    release.add_argument("--repo", default=".", help="Git repository path (default: .)")
    release.add_argument("--range", dest="rev_range", default="HEAD",
                         help="Revision range for git log (default: HEAD, the whole history)")
    release.add_argument("--tag", required=True, help="Version label, e.g. v1.0.0")
    release.add_argument("--date", help="Release date (YYYY-MM-DD), default today")
    release.add_argument("--write", metavar="CHANGELOG", help="Insert the section into this CHANGELOG.md")

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "release":
        try:
            raw = read_git_log(args.repo, args.rev_range)
        except (RuntimeError, FileNotFoundError) as exc:
            print(f"git-scribe: {exc}", file=sys.stderr)
            return 2
        messages = []
        for item in raw:
            body, _, sha = item.partition("\x00")
            messages.append(body)
        commits = parse_messages(messages)
        section = render_notes(commits, args.tag, args.date)
        if args.write:
            existing = ""
            if os.path.isfile(args.write):
                with open(args.write, "r", encoding="utf-8") as handle:
                    existing = handle.read()
            with open(args.write, "w", encoding="utf-8") as handle:
                handle.write(update_changelog(existing, section))
            print(f"updated {args.write} with {len(commits)} commits")
        else:
            sys.stdout.write(section)
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
