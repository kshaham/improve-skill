"""Install /improve for Claude Code and Codex using Python 3.9+ and Git."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile


REPO = "https://github.com/kshaham/improve-skill.git"


def git(checkout, *args):
    return subprocess.check_output(
        ["git", "-C", str(checkout), *args], text=True
    ).strip()


def install():
    if sys.version_info < (3, 9):
        raise ValueError("Install Python 3.9 or later and run the command again.")
    home = Path.home()
    checkout = home / "Code" / "improve-skill"
    claude = Path(os.environ.get("CLAUDE_CONFIG_DIR") or home / ".claude") / "skills/improve"
    codex = home / ".agents/skills/improve"
    legacy = Path(os.environ.get("CODEX_HOME") or home / ".codex") / "skills/improve"
    if legacy.exists() or legacy.is_symlink():
        if (codex.exists() or codex.is_symlink()) and codex.resolve() != legacy.resolve():
            raise ValueError(f"Found two Codex copies. Choose which to keep: {codex} and {legacy}")
        codex = legacy

    destinations = list(dict.fromkeys([claude, codex]))
    for path in destinations:
        if (path.exists() or path.is_symlink()) and path.resolve() != checkout.resolve():
            raise ValueError(f"Existing installation at {path}. Move it aside or update it manually.")

    if checkout.exists() or checkout.is_symlink():
        origin = git(checkout, "config", "--get", "remote.origin.url").removesuffix(".git")
        if (origin not in {REPO[:-4], "git@github.com:kshaham/improve-skill"}
                or Path(git(checkout, "rev-parse", "--show-toplevel")).resolve() != checkout.resolve()
                or git(checkout, "branch", "--show-current") != "main"
                or git(checkout, "status", "--porcelain")):
            raise ValueError(f"Expected a clean improve-skill checkout on main at {checkout}.")
        git(checkout, "fetch", "origin", "main")
        git(checkout, "merge-base", "--is-ancestor", "HEAD", "FETCH_HEAD")
        git(checkout, "merge", "--ff-only", "FETCH_HEAD")
    else:
        checkout.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=checkout.parent) as staging:
            clone = Path(staging) / "checkout"
            subprocess.run(["git", "clone", "--branch", "main", REPO, str(clone)], check=True)
            clone.rename(checkout)

    for path in destinations:
        path.parent.mkdir(parents=True, exist_ok=True)
        try:
            path.symlink_to(checkout, target_is_directory=True)
        except FileExistsError:
            if path.resolve() != checkout.resolve():
                raise
    print("Installed /improve. Open a new session in your project and enter:")
    print("  Claude Code: /improve 4h")
    print("  Codex:       $improve 4h")


if __name__ == "__main__":
    try:
        install()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(f"Install stopped: {error}")
