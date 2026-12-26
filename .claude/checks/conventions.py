#!/usr/bin/env python3
"""The rules that check the Kotlin code of an app against the architecture and naming rules of the docs. Pure functions: `check(root)`
for a whole app, `check(root, only=file)` for one file. The CI job (scripts/check_conventions.py) and the Claude Code hook
(hooks/check_conventions.py) both call them, so the two cannot disagree. The rules, each in docs/conventions-check.md with the docs it comes from:

- koin-required      the app uses Koin and has a `KoinModules.kt` (docs/new-app.md)
- koin-modules-file  `KoinModules.kt` and `KoinQualifier.kt` hold only their object, in a `di` package (docs/app-shell.md)
- module-in-object   a `module { }` is declared in an object of a file in a `di` folder, never at the top level
- koin-wiring-only   a binding calls get(), androidContext(), runtime parameters and named constants and nothing else:
                     no literals, DSL blocks, operators, control flow or chained calls (docs/new-app.md)
- koin-qualifier     a qualifier is a constant of `KoinQualifier`, never a string literal
- koin-start         Koin is started with `KoinModules`
- no-android-view-model  no `AndroidViewModel`
- koin-view-model    a ViewModel is fetched with `koinViewModel()`, never with the androidx `viewModel()`, `ViewModelProvider`,
                     `by viewModels()` or `hiltViewModel()`: those build it with a no-arg constructor and crash on launch
- acronym-naming     an acronym is an ordinary word in a camel case name: `IosSdkManager`, not `iOSSDKManager`
                     (docs/app-conventions.md#naming)
- clock-in-composable   a composable (its lambdas included) reads the clock: `LocalDate.now()`, `Clock.System`,
                     `System.currentTimeMillis()` and the like. The date comes from a ViewModel as a parameter, so that a
                     preview or a screenshot never depends on the day it is rendered on (docs/app-conventions.md#clocks-and-randomness-in-composables)
- unseeded-random-in-preview  a `@Preview` function uses randomness that is not seeded (`Random.nextInt()`,
                     `list.shuffled()`, `UUID.randomUUID()`): a seeded `Random(3)` is fine, as the preview then renders the same every time

- preview-naming    a `@Preview` is `private fun Preview()` (`PreviewEmpty`... for more); in the `screenshot` package `private fun XScreenshot()`
- preview-app-theme  a `@Preview` is wrapped in `AppTheme`, or calls a `private` helper of its file that is
- no-material-theme  `MaterialTheme` is never read: `AppTheme.current`
- preview-import    `@Preview` is imported from `androidx.compose.ui.tooling.preview.Preview`, never the deprecated
                     `org.jetbrains.compose.ui.tooling.preview` (CI's render of the previews does not find those)

Any violation, of these rules and of the structure rules alike, is exempted the same way: `// lint:ignore RULE: reason` on its line or
above it, or above the function for a clock read or a random (checks/ignores.py).
Tests are checked for `no-android-view-model`, `koin-view-model`, `preview-import` and `acronym-naming` only, and the instrumented
source set (`src/androidInstrumentedTest/`, `src/androidTest/`) also for the UI test rules UIT-* (checks/structure/uitests/, docs/ui-tests.md),
which are inert in an app that has no UI tests.
"""

import os
import re
from pathlib import Path

SKIPPED_FOLDERS = {"build", ".gradle", ".git", "node_modules", ".idea", "out"}
DECLARATION_START = re.compile(
    r"^(?:(?:public|private|internal|protected|data|sealed|enum|abstract|open|inline|annotation|expect|actual|suspend|"
    r"operator|lateinit|const|override|fun|val|var|object|class|interface|typealias|companion)\b)")
BINDINGS = {"single", "factory", "scoped", "viewModel", "singleOf", "factoryOf", "scopedOf", "viewModelOf"}
GET_CALLS = {"get", "getOrNull"}
CONTROL_FLOW = re.compile(r"\b(if|else|when|for|while|return|try|catch|throw|object|fun|val|var)\b")
OPERATORS = re.compile(r"&&|\|\||\?:|==|!=|<=|>=|\?\.|!!|[+*/%!]|(?<![-=])-(?!>)")
NUMBER = re.compile(r"(?<![\w.])\d")


