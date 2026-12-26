"""UIT-1 (names and files), UIT-19 (unique, short test names)."""

import re
from collections import defaultdict

from . import limits as n

ROUTINE_NAME = re.compile(r"[A-Z]\w*FlowRoutines")
TAGS_NAME = re.compile(r"[A-Z]\w*(?:Page|Sheet)Tags")
FLOW_NAME = re.compile(r"[A-Z]\w*FlowTest")


def in_package(package, suffix):
    return package == suffix or package.endswith("." + suffix)


def one_declaration(app, c, what):
    """UIT-1: the file of [c] is named after it and declares nothing else (a private helper is fine)."""
    f, d = c.f, c.decl
    others = [x for x in f.decls if x is not d and not x.is_private]
    if f.stem != d.name:
        app.report(f, d.keyword, "UIT-1", f"`{d.name}` is {what}: its file is named `{d.name}.kt`, not `{f.stem}.kt`", d.first_line)
    elif others:
        app.report(f, others[0].keyword, "UIT-1", f"`{f.stem}.kt` holds `{d.name}` and also `{others[0].name}`: one declaration per file", others[0].first_line)


def check_flow_tests(app):
    for c in app.flow_classes:
        d = c.decl
        if not FLOW_NAME.fullmatch(d.name):
            app.report(c.f, d.keyword, "UIT-1", f"`{d.name}` holds UI tests: a flow test is named `XFlowTest` (`FavouritesFlowTest`)", d.first_line)
        if not in_package(c.f.package, "uitest.flows"):
            app.report(c.f, d.keyword, "UIT-1", f"`{d.name}` is in `{c.f.package}`: a flow test is in the package `<app package>.uitest.flows`", d.first_line)
        one_declaration(app, c, "a flow test")


def check_routines(app):
    for c in app.routine_objects:
        d = c.decl
        if not ROUTINE_NAME.fullmatch(d.name):
            app.report(c.f, d.keyword, "UIT-1", f"`{d.name}` holds routines: the object is named `XFlowRoutines` (`FavouritesFlowRoutines`)", d.first_line)
        if not in_package(c.f.package, "uitest.routines"):
            app.report(c.f, d.keyword, "UIT-1", f"`{d.name}` is in `{c.f.package}`: routines are in the package `<app package>.uitest.routines`", d.first_line)
        one_declaration(app, c, "a routines object")


def check_tags(app):
    for c in app.tag_objects:
        d = c.decl
        if not TAGS_NAME.fullmatch(d.name):
            app.report(c.f, d.keyword, "UIT-1", f"`{d.name}` is a TagGroup: it is named `XPageTags` or `XSheetTags`, after its page or sheet", d.first_line)
        one_declaration(app, c, "a tags object")


def check_items(ctx, app):
    for c in app.items_objects:
        d = c.decl
        x = re.match(r"(.+?)(?:Page|Sheet)Items$", d.name).group(1)
        kind = "Page" if d.name.endswith("PageItems") else "Sheet"
        pairs = ctx.by_role["Page"] if kind == "Page" else ctx.sheets["Sheet"]
        if d.supertypes.strip():
            app.report(c.f, d.keyword, "UIT-1", f"`{d.name}` is a plain object: it extends nothing (`object {d.name} {{ val x = {x}{kind}Tags.card(\"id\", label = \"Name\") }}`)", d.first_line)
        if not any(key[1] == x for key in pairs):
            app.report(c.f, d.keyword, "UIT-1", f"`{d.name}` has no `{x}{kind}` in the app: the items are those of a page or a sheet", d.first_line)
        one_declaration(app, c, "an items object")


def check_test_names(app):
    seen = defaultdict(list)
    for t in app.tests:
        seen[t.member.name].append(t)
    for name, tests in seen.items():
        for t in tests:
            if len(name) > n.MAX_TEST_NAME:
                app.report(t.cls.f, t.member.keyword, "UIT-19", f"`{name}` has {len(name)} characters: a test name is at most {n.MAX_TEST_NAME}", t.member.first_line)
            if len(tests) > 1:
                where = ", ".join(sorted(f"{o.cls.name}" for o in tests if o is not t))
                app.report(t.cls.f, t.member.keyword, "UIT-19", f"`{name}` is also a test of {where}: test names are unique in the app (the log of a test is named after it)", t.member.first_line)


def check(ctx, app):
    check_flow_tests(app)
    check_routines(app)
    check_tags(app)
    check_items(ctx, app)
    check_test_names(app)
