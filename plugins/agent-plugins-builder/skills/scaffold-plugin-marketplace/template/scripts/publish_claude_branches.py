#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Push each committed .dist-claude-tracked/<plugin>/ folder to its own branch claude/<plugin>.

The Claude directory scans the whole tree of the submitted branch, so each plugin gets a
branch containing only that plugin, at the root. `git subtree split` is deterministic:
each publication is a fast-forward push. Never commit on claude/* branches by hand.

Part of the agent-plugins-builder template (https://github.com/lbke/agent-plugins-builder).
Self-contained: stdlib only.
"""

import argparse
import subprocess
import sys
from pathlib import Path


def git(*args: str) -> str:
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout.strip()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--remote", default="origin")
    parser.add_argument("--branch", default="main", help="Source branch, which must be checked out.")
    parser.add_argument("--dist-dir", default=".dist-claude-tracked")
    parser.add_argument("--prefix", default="claude/", help="Prefix of the generated branches.")
    args = parser.parse_args()

    if git("branch", "--show-current") != args.branch:
        sys.exit(f"Run from the {args.branch} branch.")
    if git("status", "--porcelain", "--", args.dist_dir):
        sys.exit(f"{args.dist_dir}/ has uncommitted changes: run 'just update-claude-tracked' and commit first.")

    for plugin_dir in sorted(p for p in Path(args.dist_dir).iterdir() if p.is_dir()):
        commit = git("subtree", "split", f"--prefix={plugin_dir.as_posix()}", args.branch)
        branch = f"{args.prefix}{plugin_dir.name}"
        print(f"== {branch} -> {commit}")
        subprocess.run(["git", "push", args.remote, f"{commit}:refs/heads/{branch}"], check=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