class Violation:
    """A violation of a rule. A "warning" is shown but does not fail the check (the new structure rules start as warnings, see
    checks/structure/severity.py); an "error" (the default) fails it."""

    def __init__(self, path, line, rule, message, severity="error", anchor=0):
        self.path, self.line, self.rule, self.message, self.severity = path, line, rule, message, severity
        self.anchor = anchor or line  # the first line a lint:ignore may sit above

    @property
    def is_error(self):
        return self.severity == "error"

    def __repr__(self):
        warning = " warning" if self.severity == "warning" else ""
        return f"{self.path}:{self.line}:{warning} [{self.rule}] {self.message}"


def sanitize(text):
    """[text] with the comments and the contents of the strings and chars replaced by spaces, newlines and quotes kept, so
    that a position and a line number mean the same in both."""
    out, i, n = [], 0, len(text)

    def blank(chunk):
        return "".join(c if c == "\n" else " " for c in chunk)

    while i < n:
        two = text[i:i + 2]
        if two == "//":
            j = text.find("\n", i)
            j = n if j == -1 else j
            out.append(blank(text[i:j]))
            i = j
        elif two == "/*":
            depth, j = 1, i + 2
            while j < n and depth:
                if text.startswith("/*", j):
                    depth, j = depth + 1, j + 2
                elif text.startswith("*/", j):
                    depth, j = depth - 1, j + 2
                else:
                    j += 1
            out.append(blank(text[i:j]))
            i = j
        elif text.startswith('"""', i):
            j = text.find('"""', i + 3)
            j = n if j == -1 else j + 3
            out.append('"' + blank(text[i + 1:j - 1]) + '"')
            i = j
        elif text[i] in "\"'":
            quote, j = text[i], i + 1
            while j < n and text[j] != quote and text[j] != "\n":
                j += 2 if text[j] == "\\" else 1
            j = min(j + 1, n)
            out.append(quote + blank(text[i + 1:j - 1]) + quote)
            i = j
        else:
            out.append(text[i])
            i += 1
    return "".join(out)


def line_of(text, index):
    return text.count("\n", 0, index) + 1


def kotlin_files(root):
    root = Path(root)
    found = []
    for folder, folders, files in os.walk(root):
        folders[:] = [f for f in folders if f not in SKIPPED_FOLDERS]
        found += [Path(folder) / f for f in files if f.endswith(".kt")]
    return sorted(found)


def is_test(path):
    return any(part in {"test", "androidTest"} or part.endswith("Test") for part in path.parts[:-1])


def in_di_folder(path):
    return path.parent.name == "di"


def matching(text, open_index):
    """The index of the bracket that closes the one at [open_index], or -1."""
    pairs = {"{": "}", "(": ")", "[": "]"}
    opener, closer, depth = text[open_index], pairs[text[open_index]], 0
    for i in range(open_index, len(text)):
        if text[i] == opener:
            depth += 1
        elif text[i] == closer:
            depth -= 1
            if depth == 0:
                return i
    return -1


def top_level_declarations(clean):
    """The (line, header) of every declaration at the top level of the sanitized file [clean]."""
    found, depth = [], 0
    for number, line in enumerate(clean.splitlines(), 1):
        stripped = line.strip()
        if depth == 0 and stripped and not stripped.startswith(("package ", "import ")):
            stripped = re.sub(r"^(@[\w.:]+(\([^)]*\))?\s*)+", "", stripped)
            if stripped and DECLARATION_START.match(stripped):
                found.append((number, stripped))
        depth += sum(line.count(c) for c in "{(") - sum(line.count(c) for c in "})")
    return found


def package_of(clean):
    match = re.search(r"^\s*package\s+([\w.]+)", clean, re.M)
    return match.group(1) if match else ""


