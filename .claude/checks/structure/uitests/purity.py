"""The tests are only DSL calls: UIT-3 (no raw test APIs or control flow), UIT-9 (no JUnit tricks), UIT-10 (no threads, short timeouts),
UIT-11 (no clock, no randomness), UIT-13 (only StaticTags), UIT-15 (ExternalTags needs a reason). Read from the text of the files that
hold flow tests or routines."""

import re

from .. import scan as k
from . import kotlin as kt
from . import limits as n

FORBIDDEN_IMPORT = re.compile(r"^(androidx\.compose\.ui\.test|androidx\.test\.espresso|androidx\.test\.uiautomator)\b")
RAW = [
    (re.compile(r"\bThread\s*\.\s*sleep\b|(?<![\w.])delay\s*\(|\bSystemClock\s*\.\s*sleep\b"), "waits by itself"),
    (re.compile(r"\brunBlocking\b|\brunTest\b|\brunComposeUiTest\b"), "starts its own coroutine run"),
    (re.compile(r"\bUiDevice\b|\bexecuteShellCommand\b|\bRuntime\s*\.\s*getRuntime\b|\bProcessBuilder\b|\bSettings\s*\.\s*(?:Global|System|Secure)\b|\bInstrumentationRegistry\b"), "uses the device directly"),
]
CONTROL_FLOW = re.compile(r"(?<![\w.])(for|while|if|when|repeat|else)\b")
JUNIT = [
    (re.compile(r"@Ignore\b|\bimport\s+org\.junit\.Ignore\b"), "@Ignore: a test that does not run is deleted"),
    (re.compile(r"\bassume\w*\s*\(|\bAssume\b"), "assume...: a test that skips itself is deleted"),
    (re.compile(r"@Test\s*\(\s*expected\b"), "@Test(expected = ...): a test expects no exception"),
    (re.compile(r"@FixMethodOrder\b"), "@FixMethodOrder: the tests do not depend on each other"),
    (re.compile(r"@BeforeClass\b|@Before\b"), "@Before: the setup is the rule's and `XFlowRoutines`"),
]
THREADS = re.compile(
    r"\bThread\b(?!\s*\.\s*sleep)|(?<![\w.])thread\s*\{|(?<![\w.])(?:launch|async)\s*[{(]|\bwithContext\b|\bExecutor\w*|\bHandler\b|\bTimer\b|"
    r"\bwaitForIdle\b|\bwaitUntil\b|\bsuspend\b|\bCountDownLatch\b"
)
TIMEOUT = re.compile(r"\btimeout\s*=\s*(\d[\d_]*(?:\.\d+)?)\s*\.\s*(nanoseconds|microseconds|milliseconds|seconds|minutes|hours|days)\b")
SECONDS = {"nanoseconds": 1e-9, "microseconds": 1e-6, "milliseconds": 1e-3, "seconds": 1, "minutes": 60, "hours": 3600, "days": 86400}
CLOCK = re.compile(
    r"\bSystem\s*\.\s*(?:currentTimeMillis|nanoTime)\b|\bClock\s*\.\s*System\b|\b(?:LocalDate|LocalDateTime|LocalTime|Instant|ZonedDateTime)\s*\.\s*now\b|"
    r"\bRandom\b|\brandomUUID\b|\bMath\s*\.\s*random\b|\.\s*shuffled\b|(?<![\w.])Date\s*\(\s*\)|\bCalendar\s*\.\s*getInstance\b|\bTimeSource\b"
)
RAW_MATCHER = re.compile(
    r"\bonNode\w*\b|\bonAllNodes\w*\b|\bhasTestTag\b|\bhasText\b|\bhasContentDescription\b|\bonRoot\b|\bBy\s*\.\s*\w+|\bsemantics\b"
)
STRING_TAG = re.compile(r"(?<![\w.])(?:tap|longPress|typeText|clearText|scrollTo|swipe|see|seeNot)\s*\(\s*(?:\w+\s*=\s*)?\"|\b(?:inside|item|tag)\s*=\s*\"")
TAG_ARGUMENT = re.compile(r"[A-Z]\w*(?:Tags|Items)\s*\.\s*\w+|ExternalTags\s*\.[\s\S]*")
TAG_ACTIONS = {"tap", "longPress", "typeText", "clearText", "scrollTo", "swipe", "see", "seeNot"}
EXTERNAL = re.compile(r"\bExternalTags\b")


