"""Exercise the public install entry point with an isolated home and Git remote."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SOURCE = Path(__file__).resolve().parents[1] / "install.py"
URL = "https://github.com/kshaham/improve-skill.git"


class InstallTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        self.home = root / "new user"
        self.home.mkdir()
        self.remote = root / "upstream"
        self.env = {
            **os.environ, "HOME": str(self.home), "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": str(root / "gitconfig"),
            "CLAUDE_CONFIG_DIR": "", "CODEX_HOME": "",
        }
        self.git("init", "-q", "-b", "main", str(self.remote))
        self.git("config", "--global", "url." + self.remote.as_uri() + ".insteadOf", URL)
        self.commit_skill("first")

    def git(self, *args):
        subprocess.run(["git", *args], env=self.env, check=True, capture_output=True)

    def commit_skill(self, content):
        (self.remote / "SKILL.md").write_text(content)
        self.git("-C", str(self.remote), "add", "SKILL.md")
        self.git("-C", str(self.remote), "-c", "user.name=Test", "-c", "user.email=test@example.com",
                 "commit", "-qm", content)

    def install(self, success=True):
        result = subprocess.run([sys.executable, "-"], input=SOURCE.read_text(), text=True,
                                env=self.env, cwd=self.home, capture_output=True)
        self.assertEqual(result.returncode == 0, success, result.stderr)

    def test_install_both_then_update(self):
        self.install()
        self.commit_skill("second")
        self.install()
        for host in (".claude", ".agents"):
            link = self.home / host / "skills/improve"
            self.assertTrue(link.is_symlink())
            self.assertEqual((link / "SKILL.md").read_text(), "second")
        self.install()

    def test_legacy_link_and_custom_claude_config(self):
        legacy = self.home / ".codex/skills/improve"
        legacy.parent.mkdir(parents=True)
        legacy.symlink_to(self.home / "Code/improve-skill")
        self.env["CLAUDE_CONFIG_DIR"] = str(self.home / "claude custom")
        self.install()
        self.assertTrue((legacy / "SKILL.md").is_file())
        self.assertTrue((self.home / "claude custom/skills/improve/SKILL.md").is_file())
        self.assertFalse((self.home / ".agents/skills/improve").exists())

    def test_preserve_existing_skill_and_uncommitted_edits(self):
        existing = self.home / ".agents/skills/improve"
        existing.mkdir(parents=True)
        self.install(success=False)
        self.assertFalse((self.home / "Code").exists())
        existing.rmdir()
        self.install()
        skill = self.home / "Code/improve-skill/SKILL.md"
        skill.write_text("local edits")
        self.commit_skill("new upstream")
        self.install(success=False)
        self.assertEqual(skill.read_text(), "local edits")