def file_rules(path, clean):
    """koin-modules-file: `KoinModules.kt` and `KoinQualifier.kt` hold only their object, in a `di` package."""
    found = []
    for name in ("KoinModules", "KoinQualifier"):
        declared = re.search(rf"\bobject\s+{name}\b", clean)
        if path.name == f"{name}.kt":
            declarations = top_level_declarations(clean)
            if len(declarations) != 1 or not re.match(rf"(public\s+)?object\s+{name}\b", declarations[0][1]):
                extra = [d for d in declarations if not re.match(rf"(public\s+)?object\s+{name}\b", d[1])] or declarations
                line = extra[0][0] if extra else 1
                found.append(Violation(path, line, "koin-modules-file",
                                       f"{name}.kt holds the `object {name}` and nothing else: no other top-level declaration "
                                       f"(a qualifier name goes in `object KoinQualifier`, any other object in a file of its own)"))
            if not package_of(clean).endswith(".di"):
                found.append(Violation(path, 1, "koin-modules-file", f"{name} is in the package `<app package>.di`"))
        elif declared:
            found.append(Violation(path, line_of(clean, declared.start()), "koin-modules-file",
                                   f"`object {name}` is the only thing in a file named {name}.kt"))
    wrong = re.search(r"\bobject\s+(KoinModule|KoinQualifiers)\b", clean)
    if wrong:
        right = "KoinModules" if wrong.group(1) == "KoinModule" else "KoinQualifier"
        found.append(Violation(path, line_of(clean, wrong.start()), "koin-modules-file",
                               f"`{wrong.group(1)}` is called `{right}`"))
    return found


def enclosing_headers(clean, index):
    """The text before each `{` that is still open at [index], outermost first."""
    stack = []
    for i in range(index):
        if clean[i] == "{":
            start = max(clean.rfind("\n", 0, i), clean.rfind("{", 0, i), clean.rfind("}", 0, i), clean.rfind(";", 0, i))
            stack.append(clean[start + 1:i])
        elif clean[i] == "}" and stack:
            stack.pop()
    return stack


def module_blocks(clean):
    """(index of the `{`, index of its `}`) of every `module { }` call of the sanitized file."""
    blocks = []
    for match in re.finditer(r"\bmodule\s*\{", clean):
        open_index = match.end() - 1
        close = matching(clean, open_index)
        if close != -1:
            blocks.append((open_index, close))
    return blocks


def statements(body, offset):
    """The (index, text) of each statement of a module body: a binding that may span several lines."""
    found, start, depth = [], None, 0
    index = 0
    for line in body.splitlines(keepends=True):
        stripped = line.strip()
        if start is None and stripped:
            start = offset + index + (len(line) - len(line.lstrip()))
            text = ""
        if start is not None:
            text += line
            depth += sum(line.count(c) for c in "{(") - sum(line.count(c) for c in "})")
            if depth <= 0:
                found.append((start, text.strip()))
                start, depth = None, 0
        index += len(line)
    if start is not None:
        found.append((start, text.strip()))
    return found


def strip_generics(text):
    previous = None
    while previous != text:
        previous = text
        text = re.sub(r"<[^<>]*>", "", text)
    return text


def wiring_problems(statement):
    """What makes a binding [statement] more than wiring, as short phrases."""
    callee = re.match(r"\w+", statement)
    if not callee or callee.group() not in BINDINGS:
        return [f"`{statement.splitlines()[0][:50]}` is not a binding (single, factory, viewModel, singleOf, ...)"]
    text = strip_generics(statement)
    text = re.sub(r"\{\s*\(?[\w\s,:?]*\)?\s*->", "{", text)   # the parameters of a definition: { (id: String) -> ... }
    text = text.replace("->", " ").replace("::", " ")
    problems = []
    if '"' in text or "'" in text:
        problems.append("a literal (a string): a name or a setting belongs in the factory or in `KoinQualifier`")
    if NUMBER.search(text):
        problems.append("a number: a setting belongs in the factory")
    if text.count("{") > 1:
        problems.append("a block inside the binding (a builder or a DSL): move it into a factory the binding calls")
    if CONTROL_FLOW.search(text):
        problems.append("logic (if, when, val, ...): move it into a factory")
    if OPERATORS.search(text):
        problems.append("an operator: move the expression into a factory")
    for i, char in enumerate(text):
        if char == ")" and re.match(r"\s*\.\s*\w", text[i + 1:]):
            opener = text.rfind("(", 0, i)
            depth = 0
            for j in range(i, -1, -1):
                depth += (text[j] == ")") - (text[j] == "(")
                if depth == 0:
                    opener = j
                    break
            name = re.search(r"(\w+)\s*$", text[:opener])
            if not name or name.group(1) not in GET_CALLS:
                problems.append("chained calls (`a(...).b(...)`, or a value read from the context): move the chain into a factory")
                break
    return problems


