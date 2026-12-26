"""UIT-16 (reusable routines) and UIT-22 (`system` only in a scenario)."""

import re

from . import limits as n

ROUTINE_OBJECT = re.compile(r"[A-Z]\w*FlowRoutines")


def reference(f, call):
    """(object, name) of the argument of `perform(XFlowRoutines.flagList)`, the object '' for a bare name."""
    parts = re.findall(r"\w+", f.clean[call.args[0]:call.args[1]])
    return (parts[-2] if len(parts) > 1 else "", parts[-1]) if parts else ("", "")


def children(app, block):
    found = []
    for call in block.body.calls:
        if call.name != "perform":
            continue
        owner, name = reference(block.f, call)
        matches = [b for b in app.routine_blocks if b.name == name and (not owner or b.key[0] == owner)]
        found += matches[:1]
    return found


def depth(app, block, path=()):
    if block in path:
        return n.MAX_ROUTINE_DEPTH + 1  # a cycle never ends
    return 1 + max((depth(app, child, path + (block,)) for child in children(app, block)), default=0)


def check_blocks(app):
    for b in app.routine_blocks:
        name = b.container.name if b.container else None
        if not (name and ROUTINE_OBJECT.fullmatch(name)):
            app.report(b.f, b.offset, "UIT-16", "`Routine { }` is written in an `object XFlowRoutines` (`FavouritesFlowRoutines`) in `uitest.routines`, so that a step is found in one place")
        for d in b.body.demos:
            app.report(b.f, d.offset, "UIT-16", "A `demo` in `Routine`: the routine is part of whatever calls them, a demo is written in the scenario")
        if len(b.body.calls) > n.MAX_ROUTINE_ACTIONS:
            app.report(b.f, b.offset, "UIT-16", f"`{b.name}` has {len(b.body.calls)} actions: a routine is at most {n.MAX_ROUTINE_ACTIONS}")
        if depth(app, b) > n.MAX_ROUTINE_DEPTH:
            app.report(b.f, b.offset, "UIT-16", f"`{b.name}` nests `perform(...)` more than {n.MAX_ROUTINE_DEPTH} deep: flatten them")
        for offset, call in b.body.systems:
            app.report(b.f, offset, "UIT-22", f"`system.{call}` in `Routine`: the state of the emulator is set in the scenario, where the video shows it")


def check_demos(app):
    for t in app.tests:
        for d in (t.body.demos if t.body else []):
            for offset, call in t.body.systems:
                if d.span[0] <= offset < d.span[1]:
                    app.report(t.cls.f, offset, "UIT-22", f"`system.{call}` inside a `demo`: a system change is made before or after it, never in the clip", t.member.first_line)


def check(ctx, app):
    check_blocks(app)
    check_demos(app)
