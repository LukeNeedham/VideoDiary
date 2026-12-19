#!/usr/bin/env python3
"""Claude Code hook (PreToolUse on `git push`, and Stop): a PR branch needs a valid PRs/<branch>/pr.json (checks/pr_json.py).

A thin Claude Code hook: it reads the event from stdin and asks the checks of checks/ (the same code CI runs), which sit next to hooks/ in
LukeNeedham/ci-workflows and in `.claude/` of an app. Exit code 2 blocks and shows stderr to Claude. Anything unexpected lets it through.
"""

import json
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # no __pycache__ in the app: git would show it as an untracked file
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import subprocess

from checks import pr_json


def main():
    try:
        event = json.load(sys.stdin)
        message = pr_json.check(event, os.environ.get("CLAUDE_PROJECT_DIR") or event.get("cwd") or ".")
    except (ValueError, OSError, subprocess.SubprocessError):
        return 0
    if message:
        print(message, file=sys.stderr)
    return 2 if message else 0

if __name__ == "__main__":
    sys.exit(main())