def koin_rules(path, clean):
    """module-in-object, koin-wiring-only, koin-qualifier and koin-start for one file that is not a test."""
    found = []
    for open_index, close_index in module_blocks(clean):
        line = line_of(clean, open_index)
        if not in_di_folder(path):
            found.append(Violation(path, line, "module-in-object", "a Koin module is declared in the `di` folder, in "
                                   "`KoinModules` or an object that it uses"))
        elif not any(re.search(r"\bobject\b", h) for h in enclosing_headers(clean, open_index)):
            found.append(Violation(path, line, "module-in-object", "a Koin module is declared in an object (`KoinModules`, "
                                   "or a feature object it uses), never at the top level"))
        body = clean[open_index + 1:close_index]
        for index, statement in statements(body, open_index + 1):
            for problem in wiring_problems(statement):
                found.append(Violation(path, line_of(clean, index), "koin-wiring-only", f"a Koin module only wires, but this has {problem}"))
    if path.name != "KoinQualifier.kt":
        for match in re.finditer(r"\bnamed\s*\(\s*\"", clean):
            found.append(Violation(path, line_of(clean, match.start()), "koin-qualifier",
                                   "a qualifier is a constant of `KoinQualifier`, not a string literal"))
    if not in_di_folder(path):
        for match in re.finditer(r"\bmodules\s*\(([^)]*)\)", clean):
            if "KoinModules" not in match.group(1):
                found.append(Violation(path, line_of(clean, match.start()), "koin-start",
                                       "Koin is started with `modules(KoinModules.modules)`"))
    return found


def acronym_problem(name):
    """The word in [name] that is an acronym written in capitals, or None. A run of capitals followed by a lower case
    letter ends with the first letter of the next word, so it is an acronym from three letters (`HTTPClient`); a run of two
    is a one-letter word and a word (`parsesAUri`, `selectedXOffset`). A run at the end or before a digit is an acronym."""
    name = name.strip("_")
    if not name or re.fullmatch(r"[A-Z0-9_]+", name):
        return None
    for match in re.finditer(r"[A-Z]{2,}", name):
        run, after = match.group(), name[match.end():match.end() + 1]
        if after == "" or after.isdigit() or after == "_":
            return run
        if len(run) >= 3:
            return run[:-1]
    return None


def lower_acronyms(name):
    """[name] with its acronyms as ordinary words, as a suggestion."""
    def fix(match):
        run, after = match.group(), name[match.end():match.end() + 1]
        if after and after.islower():
            if len(run) < 3:
                return run
            return run[0] + run[1:-1].lower() + run[-1]
        return run[0] + run[1:].lower()
    return re.sub(r"[A-Z]{2,}", fix, name)


DECLARATIONS = [
    re.compile(r"\b(?:class|object|interface|typealias)\s+(\w+)"),
    re.compile(r"\bfun\s+(?:<[^>]*>\s*)?(?:[\w.<>?,\s]+\.)?(\w+)\s*[(<]"),
    re.compile(r"\b(?:val|var)\s+(?:<[^>]*>\s*)?(?:[\w.<>?]+\.)?(\w+)"),
    re.compile(r"(?<![\w.@:])(\w+)\s*:(?!:)"),
]