def on_import_line(f, offset):
    line_start = f.clean.rfind("\n", 0, offset) + 1
    return f.clean.startswith("import ", line_start) or f.clean[line_start:offset].strip().startswith("import ")


def scan(app, f, pattern, rule, message, start=0, end=None, anchor=None):
    for m in pattern.finditer(f.clean, start, end if end is not None else len(f.clean)):
        if f.in_comment(m.start()) or on_import_line(f, m.start()):
            continue
        app.report(f, m.start(), rule, message(m), anchor)


def bodies_of(app, f):
    """The spans of the scenarios and Routine blocks of [f]."""
    spans = [t.body.span for t in app.tests if t.cls.f is f and t.body]
    return spans + [b.span for b in app.routine_blocks if b.f is f]


def check_imports(app, f):
    for line, name in f.imports:
        if FORBIDDEN_IMPORT.match(name):
            offset = max(0, f.clean.find("import " + name))
            app.report(f, offset, "UIT-3", f"`import {name}`: a test only calls the DSL (`tap`, `see`, ...); a raw Compose, Espresso or UiAutomator call is added to the DSL of `common-uitest` instead", anchor=line)


def check_file(app, f):
    check_imports(app, f)
    for pattern, what in RAW:
        scan(app, f, pattern, "UIT-3", lambda m, what=what: f"`{m.group().strip()}` {what}: the DSL waits and acts for the test")
    for span in bodies_of(app, f):
        scan(app, f, CONTROL_FLOW, "UIT-3", lambda m: f"`{m.group(1)}` in a scenario: a test is a straight line of actions, a test for each case", *span)
    for pattern, what in JUNIT:
        scan(app, f, pattern, "UIT-9", lambda m, what=what: f"{what}")
    scan(app, f, THREADS, "UIT-10", lambda m: f"`{m.group().strip()}`: a test has no threads and waits for nothing itself; every action waits for its node up to its timeout")
    for m in TIMEOUT.finditer(f.clean):
        seconds = float(m.group(1).replace("_", "")) * SECONDS[m.group(2)]
        if seconds > n.MAX_TIMEOUT_SECONDS:
            app.report(f, m.start(), "UIT-10", f"A timeout of {m.group(1)} {m.group(2)}: at most {n.MAX_TIMEOUT_SECONDS} seconds (a test that waits longer is broken, not slow)")
    scan(app, f, CLOCK, "UIT-11", lambda m: f"`{m.group().strip()}`: a test that reads the clock or is random is not repeatable (the demo video is different every run)")
    scan(app, f, RAW_MATCHER, "UIT-13", lambda m: f"`{m.group().strip()}`: a test finds things with `StaticTag`s only (`tap(HomePageTags.search)`), never with a matcher")
    scan(app, f, STRING_TAG, "UIT-13", lambda m: "A string where a `StaticTag` is expected: tests use the tags of the page (`HomePageTags.search`)")
    scan(app, f, EXTERNAL, "UIT-15", lambda m: "`ExternalTags` reaches screens that have no tag: say why with `// lint:ignore UIT-15: reason` on the line above")


def check_tag_arguments(app):
    """UIT-13: what a test acts on is a member of an `XPageTags` or an `XPageItems`, never a local, a call or a DynamicTag."""
    for f, body in [(t.cls.f, t.body) for t in app.tests if t.body] + [(b.f, b.body) for b in app.routine_blocks]:
        for call in body.calls:
            spans = call.arguments(f) if call.name in TAG_ACTIONS else []
            if not spans:
                continue
            text = kt.argument_text(f.raw, spans[0])
            if text.startswith('"'):
                continue  # a string: found above
            if not TAG_ARGUMENT.fullmatch(text):
                app.report(f, call.offset, "UIT-13", f"`{call.name}({text}...)`: a test acts on a `StaticTag` that is a member of an `XPageTags` or an `XPageItems` (a dynamic tag is made once, in the `XPageItems` object)")


def check(ctx, app):
    for f in app.dsl_files:
        check_file(app, f)
    check_tag_arguments(app)
