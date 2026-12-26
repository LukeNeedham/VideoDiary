"""The structure rules of the Kotlin code of an app: pages, ViewModels, UiStates, bottom sheets, previews, top-level functions and the
screenshot package (docs/conventions-check.md). `check(root, only=None)` is what checks/conventions.py calls, so that the CI job and the
Claude Code hook run them together with the Koin, naming, clock and preview rules."""

from pathlib import Path

from .model import Context, all_rules, lint, run

__all__ = ["Context", "all_rules", "check", "lint", "run"]


def check(root, only=None, changed_files=None):
    """The violations of the structure rules in the app at [root], as `Violation`s of this package (relative paths). With [only], a
    file of the app: the whole app is read, as the rules pair files, but only the violations in that file are returned. With
    [changed_files], the paths of the files the PR changes, the rules that need them (UIT-21) run too."""
    ctx = Context(root)
    ctx.changed_files = list(changed_files) if changed_files else None
    violations = run(ctx)
    if only:
        relative = Path(only).resolve().relative_to(Path(root).resolve()).as_posix()
        violations = [v for v in violations if v.path == relative]
    return violations
