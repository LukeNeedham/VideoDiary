"""Which structure rules fail a PR, and which only warn.

Every rule of checks/structure/ is a warning unless it is in [ERRORS]: a warning is shown on the PR as an annotation (and to Claude when
it edits the file) but does not fail the `conventions` job. A rule is added to [ERRORS] once every app that follows the standard is clean
of it, so that turning it on breaks no app. Rules of checks/conventions.py itself (Koin, naming, clocks, previews) are always errors."""

ERRORS = frozenset()


def severity(rule):
    return "error" if rule in ERRORS else "warning"
