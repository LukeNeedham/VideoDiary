"""What a scenario or a `Routine { }` block does, read from its text: the actions, the `demo { }` blocks and the `system` calls
(the DSL of common-uitest: docs/ui-tests.md)."""

import re
from dataclasses import dataclass, field

from .. import scan as k
from . import kotlin as kt

ACTIONS = ("tap", "longPress", "typeText", "clearText", "scrollTo", "swipe", "goBack", "see", "seeNot", "note", "perform")
CHANGING = frozenset({"tap", "longPress", "typeText", "clearText", "scrollTo", "swipe", "goBack", "perform"})
ACTION = re.compile(r"(?<![\w.])(" + "|".join(ACTIONS) + r")\s*\(")
DEMO = re.compile(r"(?<![\w.])demo\s*\(")
SYSTEM = re.compile(r"(?<![\w.])system\s*\.\s*(\w+)")
BLOCK_OPEN = re.compile(r"\s*\{")


@dataclass
class Call:
    name: str
    offset: int
    args: tuple  # (start, end) between the parentheses

    def arguments(self, f):
        return kt.split_args(f.clean, *self.args)


@dataclass
class Demo:
    offset: int
    args: tuple
    span: tuple  # between the braces
    calls: list = field(default_factory=list)


@dataclass
class Body:
    f: object
    span: tuple
    calls: list
    demos: list
    systems: list  # (offset, name)


def call_at(clean, m):
    open_paren = m.end() - 1
    return Call(m.group(1), m.start(1), (open_paren + 1, k.balanced(clean, open_paren)))


def calls_in(f, a, b):
    return [call_at(f.clean, m) for m in ACTION.finditer(f.clean, a, b)]


def demos_in(f, a, b):
    found = []
    for m in DEMO.finditer(f.clean, a, b):
        open_paren = m.end() - 1
        close = k.balanced(f.clean, open_paren)
        block = BLOCK_OPEN.match(f.clean, close + 1)
        if not block:
            continue
        span = (block.end(), k.balanced(f.clean, block.end() - 1))
        found.append(Demo(m.start(), (open_paren + 1, close), span, calls_in(f, *span)))
    return found


def analyze(f, span):
    a, b = span
    systems = [(m.start(), m.group(1)) for m in SYSTEM.finditer(f.clean, a, b)]
    return Body(f, span, calls_in(f, a, b), demos_in(f, a, b), systems)


def title_of(f, demo):
    """The text of the title argument of [demo] as written, and whether it is a plain literal: (text, literal or None)."""
    spans = kt.split_args(f.clean, *demo.args)
    text = kt.argument_text(f.raw, spans[0]) if spans else ""
    return text, kt.literal(text)
