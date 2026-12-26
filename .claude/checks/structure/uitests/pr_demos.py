"""UIT-7 and UIT-20: the `demos` of `PRs/<branch>/pr.json` (checks/pr_json.py): full `package.Class#method` names of tests that exist and
contain a `demo { }`, once each, at most MAX_DEMOS. The names are checked against the instrumented sources of the app when its root is known."""

import re

from . import app as ui_app
from . import dsl
from . import limits as n

NAME = re.compile(r"^[A-Za-z_][\w]*(?:\.[A-Za-z_]\w*)+#[A-Za-z_]\w*$")


def shape_problem(demos):
    """What is wrong with the list [demos] itself (UIT-20, and the shape of UIT-7), or None."""
    if not isinstance(demos, list):
        return "[UIT-7] `demos` is a list of `package.Class#method` strings."
    for entry in demos:
        if not isinstance(entry, str) or not NAME.match(entry):
            return f"[UIT-7] `{entry}` in `demos` is not `package.Class#method` (the full name of a test, `com.x.uitest.flows.FavouritesFlowTest#addFlagToFavourites`)."
    duplicate = next((e for e in demos if demos.count(e) > 1), None)
    if duplicate:
        return f"[UIT-20] `{duplicate}` is in `demos` twice."
    if len(demos) > n.MAX_DEMOS:
        return f"[UIT-20] `demos` has {len(demos)} entries: at most {n.MAX_DEMOS}, so the PR shows what matters."
    return None


def known_tests(root):
    """{`package.Class#method`: whether its body has a `demo(`} for every UI test of the app at [root]."""
    from ..model import Context
    app = ui_app.UiApp(Context(root))
    return {t.id: bool(t.body and dsl.DEMO.search(t.cls.f.clean, *t.body.span)) for t in app.tests if t.cls.f.stem == t.cls.name}


def source_problem(demos, root):
    """What is wrong with the entries of [demos] when looked up in the tests of the app at [root], or None."""
    tests = known_tests(root)
    for entry in demos:
        if entry not in tests:
            return f"[UIT-7] `{entry}` in `demos` is not a `@Test` of this app (the package, the class of its own file and the method must match exactly)."
        if not tests[entry]:
            return f"[UIT-7] `{entry}` in `demos` has no `demo(\"...\") {{ }}`: a test without a demo records no video."
    return None


def problem(demos, root=None):
    wrong = shape_problem(demos)
    if wrong or not root or not demos:
        return wrong
    try:
        return source_problem(demos, root)
    except Exception:  # a file that cannot be read is no reason to refuse the PR file: the conventions job reads it again
        return None
