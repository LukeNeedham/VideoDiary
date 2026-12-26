"""The tags objects and the tags in the code of the app: UIT-4 (a TagGroup per page, no literal testTag), UIT-4b (testTag only in a
content file), UIT-6 (descriptions), UIT-14 (every tag is used, a page uses its own)."""

import re
from collections import defaultdict

from ..roles import PAGE, SHEET
from . import limits as n

LITERAL_TAG = re.compile(r"\btestTag\s*\(\s*(?:tag\s*=\s*)?\"")
TEST_TAG_CALL = re.compile(r"\btestTag\s*\(")
TEST_TAG_DEFINITION = re.compile(r"\bfun\s+[\w<>?,. ]*\btestTag\b")
OTHER_TAGS = re.compile(r"\b(\w+(?:Page|Sheet)Tags)\s*\.")
CONTENT_FILE = re.compile(r".+(PageContent|SheetContent)$")
OWN_OF_FILE = re.compile(r"(.+?)(PageContent|Page|SheetContent|Sheet)$")


def page_of_tags(name):
    """(kind, X) of `XPageTags` or `XSheetTags`, or None."""
    for suffix, kind in (("PageTags", PAGE), ("SheetTags", SHEET)):
        if name.endswith(suffix) and len(name) > len(suffix):
            return kind, name[:-len(suffix)]
    return None


def check_groups(ctx, app):
    for c in app.tag_like:
        if not re.search(r"\bTagGroup\b", c.decl.supertypes):
            app.report(c.f, c.decl.keyword, "UIT-4", f"`{c.name}` is named like tags but does not extend `TagGroup`: `object {c.name} : TagGroup()`", c.decl.first_line)
    by_name = defaultdict(list)
    for c in app.tag_objects:
        by_name[c.name].append(c)
        page = page_of_tags(c.name)
        if page is None:
            continue
        kind, x = page
        pairs = ctx.by_role[PAGE] if kind == PAGE else ctx.sheets[SHEET]
        if (c.f.package, x) not in pairs:
            what = f"{x}Page" if kind == PAGE else f"{x}Sheet"
            app.report(c.f, c.decl.keyword, "UIT-4", f"`{c.name}` has no `{what}` in the package `{c.f.package}`: the tags are next to the page they belong to", c.decl.first_line)
    for name, objects in by_name.items():
        for c in objects:
            if len(objects) > 1:
                app.report(c.f, c.decl.keyword, "UIT-4", f"`{name}` is declared in {len(objects)} files: the value of a tag is made from this name, so it is unique in the app", c.decl.first_line)


def check_test_tag_calls(ctx, app):
    if not app.has_ui_tests:
        return  # an app without UI tests keeps its plain testTag("...") strings
    for f in ctx.files:
        for m in LITERAL_TAG.finditer(f.clean):
            if not f.in_comment(m.start()):
                app.report(f, m.start(), "UIT-4", "`testTag(\"...\")` with a string: tests find a composable by a `StaticTag` of its page (`Modifier.testTag(HomePageTags.search)`)")
        if CONTENT_FILE.fullmatch(f.stem):
            continue
        for m in TEST_TAG_CALL.finditer(f.clean):
            line_start = f.clean.rfind("\n", 0, m.start()) + 1
            if TEST_TAG_DEFINITION.search(f.clean[line_start:m.end()]) or LITERAL_TAG.match(f.clean, m.start()) or f.in_comment(m.start()):
                continue
            app.report(f, m.start(), "UIT-4b", f"`{f.stem}.kt` calls `testTag`: only an `XPageContent` or `XSheetContent` tags what it draws, so that a page's tags stay in one place")
            break


def check_descriptions(app):
    seen = defaultdict(dict)
    for e in app.tag_entries:
        c, text = e.cls, e.description
        if text is None:
            continue
        shown = text.strip()
        if not shown:
            app.report(c.f, e.member.keyword, "UIT-6", f"`{e.member.name}` has an empty description: it is the caption of the video", e.member.first_line)
            continue
        if len(shown) > n.MAX_TEXT:
            app.report(c.f, e.member.keyword, "UIT-6", f"The description of `{e.member.name}` has {len(shown)} characters: at most {n.MAX_TEXT}", e.member.first_line)
        if shown in seen[c.name]:
            app.report(c.f, e.member.keyword, "UIT-6", f"`{e.member.name}` has the description \"{shown}\" of `{seen[c.name][shown]}` too: unique in a page, so a caption says what was tapped", e.member.first_line)
        else:
            seen[c.name][shown] = e.member.name


def check_dynamic_parameter(app):
    """UIT-24 (a warning): `tag { name -> "$name row" }` uses `name`, or every tag of the family has the same caption."""
    for e in app.tag_entries:
        if e.kind != "dynamic":
            continue
        m = re.match(r"\{\s*(?:(\w+)\s*(?:,[^>]*)?->)?", e.lambda_text)
        param = m.group(1) if m and m.group(1) else "it"
        body = e.lambda_text[m.end():] if m else e.lambda_text
        if param == "_" or not re.search(rf"\$\{{?\s*{re.escape(param)}\b|(?<![\w\"]){re.escape(param)}\b(?![\w\"])", body):
            app.report(e.cls.f, e.member.keyword, "UIT-24", f"The lambda of `{e.member.name}` does not use its parameter: `tag {{ name -> \"$name row\" }}`, or every tag of the family has the same caption", e.member.first_line)


def check_use(ctx, app):
    mains = [f for f in ctx.files]
    for c in app.tag_objects:
        for e in app.tag_entries:
            if e.cls is not c:
                continue
            use = re.compile(rf"\b{re.escape(c.name)}\s*\.\s*{re.escape(e.member.name)}\b")
            if not any(use.search(f.clean) for f in mains if f is not c.f):
                app.report(c.f, e.member.keyword, "UIT-14", f"`{c.name}.{e.member.name}` is not used by any `testTag(...)` of the app: a tag a page does not carry is a test that cannot pass", e.member.first_line)
    names = {c.name for c in app.tag_objects}
    for f in mains:
        own = OWN_OF_FILE.fullmatch(f.stem)
        if not own:
            continue
        mine = own.group(1) + ("PageTags" if own.group(2).startswith("Page") else "SheetTags")
        for m in OTHER_TAGS.finditer(f.clean):
            if m.group(1) != mine and m.group(1) in names:
                app.report(f, m.start(), "UIT-14", f"`{f.stem}.kt` uses `{m.group(1)}`: a page tags with the tags of its own page (`{mine}`)")


def check(ctx, app):
    check_groups(ctx, app)
    check_test_tag_calls(ctx, app)
    check_descriptions(app)
    check_dynamic_parameter(app)
    check_use(ctx, app)