def acronym_rule(path, clean):
    """acronym-naming: the names the file declares, and its own file name."""
    found = []
    for part in path.name.removesuffix(".kt").split("."):
        if acronym_problem(part):
            found.append(Violation(path, 1, "acronym-naming", f"file name `{path.name}`: write `{lower_acronyms(part)}` "
                                   "(an acronym is an ordinary word in a camel case name)"))
    seen = set()
    for pattern in DECLARATIONS:
        for match in pattern.finditer(clean):
            name, line = match.group(1), line_of(clean, match.start(1))
            if (name, line) in seen or not acronym_problem(name):
                continue
            before = clean[clean.rfind("\n", 0, match.start()) + 1:match.start()]
            if re.search(r"\boverride\b", before):
                continue
            seen.add((name, line))
            found.append(Violation(path, line, "acronym-naming", f"`{name}`: an acronym is an ordinary word in a camel case "
                                   f"name, e.g. `{lower_acronyms(name)}` (docs/app-conventions.md#naming)"))
    return found


# A function declaration starts with its annotations. `@Composable` in the type of a parameter (`content: @Composable () -> Unit`)
# is followed by `(`, not by `fun`, so it does not match.
MODIFIERS = r"(?:(?:public|private|internal|protected|inline|actual|expect|override|open|suspend)\s+)*"
OTHER_ANNOTATIONS = r"(?:\s*@[\w.:]+(?:\([^)]*\))?)*"
COMPOSABLE_FUN = re.compile(r"@Composable\b" + OTHER_ANNOTATIONS + r"\s*" + MODIFIERS + r"fun\b")
PREVIEW_FUN = re.compile(r"@Preview\w*\b(?:\s*\([^)]*\))?" + OTHER_ANNOTATIONS + r"\s*" + MODIFIERS + r"fun\b")

CLOCK_READ = re.compile(
    r"\b(?:LocalDate|LocalDateTime|LocalTime|Instant|ZonedDateTime|OffsetDateTime|Year|YearMonth|MonthDay)\.now\s*\("
    r"|\bClock\.System\b|\bSystem\.(?:currentTimeMillis|nanoTime)\s*\("
    r"|\bSystemClock\.\w+|\bCalendar\.getInstance\s*\("
    r"|(?<![\w.])(?:java\.util\.)?Date\s*\(\s*\)|\bDate\.now\s*\("
    r"|\bTimeSource\.Monotonic\b|(?<![\w.])currentTimeMillis\s*\("
)
# Randomness that is different on every render. `Random(3)` (a seed) is the way to have some, `Random.nextInt()` is not
UNSEEDED_RANDOM = re.compile(
    r"\bRandom\.\w+|(?<![\w.])Random\s*\(\s*\)|\bjava\.util\.Random\s*\(\s*\)"
    r"|\bMath\.random\s*\(|\bUUID\.randomUUID\s*\(|\bSecureRandom\b|\bThreadLocalRandom\b"
    r"|\.(?:shuffled|shuffle|random|randomOrNull)\s*\(\s*\)"
)


def function_bodies(clean, pattern):
    """The (start, end, declaration) of the body of every function that [pattern] (annotations up to `fun`) finds in the
    sanitized file [clean], `declaration` being where its annotations start: a block body, or an expression body up to the end
    of its line. A function with no body is skipped."""
    bodies = []
    for match in pattern.finditer(clean):
        paren = clean.find("(", match.end())
        close = matching(clean, paren) if paren != -1 else -1
        if close == -1:
            continue
        j = close + 1
        while j < len(clean) and clean[j] not in "{=;}@":
            j += 1
        if j >= len(clean) or clean[j] not in "{=" or re.search(r"\b(?:fun|val|var|class|object|interface)\b", clean[close:j]):
            continue
        if clean[j] == "{":
            end = matching(clean, j)
            if end != -1:
                bodies.append((j, end, match.start()))
            continue
        depth, k = 0, j + 1
        while k < len(clean) and clean[k] in " \t\n":  # an expression body can start on the next line
            k += 1
        while k < len(clean) and not (clean[k] == "\n" and depth <= 0):
            depth += (clean[k] in "({[") - (clean[k] in ")}]")
            k += 1
        bodies.append((j, k, match.start()))
    return bodies


