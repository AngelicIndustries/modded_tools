import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "bin" / "transform_readme.py"


def git(cwd: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True)


class TransformReadmeTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.repo = Path(temporary.name)
        git(self.repo, "init", "-q", "-b", "master")
        git(self.repo, "config", "user.email", "test@example.com")
        git(self.repo, "config", "user.name", "test")
        (self.repo / "README.md").write_text("![logo](images/logo.png)\n")
        git(self.repo, "add", "README.md")
        git(self.repo, "commit", "-q", "-m", "readme")
        git(self.repo, "remote", "add", "origin", "git@github.com:Owner/Repo.git")
        git(self.repo, "update-ref", "refs/remotes/origin/master", "HEAD")
        git(self.repo, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/master")

    def transform(self) -> str:
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "README.md"],
            cwd=self.repo,
            check=True,
            capture_output=True,
            text=True,
        )
        return result.stdout

    def test_images_use_the_remote_default_branch_from_a_feature_branch(self) -> None:
        git(self.repo, "checkout", "-q", "-b", "local-feature")

        output = self.transform()

        self.assertIn("https://raw.githubusercontent.com/Owner/Repo/master/images/logo.png", output)
        self.assertNotIn("local-feature", output)


if __name__ == "__main__":
    unittest.main()
