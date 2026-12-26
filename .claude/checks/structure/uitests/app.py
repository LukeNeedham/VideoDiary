"""The UI tests of an app, as the UIT rules see them (docs/ui-tests.md): the flow tests, the `XFlowRoutines` objects and the tags objects found in
the Kotlin files, read once per run. The instrumented source set (`src/androidInstrumentedTest/` or `src/androidTest/` of a module) is read
for these rules only: every other rule skips the tests.

Nothing here is found in an app that has no UI tests, and then no UIT rule has anything to say: a file is a UI test file only if it is in an
instrumented source set and uses `UiTestRule` or the `com.lukeneedham.common.uitest` package, a tags object only if it extends `TagGroup`
and imports `com.lukeneedham.common.uitag`."""

import re
from dataclasses import dataclass, field

from .. import scan as k
from . import dsl
from . import kotlin as kt

INSTRUMENTED_SOURCE_SETS = ("androidInstrumentedTest", "androidTest")
DSL_MARKER = re.compile(r"\bUiTestRule\b|\bcom\.lukeneedham\.common\.uitest\b")
TAGS_IMPORT = re.compile(r"\bcom\.lukeneedham\.common\.uitag\b")
ROUTINE_BLOCK = re.compile(r"(?<![\w.])Routine\s*\{")
TAG_DELEGATE = re.compile(r"\bby\s+tag\b\s*([({])")
ITEMS_NAME = re.compile(r"[A-Z]\w*(?:Page|Sheet)Items")
FLOW_NAME = re.compile(r"[A-Z]\w*FlowTest")


def is_instrumented(rel):
    """Whether the path [rel] (relative to the app) is in an instrumented source set of a module."""
    parts = rel.parts
    if "src" not in parts[:-1]:
        return False
    after = parts[parts.index("src") + 1:]
    return bool(after) and after[0] in INSTRUMENTED_SOURCE_SETS


@dataclass
class UiClass:
    f: object
    decl: object
    span: tuple = None
    members: list = field(default_factory=list)

    @property
    def name(self):
        return self.decl.name


@dataclass
class Test:
    cls: UiClass
    member: object
    body: object  # dsl.Body, or None

    @property
    def id(self):
        return f"{self.cls.f.package}.{self.cls.name}#{self.member.name}"


@dataclass
class RoutineBlock:
    f: object
    offset: int
    span: tuple
    container: object  # the UiClass of the object it is in, or None
    name: str
    body: object

    @property
    def key(self):
        return (self.container.name if self.container else "", self.name)


@dataclass
class TagEntry:
    cls: UiClass
    member: object
    kind: str  # static: tag("..."), dynamic: tag { name -> "..." }
    description: str  # as written (None for a constant or an expression)
    lambda_text: str = ""  # the lambda of a dynamic tag, as written