def clock_and_random_rules(path, clean):
    """clock-in-composable and unseeded-random-in-preview."""
    found, seen = [], set()
    for start, end, declaration in function_bodies(clean, COMPOSABLE_FUN):
        for match in CLOCK_READ.finditer(clean, start, end):
            line = line_of(clean, match.start())
            if (match.start(), "clock") in seen:
                continue
            seen.add((match.start(), "clock"))
            found.append(Violation(path, line, "clock-in-composable",
                                   f"`{match.group().strip()}` reads the clock inside a composable, so a preview or a screenshot changes with the "
                                   "day it is rendered on: read it in the ViewModel and pass it in as a parameter (a clock that the UI needs by "
                                   "its nature, such as a ticking relative time, takes `// lint:ignore clock-in-composable: why`) "
                                   "(docs/app-conventions.md#clocks-and-randomness-in-composables)", anchor=line_of(clean, declaration)))
    for start, end, declaration in function_bodies(clean, PREVIEW_FUN):
        for match in UNSEEDED_RANDOM.finditer(clean, start, end):
            line = line_of(clean, match.start())
            if (match.start(), "random") in seen:
                continue
            seen.add((match.start(), "random"))
            found.append(Violation(path, line, "unseeded-random-in-preview",
                                   f"`{match.group().strip()}` is random in a preview, so it renders differently every time and the previews "
                                   "comparison shows changes that are not changes: use a seeded `Random(3)` "
                                   "(docs/app-conventions.md#clocks-and-randomness-in-composables)", anchor=line_of(clean, declaration)))
    return found


PREVIEW_NAME = re.compile(r"Preview(?:[A-Z]\w*)?")
SCREENSHOT_NAME = re.compile(r"[A-Z]\w*Screenshot")
MATERIAL_THEME = re.compile(r"\bMaterialTheme\b")


def themed_helpers(clean, preview_starts):
    """The names of the `private` composables of the sanitized file [clean] that are not previews and whose body uses `AppTheme`: a
    preview that calls one of them is wrapped in `AppTheme` (one level, in the same file; a public helper does not count)."""
    names = set()
    for start, end, declaration in function_bodies(clean, COMPOSABLE_FUN):
        header = clean[declaration:start]
        name = re.search(r"\bfun\s+(?:<[^>]*>\s*)?(?:[\w.]+\.)?(\w+)", header)
        if start in preview_starts or not name or not re.search(r"\bprivate\b", header) or not re.search(r"\bAppTheme\b", clean[start:end]):
            continue
        names.add(name.group(1))
    return names


def preview_rules(path, clean):
    """preview-naming, preview-app-theme and no-material-theme (docs/app-conventions.md, the skill's Previews)."""
    found = []
    in_screenshots = "screenshot" in path.parts[:-1]
    previews = function_bodies(clean, PREVIEW_FUN)
    # Not in the screenshot package: a screenshot stands alone, so the `screenshots` job fails on any top-level helper there (docs/screenshots.md)
    themed = set() if in_screenshots else themed_helpers(clean, {start for start, _, _ in previews})
    for start, end, declaration in previews:
        header = clean[declaration:start]
        name = re.search(r"\bfun\s+(?:<[^>]*>\s*)?(?:[\w.]+\.)?(\w+)", header)
        name = name.group(1) if name else ""
        line = line_of(clean, declaration)
        wanted = SCREENSHOT_NAME if in_screenshots else PREVIEW_NAME
        if not wanted.fullmatch(name) or not re.search(r"\bprivate\b", header):
            how = "`private fun XScreenshot()`, unique in the package" if in_screenshots else "`private fun Preview()`, and `PreviewEmpty`, `PreviewLoading` for more in a file"
            found.append(Violation(path, line, "preview-naming", f"the preview `{name}` is named or declared wrongly: it is {how}"))
        body = clean[start:end]
        wrapped = re.search(r"\bAppTheme\b", body) or any(re.search(rf"\b{helper}\s*\(", body) for helper in themed)
        if not wrapped:
            found.append(Violation(path, line, "preview-app-theme", f"the preview `{name}` is not wrapped in `AppTheme`: a preview renders the content as the app shows it "
                                   "(outside the screenshot package, a `private` helper of the same file that wraps its content in `AppTheme` and that the preview calls does too)"))
    for match in MATERIAL_THEME.finditer(clean):
        line = line_of(clean, match.start())
        found.append(Violation(path, line, "no-material-theme", "the app never reads `MaterialTheme`: take colours and typefaces from `AppTheme.current`"))
    return found


