#!/usr/bin/env python3
"""Claude Code PostToolUse hook: checks the Kotlin file just edited with the rules of the CI `conventions` job (checks/conventions.py).

A thin Claude Code hook: it reads the event from stdin and asks the checks of checks/ (the same code CI runs), which sit next to hooks/ in
LukeNeedham/ci-workflows and in `.claude/` of an app. Exit code 2 blocks and shows stderr to Claude. Anything unexpected lets it through.
"""

import json
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # no __pycache__ in the app: git would show it as an untracked file
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from checks import conventions


def main():
    try:
        path = conventions.edited_kotlin_file(json.load(sys.stdin))
        if not path or not Path(path).is_file():
            return 0
        violations = conventions.check(os.environ.get("CLAUDE_PROJECT_DIR") or ".", only=path)
    except ValueError:  # not JSON, or a file outside the project
        return 0
    errors = [v for v in violations if v.is_error]
    warnings = [v for v in violations if not v.is_error]
    for v in errors:
        print(v, file=sys.stderr)
    if errors:
        print("These break the conventions of the app (docs/conventions-check.md): fix them now.", file=sys.stderr)
        return 2
    if warnings:
        # Not a block: Claude is told, and the edit stays
        text = "\n".join(str(v) for v in warnings) + "\nThese are warnings of the conventions of the app (docs/conventions-check.md): they do not fail CI yet, but write new code so that it follows them."
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": text}}))
    return 0

if __name__ == "__main__":
    sys.exit(main())
