"""UIT-17 (the words of the captions) and UIT-18 (nothing secret is typed): what a caption or a title shows is public."""

import re

from .. import scan as k
from . import dsl
from . import kotlin as kt
from . import limits as n

LABEL_CALL = re.compile(r"\b\w+Tags\s*\.\s*\w+\s*\(")
SECRET = re.compile(
    r"ghp_|gho_|github_pat_|\bBearer\b|passw(?:or)?d|passwd|secret|api[_-]?key|\btoken\b|\bsk-[A-Za-z0-9]{10,}|\bAKIA[0-9A-Z]{12,}|"
    r"-----BEGIN|[A-Za-z0-9+/=_-]{24,}",
    re.IGNORECASE,
)


def problems(text, limit):
    """What is wrong with the caption text [text], as short phrases."""
    found = []
    if not text.strip():
        return found
    if not text[0].isupper():
        found.append("starts with a capital")
    if text.rstrip().endswith("."):
        found.append("has no full stop at the end")
    if len(text) > limit:
        found.append(f"is at most {limit} characters, it has {len(text)}")
    if any(not (c.isalnum() or c in " -,()'") for c in text):
        found.append("has only letters, digits, spaces and - , ( ) '")
    return found


def say(app, f, offset, kind, text, found, anchor=None):
    if found:
        app.report(f, offset, "UIT-17", f"The {kind} \"{text}\" must be a caption that " + ", ".join(found), anchor)


def check_literal(app, f, offset, kind, text, limit, anchor=None):
    """A title, label or note [text] as written: a plain literal that reads well, or a constant."""
    plain = kt.literal(text)
    if plain is not None:
        say(app, f, offset, kind, plain, problems(plain, limit), anchor)
    elif text and not kt.is_constant(text):
        app.report(f, offset, "UIT-17", f"The {kind} is `{text}`: a {kind} is a string literal or a constant, never built at run time (a caption is the same every run)", anchor)


def bodies(app):
    for t in app.tests:
        if t.body:
            yield t.cls.f, t.body, t.member.first_line
    for b in app.routine_blocks:
        yield b.f, b.body, None


def check_descriptions(app):
    for e in app.tag_entries:
        if e.description:
            text = kt.placeholders_as_words(e.description)
            say(app, e.cls.f, e.member.keyword, "description", e.description, problems(text, n.MAX_TEXT), e.member.first_line)


def check_captions(app):
    for f, body, anchor in bodies(app):
        for d in body.demos:
            text, _ = dsl.title_of(f, d)
            check_literal(app, f, d.offset, "title", text, n.MAX_TITLE, anchor)
        for call in body.calls:
            spans = call.arguments(f)
            if call.name == "note" and spans:
                check_literal(app, f, call.offset, "note", kt.argument_text(f.raw, spans[0]), n.MAX_TEXT, anchor)
            if call.name == "typeText":
                check_secret(app, f, call, spans, anchor)


def check_labels(app):
    """UIT-17 for the label of every dynamic tag made in an `XPageItems` object."""
    for c in app.items_objects:
        f = c.f
        for m in LABEL_CALL.finditer(f.clean, *(c.span or (0, 0))):
            open_paren = m.end() - 1
            spans = kt.split_args(f.clean, open_paren + 1, k.balanced(f.clean, open_paren))
            if len(spans) > 1:
                check_literal(app, f, m.start(), "label", kt.argument_text(f.raw, spans[1]), n.MAX_TEXT)


def check_secret(app, f, call, spans, anchor):
    for span in spans[1:]:
        text = kt.argument_text(f.raw, span)
        if kt.literal(text) is not None and SECRET.search(text):
            app.report(f, call.offset, "UIT-18", "`typeText` types something that looks like a secret (a token, a password, a long random string): the caption is public and the video shows the screen", anchor)


def check(ctx, app):
    check_descriptions(app)
    check_captions(app)
    check_labels(app)
