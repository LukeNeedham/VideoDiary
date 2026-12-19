#!/usr/bin/env python3
"""Claude Code PreToolUse hook: blocks an edit of a source file until the session has read the conventions skill (checks/skill_read.py).

    require_conventions.py --skill lukeneedham-conventions --ext .kt,.kts

A thin Claude Code hook: it reads the event from stdin and asks the checks of checks/ (the same code CI runs), which sit next to hooks/ in
LukeNeedham/ci-workflows and in `.claude/` of an app. Exit code 2 blocks and shows stderr to Claude. Anything unexpected lets it through.
"""

import argparse
import json
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # no __pycache__ in the app: git would show it as an untracked file
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from checks import skill_read


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--skill", required=True)
    parser.add_argument("--ext", required=True)
    args = parser.parse_args()
    try:
        event = json.load(sys.stdin)
    except ValueError:
        return 0
    message = skill_read.check(event, args.skill, tuple(args.ext.split(",")), lambda p: open(p, encoding="utf-8").read().splitlines())
    if message:
        print(message, file=sys.stderr)
    return 2 if message else 0

if __name__ == "__main__":
    sys.exit(main())
