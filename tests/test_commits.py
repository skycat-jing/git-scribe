import unittest

from git_scribe.commits import Commit, group_by_type, parse_commit, parse_messages


class CommitTests(unittest.TestCase):
    def test_parse_simple(self):
        c = parse_commit("feat: add login")
        self.assertEqual(c.type, "feat")
        self.assertEqual(c.summary, "add login")
        self.assertFalse(c.breaking)

    def test_parse_scope_and_breaking(self):
        c = parse_commit("fix(api)!: drop old endpoint")
        self.assertEqual(c.scope, "api")
        self.assertTrue(c.breaking)

    def test_breaking_in_body(self):
        c = parse_commit("feat: new config\n\nBREAKING CHANGE: old key removed")
        self.assertTrue(c.breaking)

    def test_non_conventional_is_ignored(self):
        self.assertIsNone(parse_commit("update readme"))
        self.assertIsNone(parse_commit(""))
        self.assertIsNone(parse_commit("random: not a known type"))

    def test_group_order(self):
        commits = parse_messages(["docs: readme", "feat: a", "fix: b"])
        titles = [t for t, _ in group_by_type(commits)]
        self.assertEqual(titles, ["Features", "Bug Fixes", "Documentation"])

    def test_line_with_scope_and_sha(self):
        c = Commit(type="feat", scope="cli", summary="add flag", breaking=False, sha="abcdef1234567")
        self.assertEqual(c.line(), "- **cli:** add flag (abcdef1)")


if __name__ == "__main__":
    unittest.main()
