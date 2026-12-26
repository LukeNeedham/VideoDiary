"""UIT-8 (a warning): a flow test class is one rule and scenarios, nothing else."""

import re

SCENARIO_METHOD = re.compile(r"fun\s+\w+\s*\(\s*\)\s*=\s*ui\s*\.\s*scenario\s*\{")


def is_rule(member):
    return member.kind == "val" and member.has("Rule")


def check_class(app, c):
    f, d = c.f, c.decl
    rules = [m for m in c.members if is_rule(m)]
    if len(rules) != 1 or not re.match(r"val\s+ui\s*=\s*UiTestRule\s*\(", f.clean[rules[0].keyword:rules[0].end]):
        app.report(f, d.keyword, "UIT-8", f"`{d.name}` has exactly one rule: `@get:Rule val ui = UiTestRule(MainActivity::class)`", d.first_line)
    for m in c.members:
        if is_rule(m):
            continue
        if not m.has("Test") or m.kind != "fun":
            app.report(f, m.keyword, "UIT-8", f"`{m.name}` is something of its own in `{d.name}`: a flow test holds its rule and its tests, the setup is `XFlowRoutines`", m.first_line)
        elif not SCENARIO_METHOD.match(f.clean, m.keyword):
            app.report(f, m.keyword, "UIT-8", f"`{m.name}` is written `fun {m.name}() = ui.scenario {{ ... }}`", m.first_line)


def check(ctx, app):
    for c in app.flow_classes:
        check_class(app, c)