# What fetches a ViewModel without Koin. androidx's `viewModel()` and the others build it with a no-arg constructor (or
# a factory by hand), so a ViewModel that takes constructor parameters crashes the app when its page opens.
PLAIN_VIEW_MODEL = re.compile(
    r"\bimport\s+androidx\.lifecycle\.viewmodel\.compose\.(?:viewModel|\*)(?:\s|$)"
    r"|\bimport\s+androidx\.(?:activity|fragment\.app)\.(?:viewModels|activityViewModels|\*)(?:\s|$)"
    r"|\bViewModelProvider\s*[(.]"
    r"|\bby\s+(?:viewModels|activityViewModels)\b"
    r"|\bhiltViewModel\b"
)


def view_model_rule(relative, clean):
    return [Violation(relative, line_of(clean, match.start()), "koin-view-model",
                      "get a ViewModel with Koin's `koinViewModel<XViewModel>()` (`org.koin.compose.viewmodel.koinViewModel`), "
                      "never the androidx `viewModel()` / `ViewModelProvider` / `by viewModels()`: they cannot build a ViewModel "
                      "with constructor parameters and the app crashes on launch")
            for match in PLAIN_VIEW_MODEL.finditer(clean)]


# The deprecated JetBrains `@Preview`: a different annotation class from androidx's, which the render of every preview in CI
# (AllPreviewsTest, docs/previews.md) looks for, so a preview that uses it is never rendered or compared with main
OLD_PREVIEW_IMPORT = re.compile(r"\bimport\s+org\.jetbrains\.compose\.ui\.tooling\.preview\b[\w.*]*")


def preview_import_rule(relative, clean):
    return [Violation(relative, line_of(clean, match.start()), "preview-import",
                      "import `androidx.compose.ui.tooling.preview.Preview` (from the `ui-tooling-preview` dependency, also in `commonMain`), "
                      "never `org.jetbrains.compose.ui.tooling.preview`: that one is deprecated and CI does not find its previews, "
                      "so they are never rendered or compared with `main`")
            for match in OLD_PREVIEW_IMPORT.finditer(clean)]


# The rules of this module, by name (the structure rules have ids, see checks/structure/): what a `lint:ignore` may name besides them
RULES = ("koin-required", "koin-modules-file", "module-in-object", "koin-wiring-only", "koin-qualifier", "koin-start", "no-android-view-model",
         "koin-view-model", "clock-in-composable", "unseeded-random-in-preview", "preview-naming", "preview-app-theme", "no-material-theme",
         "preview-import", "acronym-naming")


def structure_rules(root, only=None, changed_files=None):
    """The rules of checks/structure/ (pages, ViewModels, UiStates, sheets, previews, top-level functions, the screenshot package), as
    Violations of this module. They pair the files of the app, so the whole app is read; with [only] just the violations in that file
    are returned, before the `lint:ignore` comments (without_ignored). In a hook (with [only]) a failure of theirs lets the edit through: a hook is never the reason Claude cannot work."""
    from . import structure
    from .structure.severity import severity
    try:
        return [Violation(Path(v.path), v.line, v.rule, v.message, severity(v.rule), v.anchor) for v in structure.check(root, only, changed_files)]
    except Exception:
        if only:
            return []
        raise


