"""Small Kotlin helpers of the UI test rules, on the cleaned text of checks/structure/scan.py (comments and the inside of strings are
spaces, offsets and lines are those of the original): arguments, string literals and the members of a class."""

import re
from dataclasses import dataclass

from .. import scan as k

LITERAL = re.compile(r'"((?:[^"\\$]|\\.)*)"')
CONSTANT = re.compile(r"[A-Z][A-Za-z0-9_]*(?:\.[A-Za-z_]\w*)*")
TEMPLATE_PART = re.compile(r"\$\{[^}]*\}|\$\w+")
NAMED_ARGUMENT = re.compile(r"^\w+\s*=(?!=)\s*")


def split_args(clean, a, b):
    """The (start, end) of every argument of the call whose parentheses hold clean[a:b], split at the commas of its own level."""
    spans, depth, start = [], 0, a
    for i in range(a, b):
        c = clean[i]
        if c in k.OPENERS:
            depth += 1
        elif c in k.CLOSERS:
            depth -= 1
        elif c == "," and depth == 0:
            spans.append((start, i))
            start = i + 1
    if clean[start:b].strip():
        spans.append((start, b))
    return spans


def argument_text(raw, span):
    """The text of an argument without its name (`title = "x"` is `"x"`), stripped."""
    return NAMED_ARGUMENT.sub("", raw[span[0]:span[1]].strip())


def literal(text):
    """The text of a plain string literal (no template), or None."""
    m = LITERAL.fullmatch(text.strip())
    return m.group(1) if m else None


def is_constant(text):
    return CONSTANT.fullmatch(text.strip()) is not None


def placeholders_as_words(text):
    """[text] of a description template with each `$name` replaced by a word, so that its length and capitals can be judged."""
    return TEMPLATE_PART.sub("A", text)


@dataclass
class Member:
    kind: str  # fun, val, var, class, object...
    name: str
    annotations: list
    start: int  # the first annotation, or the keyword
    keyword: int
    end: int
    line: int  # of the keyword
    first_line: int  # of the first annotation
    body: tuple = None  # (start, end) of what the function does: the lambda of `= ui.scenario { }`, or the block

    def has(self, annotation):
        return annotation in self.annotations


FUN_NAME = re.compile(r"fun\s+(?:<[^>]*>\s*)?(?:[\w<>?,. ]+\.)?(\w+)\s*\(")
OTHER_NAME = re.compile(r"(?:val|var|class|object|interface|typealias)\s+(\w+)")


def type_body(clean, flat, d):
    """(start, end) of the text between the braces of the class or object [d], or None."""
    i = flat.find("{", d.keyword, d.end)
    return None if i < 0 else (i + 1, k.balanced(clean, i))


def function_body(clean, m_kw, end):
    """(start, end) of what the function at [m_kw] does: the lambda after `scenario`, the block, or the expression."""
    paren = clean.find("(", m_kw, end)
    if paren < 0:
        return None
    rest_start = k.balanced(clean, paren) + 1
    m = re.compile(r"\s*(?::[^={]*?)?\s*(=|\{)").match(clean, rest_start, end)
    if not m:
        return None
    if m.group(1) == "{":
        return m.end(), k.balanced(clean, m.end() - 1)
    expression = (m.end(), end)
    s = re.compile(r"\bscenario\s*\{").search(clean, *expression)
    return (s.end(), k.balanced(clean, s.end() - 1)) if s else expression


def members(clean, span):
    """The members at the top level of the body [span] of a class or object."""
    a, b = span
    sub = k.skeleton(clean[a:b])
    found = list(k.DECLARATION.finditer(sub))
    out = []
    for i, m in enumerate(found):
        keyword = a + m.start("kw")
        end = a + (found[i + 1].start() if i + 1 < len(found) else len(sub))
        start = a + m.start("ann") if m.group("ann") else keyword
        text = clean[keyword:end]
        kind = m.group("kw")
        named = (FUN_NAME if kind == "fun" else OTHER_NAME).match(text)
        out.append(Member(
            kind=kind,
            name=named.group(1) if named else "",
            annotations=[x.split(":")[-1].split(".")[-1] for x in k.ANNOTATION.findall(clean[a + m.start("ann"):a + m.end("ann")])],
            start=start, keyword=keyword, end=end,
            line=k.line_of(clean, keyword), first_line=k.line_of(clean, start),
            body=function_body(clean, keyword, end) if kind == "fun" else None,
        ))
    return out
