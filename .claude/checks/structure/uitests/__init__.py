"""UIT-1..22: the rules of the UI tests of an app (the emulator tests that CI records as demo videos, docs/ui-tests.md). They are inert
unless the app has UI tests (a Kotlin file of an instrumented source set that uses `UiTestRule`) or tags objects (`TagGroup`), so an
app without them is never touched. UIT-7 and UIT-20 are the rules of `demos` in pr.json (checks/pr_json.py), UIT-21 needs the files
of the PR (`ctx.changed_files`, set by the caller; without it the rule does not run)."""

from . import changed, demos, dynamic, flow_class, names, purity, routine_rules, tags_rules, text_rules
from .app import app_of
from .rules import ERROR_RULES, RULES, WARNINGS

__all__ = ["ERROR_RULES", "RULES", "WARNINGS", "check"]

MODULES = [names, flow_class, demos, purity, tags_rules, routine_rules, text_rules, dynamic]


def check(ctx):
    app = app_of(ctx)
    if not app.active:
        return
    for module in MODULES:
        module.check(ctx, app)
    changed.check(ctx, app, getattr(ctx, "changed_files", None))