def pr_demo_rules(root):
    """UIT-7 and UIT-20: the `demos` of every `PRs/**/pr.json` that has them, looked up in the tests of the app (checks/pr_json.py)."""
    from .pr_json import demos_problem
    from .structure.severity import severity
    found = []
    for path in sorted(Path(root).glob("PRs/**/pr.json")):
        wrong = demos_problem(path.read_text(errors="replace"), root)
        if wrong:
            rule = re.search(r"\[(UIT-\d+)\]", wrong).group(1)
            found.append(Violation(path.relative_to(root), 1, rule, wrong.replace(f"[{rule}] ", ""), severity(rule)))
    return found


def check(root, only=None, structure=True, changed_files=None):
    """Every violation of the app at [root], as Violations with paths relative to it. With [only], a file of it, just the
    rules that need nothing else of the app (not `koin-required`). The structure rules of checks/structure/ are part of it unless
    [structure] is False (the tests of the rules above, which check small apps that are no apps)."""
    root = Path(root)
    found, uses_koin, has_modules = [], False, False
    for path in ([Path(only)] if only else kotlin_files(root)):
        raw = path.read_text(errors="replace")
        clean = sanitize(raw)
        relative = path.resolve().relative_to(root.resolve()) if only else path.relative_to(root)
        part = []
        if "org.koin" in raw:
            uses_koin = True
        if path.name == "KoinModules.kt":
            has_modules = True
        for match in re.finditer(r"\bAndroidViewModel\b", clean):
            part.append(Violation(relative, line_of(clean, match.start()), "no-android-view-model",
                                  "`AndroidViewModel` is banned: extend `ViewModel` and take the dependencies as constructor parameters"))
        part += view_model_rule(relative, clean)
        part += preview_import_rule(relative, clean)
        part += acronym_rule(relative, clean)
        if not is_test(relative):
            part += clock_and_random_rules(relative, clean)
            part += preview_rules(relative, clean)
            part += file_rules(relative, clean)
            part += koin_rules(relative, clean)
        found += part
    if structure:
        found += structure_rules(root, only, changed_files)
    if not only and structure:
        found += pr_demo_rules(root)
    if not only:
        from checks import catalog  # the Gradle files of the app, not its Kotlin: docs/conventions-check.md
        found += catalog.check(root, Violation)
    if only:
        pass
    elif not uses_koin:
        found.append(Violation(Path("."), 1, "koin-required", "the app does not use Koin: every app does (docs/new-app.md)"))
    elif not has_modules:
        found.append(Violation(Path("."), 1, "koin-required", "no KoinModules.kt: all the Koin modules live in `object KoinModules`"))
    return sorted(without_ignored(root, found, only, structure), key=lambda v: (str(v.path), v.line, v.rule))


def without_ignored(root, violations, only, structure):
    """[violations] that no `// lint:ignore RULE: reason` silences, and one violation (IGNORE-1) for each such comment that is malformed
    (checks/ignores.py). The comments are read in the files that were checked."""
    from . import ignores
    from .structure import all_rules
    from .structure.severity import severity
    names = [Path(only)] if only else kotlin_files(root)
    files = [((p.resolve().relative_to(Path(root).resolve()) if only else p.relative_to(root)).as_posix(), p.read_text(errors="replace")) for p in names]
    known = {*RULES, *(all_rules() if structure else ())}
    found, problems = ignores.scan(files, known)
    kept = [v for v in violations if not ignores.silenced(found, Path(v.path).as_posix(), v.rule, v.anchor, v.line)]
    return kept + [Violation(Path(path), line, ignores.IGNORE_RULE, message, severity(ignores.IGNORE_RULE)) for path, line, message in problems]


def edited_kotlin_file(event):
    """The Kotlin file that the Claude Code event (a dict) is an edit of, or None for anything else."""
    path = str((event.get("tool_input") or {}).get("file_path") or "")
    return path if event.get("tool_name") in {"Edit", "Write", "MultiEdit"} and path.endswith(".kt") else None


def format_violation(violation, on_github=False):
    if on_github:
        return f"::{violation.severity} file={violation.path},line={violation.line},title={violation.rule}::{violation.message}"
    return str(violation)
