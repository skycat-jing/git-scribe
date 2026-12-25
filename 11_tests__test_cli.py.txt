import os
import subprocess
import sys
import tempfile
import unittest

from git_scribe.cli import main


def git(cwd, *args):
    subprocess.run(["git", "-C", cwd, *args], check=True, capture_output=True)


class CliTests(unittest.TestCase):
    def make_repo(self):
        repo = tempfile.mkdtemp()
        git(repo, "init")
        git(repo, "config", "user.email", "test@example.com")
        git(repo, "config", "user.name", "Test")
        for index, message in enumerate(["feat: first feature", "fix: a bug", "chore: tidy"]):
            with open(os.path.join(repo, f"f{index}.txt"), "w", encoding="utf-8") as handle:
                handle.write("x\n")
            git(repo, "add", ".")
            git(repo, "commit", "-m", message)
        return repo

    def test_release_prints_notes(self):
        repo = self.make_repo()
        import io
        from contextlib import redirect_stdout
        out = io.StringIO()
        with redirect_stdout(out):
            code = main(["release", "--repo", repo, "--tag", "v1.0.0", "--date", "2026-01-01"])
        self.assertEqual(code, 0)
        text = out.getvalue()
        self.assertIn("## [v1.0.0] - 2026-01-01", text)
        self.assertIn("- first feature", text)
        self.assertIn("- a bug", text)

    def test_release_writes_changelog(self):
        repo = self.make_repo()
        path = os.path.join(repo, "CHANGELOG.md")
        code = main(["release", "--repo", repo, "--tag", "v0.1.0", "--date", "2026-01-01", "--write", path])
        self.assertEqual(code, 0)
        with open(path, encoding="utf-8") as handle:
            content = handle.read()
        self.assertIn("v0.1.0", content)
        code = main(["release", "--repo", repo, "--tag", "v0.2.0", "--date", "2026-01-02", "--write", path])
        with open(path, encoding="utf-8") as handle:
            content = handle.read()
        self.assertLess(content.index("v0.2.0"), content.index("v0.1.0"))

    def test_bad_repo_returns_2(self):
        import io
        from contextlib import redirect_stderr
        err = io.StringIO()
        with redirect_stderr(err):
            code = main(["release", "--repo", "/nonexistent/repo", "--tag", "v1"])
        self.assertEqual(code, 2)
        self.assertIn("git-scribe:", err.getvalue())


if __name__ == "__main__":
    unittest.main()
