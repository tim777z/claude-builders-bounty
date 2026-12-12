"""Regression tests for git worktree/submodule .git file layouts."""

from __future__ import annotations

import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from changelog_skill.git import read_commits_from_repo


class GitWorktreeTests(unittest.TestCase):
    def test_accepts_git_worktree_file(self) -> None:
        # `git worktree` creates a .git *file* pointing at the real gitdir.
        # The adapter must accept this layout (common in isolated CI lanes).
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            (repo / ".git").write_text("gitdir: /tmp/fake-gitdir\n", encoding="utf-8")
            completed = subprocess.CompletedProcess(
                args=[], returncode=0, stdout="a" * 40 + "\tfeat: ok\n", stderr=""
            )
            with patch("changelog_skill.git.subprocess.run", return_value=completed) as run:
                output = read_commits_from_repo(repo)
            self.assertIn("feat: ok", output)
            self.assertFalse(run.call_args.kwargs["shell"])
            argv = run.call_args.args[0]
            self.assertEqual(argv[:3], ["git", "-C", str(repo.resolve())])


if __name__ == "__main__":
    unittest.main()
