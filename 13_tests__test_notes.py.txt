import unittest

from git_scribe.commits import parse_messages
from git_scribe.notes import render_notes, update_changelog


class NotesTests(unittest.TestCase):
    def test_render_groups_and_breaking(self):
        commits = parse_messages(["feat: add x", "fix: repair y", "feat!: remove z"])
        text = render_notes(commits, "v1.0.0", "2026-01-01")
        self.assertIn("## [v1.0.0] - 2026-01-01", text)
        self.assertIn("### Breaking Changes", text)
        self.assertIn("### Features", text)
        self.assertIn("### Bug Fixes", text)
        self.assertIn("- add x", text)
        self.assertIn("- repair y", text)

    def test_render_empty(self):
        text = render_notes([], "v0.1.0", "2026-01-01")
        self.assertIn("No Conventional Commit entries found.", text)

    def test_update_changelog_inserts_below_title(self):
        existing = "# Changelog\n\n## [v0.1.0] - 2025-01-01\n\n- old\n"
        result = update_changelog(existing, "## [v0.2.0] - 2026-01-01\n\n- new\n")
        self.assertTrue(result.startswith("# Changelog\n"))
        self.assertLess(result.index("v0.2.0"), result.index("v0.1.0"))

    def test_update_changelog_creates_file_content(self):
        result = update_changelog("", "## [v0.1.0] - 2026-01-01\n\n- first\n")
        self.assertTrue(result.startswith("# Changelog"))

    def test_update_changelog_without_title(self):
        result = update_changelog("## [v0.1.0]\n\n- old\n", "## [v0.2.0]\n\n- new\n")
        self.assertTrue(result.startswith("## [v0.2.0]"))


if __name__ == "__main__":
    unittest.main()
