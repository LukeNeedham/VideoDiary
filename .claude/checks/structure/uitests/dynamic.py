"""UIT-23: a DynamicTag (`val flagCard by tag { name -> ... }`) is called in the instrumented source set only to make the specific StaticTags of
an `XPageItems` or `XSheetItems` object: `object FlagListPageItems { val franceCard = FlagListPageTags.flagCard("fr", label = "France") }`.
The code of the app calls it for every item at run time (`Modifier.testTag(FlagListPageTags.flagCard(card.id, card.name))`) and is not looked at."""

import re
from collections import defaultdict

from .. import scan as k
from . import app as ui_app
from . import kotlin as kt


def dynamic_names(app):
    return {(e.cls.name, e.member.name) for e in app.tag_entries if e.kind == "dynamic"}


def is_item_initializer(app, f, offset):
    """Whether the call at [offset] of [f] is the initializer of a `val` of an items object."""
    for c in app.items_objects:
        if c.f is f:
            for m in c.members:
                if m.kind == "val" and m.start <= offset < m.end and re.match(r"val\s+\w+\s*(?::[^=]+)?=\s*$", f.clean[m.keyword:offset]):
                    return True
    return False


def check(ctx, app):
    seen = defaultdict(list)
    instrumented = [f for f in ctx.all_files if ui_app.is_instrumented(f.rel)]
    for owner, name in sorted(dynamic_names(app)):
        pattern = re.compile(rf"\b{re.escape(owner)}\s*\.\s*{re.escape(name)}\s*\(")
        for f in instrumented:
            for m in pattern.finditer(f.clean):
                if f.in_comment(m.start()):
                    continue
                if not is_item_initializer(app, f, m.start()):
                    app.report(f, m.start(), "UIT-23", f"`{owner}.{name}(...)` makes a tag where it is used: a dynamic tag is called once, as a `val` of the `XPageItems` object of the page, and the test uses that `val`")
                    continue
                open_paren = m.end() - 1
                spans = kt.split_args(f.clean, open_paren + 1, k.balanced(f.clean, open_paren))
                seen[(owner, name, kt.argument_text(f.raw, spans[0]) if spans else "")].append((f, m.start()))
    for (owner, name, ident), places in seen.items():
        if len(places) > 1:
            for f, offset in places:
                app.report(f, offset, "UIT-23", f"`{owner}.{name}({ident})` is made {len(places)} times in the app: each id is made once, in one `XPageItems` object")
