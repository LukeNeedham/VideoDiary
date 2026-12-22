"""The one way to silence a violation, for every rule of the conventions check: a comment `// lint:ignore RULE: reason`
(docs/conventions-check.md). RULE is the id of a structure rule (`PAGE-1`) or the name of any other rule (`acronym-naming`); the
reason is required. The comment silences that rule for the violation it sits on or above: from the line above the violation's
anchor (its declaration, or its first annotation, for a rule about a function) down to the line it is reported on. It never silences a
file. A comment that names no rule of the check, or gives no reason, silences nothing and is a violation itself (IGNORE-1)."""

import re

IGNORE = re.compile(r"//\s*lint:ignore\s+([\w-]+)\s*(?::\s*(\S.*))?")
IGNORE_RULE = "IGNORE-1"


def scan(files, rules):
    """The ignores in [files], a list of (path, raw text), for the rule ids in [rules]: ({path: {(rule, line)}}, problems), the
    problems being (path, line, message) of the comments that are malformed (not in a comment, such as in a string, is not one)."""
    from .structure import scan as k  # here and not above: checks/structure/model.py imports this module
    ignores, problems = {}, []
    for path, raw in files:
        spans = k.comment_spans(raw)
        found = ignores.setdefault(path, set())
        for m in IGNORE.finditer(raw):
            if not any(a <= m.start() < b for a, b in spans):
                continue
            line = k.line_of(raw, m.start())
            if m.group(1) not in rules or m.group(1) == IGNORE_RULE:
                problems.append((path, line, f"`{m.group(1)}` is not a rule that can be ignored (docs/conventions-check.md lists them)"))
            elif not m.group(2):
                problems.append((path, line, f"lint:ignore {m.group(1)} gives no reason: `// lint:ignore {m.group(1)}: why`"))
            else:
                found.add((m.group(1), line))
    return ignores, problems


def silenced(ignores, path, rule, anchor, line):
    """Whether a violation of [rule] reported at [line] of [path], whose anchor is [anchor], has a `lint:ignore` for it."""
    found = ignores.get(path, ())
    return any((rule, n) in found for n in range(anchor - 1, line + 1))
