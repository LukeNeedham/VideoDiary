"""UIT-2 (length), UIT-5 (titles, names), UIT-12 (a demo changes something) of the tests."""

from collections import Counter

from . import dsl
from . import limits as n

END_ACTIONS = ("see", "seeNot")


def body_lines(f, span):
    return sum(1 for line in f.raw[span[0]:span[1]].splitlines() if line.strip())


def check_length(app, t):
    f, m, body = t.cls.f, t.member, t.body
    lines = body_lines(f, body.span)
    if lines > n.MAX_METHOD_LINES:
        app.report(f, m.keyword, "UIT-2", f"`{m.name}` has {lines} lines: a test is at most {n.MAX_METHOD_LINES}; move the setup into `XFlowRoutines` or split the test", m.first_line)
    if len(body.calls) > n.MAX_SCENARIO_ACTIONS:
        app.report(f, m.keyword, "UIT-2", f"`{m.name}` has {len(body.calls)} actions: a scenario is at most {n.MAX_SCENARIO_ACTIONS}", m.first_line)
    for d in body.demos:
        count = len(d.calls)
        if count > n.MAX_DEMO_ACTIONS:
            app.report(f, d.offset, "UIT-2", f"This demo has {count} actions: a demo is at most {n.MAX_DEMO_ACTIONS} (a video that is short is watched)", m.first_line)
        if d.calls and d.calls[-1].name not in END_ACTIONS:
            app.report(f, d.calls[-1].offset, "UIT-2", f"A demo ends with a `see` of what it shows, not with `{d.calls[-1].name}`", m.first_line)


def check_changes(app, t):
    for d in t.body.demos:
        changing = [c for c in d.calls[:-1] if c.name in dsl.CHANGING] if d.calls and d.calls[-1].name in END_ACTIONS else [c for c in d.calls if c.name in dsl.CHANGING]
        if not changing:
            app.report(t.cls.f, d.offset, "UIT-12", "This demo changes nothing (no tap, typeText, scrollTo, swipe, goBack, longPress or clearText besides the final `see`): a video of a screen standing still shows nothing", t.member.first_line)


def check_titles(app, t):
    f = t.cls.f
    titles = []
    for d in t.body.demos:
        text, plain = dsl.title_of(f, d)
        for outer in t.body.demos:
            if outer is not d and outer.span[0] <= d.offset < outer.span[1]:
                app.report(f, d.offset, "UIT-5", "A demo inside a demo: demos follow each other", t.member.first_line)
        if plain is not None and not plain.strip():
            app.report(f, d.offset, "UIT-5", "The title of this demo is empty: it is the caption of the video", t.member.first_line)
        titles.append(plain)
    for title, count in Counter(x for x in titles if x).items():
        if count > 1:
            for d, x in zip(t.body.demos, titles):
                if x == title:
                    app.report(f, d.offset, "UIT-5", f"The demo title \"{title}\" is used twice in `{t.member.name}`: the clip is named after it", t.member.first_line)
    if t.member.name.startswith("test"):
        app.report(f, t.member.keyword, "UIT-5", f"`{t.member.name}` starts with `test`: the name says what the app does (`addFlagToFavourites`)", t.member.first_line)


def check(ctx, app):
    for t in app.tests:
        if t.body is None:
            continue
        check_length(app, t)
        check_changes(app, t)
        check_titles(app, t)
