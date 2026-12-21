#!/usr/bin/env python3
"""Claude Code PreToolUse hook: refuses edits of files that CI generates or syncs, and of a PR description (checks/generated.py).

A thin Claude Code hook: it reads the event from stdin and asks the checks of checks/ (the same code CI runs), which sit next to hooks/ in
LukeNeedham/ci-workflows and in `.claude/` of an app. Exit code 2 blocks and shows stderr to Claude. Anything unexpected lets it through.
`--hand-written-readme` (a web toy) leaves README.md alone, as nothing generates it there.
"""

import json
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # no __pycache__ in the app: git would show it as an untracked file
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from checks import generated


def main():
    try:
        message = generated.blocked(json.load(sys.stdin), os.environ.get("CLAUDE_PROJECT_DIR", ""), readme_generated="--hand-written-readme" not in sys.argv)
    except ValueError:
        return 0
    if message:
        print(message, file=sys.stderr)
    return 2 if message else 0

if __name__ == "__main__":
    sys.exit(main())