class UiApp:
    def __init__(self, ctx):
        self.ctx = ctx
        self._flat = {}
        instrumented = [f for f in ctx.all_files if is_instrumented(f.rel)]
        self.ui_files = [f for f in instrumented if DSL_MARKER.search(f.clean)]
        self.has_ui_tests = any("UiTestRule" in f.clean for f in instrumented)
        self.classes = {f.path: [self.type_of(f, d) for d in f.decls if d.is_type] for f in ctx.all_files if is_instrumented(f.rel) or TAGS_IMPORT.search(f.clean)}
        self.tests = [t for f in self.ui_files for c in self.classes[f.path] if c.decl.kind == "class" for t in self.tests_of(c)]
        self.flow_classes = [c for f in self.ui_files for c in self.classes[f.path] if c.decl.kind == "class" and self.is_flow_class(c)]
        self.routine_objects = [c for f in self.ui_files for c in self.classes[f.path] if c.decl.kind == "object" and (c.name.endswith("Routine") or ROUTINE_BLOCK.search(c.decl.text))]
        self.tag_objects = [c for fs in self.classes.values() for c in fs if c.decl.kind == "object" and re.search(r"\bTagGroup\b", c.decl.supertypes)]
        self.tag_like = [c for f in ctx.all_files if TAGS_IMPORT.search(f.clean) for c in self.classes[f.path]
                         if c.decl.kind == "object" and c.name.endswith("Tags")]
        self.items_objects = [c for f in ctx.all_files if is_instrumented(f.rel) for c in self.classes[f.path]
                              if c.decl.kind == "object" and ITEMS_NAME.fullmatch(c.name)]
        self.routine_blocks = [b for f in self.ui_files for b in self.routine_of(f)]
        self.dsl_files = sorted({c.f.path: c.f for c in self.flow_classes + self.routine_objects}.values(), key=lambda f: f.path)
        self.tag_entries = [e for c in self.tag_objects for e in self.entries_of(c)]

    @property
    def active(self):
        return bool(self.ui_files or self.tag_objects)

    def flat(self, f):
        if f.path not in self._flat:
            self._flat[f.path] = k.skeleton(f.clean)
        return self._flat[f.path]

    def type_of(self, f, d):
        span = kt.type_body(f.clean, self.flat(f), d)
        return UiClass(f, d, span, kt.members(f.clean, span) if span else [])

    def is_flow_class(self, c):
        return "UiTestRule" in c.decl.text or any(m.has("Test") for m in c.members)

    def tests_of(self, c):
        return [Test(c, m, dsl.analyze(c.f, m.body) if m.body else None) for m in c.members if m.kind == "fun" and m.has("Test")]

    def routine_of(self, f):
        blocks = []
        for m in ROUTINE_BLOCK.finditer(f.clean):
            open_brace = m.end() - 1
            span = (m.end(), k.balanced(f.clean, open_brace))
            container = next((c for c in self.classes[f.path] if c.span and c.span[0] <= m.start() < c.span[1] and c.decl.kind == "object"), None)
            name = re.search(r"(?:val|var)\s+(\w+)[^=\n]*=\s*$", f.clean[max(0, m.start() - 120):m.start()])
            blocks.append(RoutineBlock(f, m.start(), span, container, name.group(1) if name else "", dsl.analyze(f, span)))
        return blocks

    def entries_of(self, c):
        entries = []
        for m in c.members:
            if m.kind != "val":
                continue
            text = c.f.clean[m.keyword:m.end]
            d = TAG_DELEGATE.search(text)
            if not d:
                continue
            at = m.keyword + d.end() - 1
            if d.group(1) == "(":
                open_paren = c.f.clean.find("(", at, m.end)
                spans = kt.split_args(c.f.clean, open_paren + 1, k.balanced(c.f.clean, open_paren)) if open_paren >= 0 else []
                description = kt.literal(kt.argument_text(c.f.raw, spans[0])) if spans else ""
                lambda_text = ""
            else:
                brace = c.f.clean.find("{", at, m.end)
                lambda_text = c.f.raw[brace:k.balanced(c.f.clean, brace) + 1] if brace >= 0 else ""
                found = re.search(r'"((?:[^"\\]|\\.)*)"', lambda_text)
                description = found.group(1) if found else None
            entries.append(TagEntry(c, m, "static" if d.group(1) == "(" else "dynamic", description, lambda_text if d.group(1) == "{" else ""))
        return entries

    def anchor(self, f, offset):
        """The first line a `lint:ignore` may sit above for something at [offset] of [f]: its member, else its declaration."""
        for c in self.classes.get(f.path, []):
            for m in c.members:
                if m.start <= offset < m.end:
                    return m.first_line
        d = f.decl_at(offset)
        return d.first_line if d else k.line_of(f.clean, offset)

    def report(self, f, offset, rule, message, anchor=None):
        self.ctx.add(f, k.line_of(f.clean, offset), rule, message, anchor if anchor is not None else self.anchor(f, offset))


def app_of(ctx):
    if getattr(ctx, "_ui_app", None) is None:
        ctx._ui_app = UiApp(ctx)
    return ctx._ui_app
