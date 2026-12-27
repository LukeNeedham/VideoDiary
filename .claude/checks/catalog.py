"""The version catalog rules of docs/app-conventions.md ("Every dependency is in the version catalog", "The version of `common`"),
checked in the Gradle files of an app. They are run by `conventions.check` (the `conventions` job of every `kmp` app,
docs/conventions-check.md) and read only text: no Gradle, no network.

Rules:
    catalog-missing        no `gradle/libs.versions.toml`
    catalog-common         `common` is not a `[versions]` entry of the catalog in the form `X.Y.Z`, or there is no library entry
                           `module = "com.lukeneedham:common"` with `version.ref = "common"` (CI bumps it there and nowhere else)
    catalog-version-ref    a library or plugin of the catalog that names its version in another way than `version.ref` (an inline
                           `version = "1.2.3"`, the `"group:artifact:1.2.3"` string, a `strictly`/`require` table), or whose
                           `version.ref` is not in `[versions]`. A library without any version (one a BOM manages) passes
    no-inline-dependency   a dependency or classpath given as a `"group:artifact[:version]"` string in a build file: it is
                           `implementation(libs.x)`, or `implementation(platform(libs.x))` for a BOM
    no-inline-plugin       a plugin of a build file's `plugins {}` block that is not `alias(libs.plugins.x)`: `id("...")`,
                           `kotlin("...")`. Backticked built-ins (`maven-publish`) and `settings.gradle.kts` are not looked at
    no-version-constant    a version in a `val` at the top of a build file (`val koinVersion = "4.0.0"`), or in a `buildSrc`
    no-preview-accessor    `compose.components.uiToolingPreview` in a build file: that accessor is the deprecated JetBrains `@Preview`, which the
                           render of the previews in CI does not find. The dependency is `libs.compose.ui.tooling.preview` (docs/previews.md)
"""

import os
import re
import tomllib
from pathlib import Path

CATALOG = Path("gradle/libs.versions.toml")
COMMON_MODULE = "com.lukeneedham:common"
SKIPPED = {"build", ".gradle", ".git", "node_modules", ".idea", "out", "buildSrc"}
SEMVER = re.compile(r"^\d+\.\d+\.\d+$")
CONFIGURATIONS = (
    r"(?:implementation|api|compileOnly|runtimeOnly|testImplementation|testRuntimeOnly|androidTestImplementation|debugImplementation|"
    r"releaseImplementation|ksp\w*|kapt\w*|annotationProcessor|coreLibraryDesugaring|classpath|add\(\s*\"\w+\")"
)
# `implementation("g:a:1")`, and the same inside `platform(...)` / `enforcedPlatform(...)`: a BOM given as a string is as inline as any other
COORDINATES = re.compile(rf'(?m)\b{CONFIGURATIONS}\(\s*(?:(?:enforcedPlatform|platform)\(\s*)?"([^"$]*:[^"]*)"')
PLUGINS_BLOCK = re.compile(r"(?m)^plugins\s*\{")
PLUGIN_LINE = re.compile(r'^\s*(id|kotlin)\(\s*"([^"]+)"\s*\)')
VERSION_CONSTANT = re.compile(r'(?m)^(?:const\s+)?val\s+(\w+)\s*=\s*"\d+(?:\.\d+)+[^"]*"\s*$')
# The Compose plugin's accessor for the JetBrains `@Preview` artifact (`components-ui-tooling-preview`), not for the androidx one
PREVIEW_ACCESSOR = re.compile(r"\bcompose\.components\.uiToolingPreview\b")
BUILDSRC_VERSION = re.compile(r'"[\w.\-]+:[\w.\-]+:[\w.\-+]+"|\bval\s+\w*[vV]ersion\w*\s*=\s*"')


def line_of(text, index):
    return text.count("\n", 0, index) + 1


def build_files(root):
    found = []
    for folder, folders, files in os.walk(root):
        folders[:] = [f for f in folders if f not in SKIPPED]
        found += [Path(folder) / f for f in files if f in {"build.gradle.kts", "build.gradle"}]
    return sorted(found)


def block_end(text, open_index):
    """The index of the `}` that closes the `{` at [open_index], or the end of the text."""
    depth = 0
    for i in range(open_index, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return i
    return len(text)


def catalog_problems(root, violation, requires_common=True):
    """The catalog's own rules, as `violation(path, line, rule, message)` results."""
    path = Path(root) / CATALOG
    found = []
    if not path.is_file():
        return [violation(CATALOG, 1, "catalog-missing",
                          "the app has no `gradle/libs.versions.toml`: every dependency and plugin is declared there (docs/app-conventions.md)")]
    text = path.read_text()
    try:
        data = tomllib.loads(text)
    except tomllib.TOMLDecodeError as e:
        return [violation(CATALOG, 1, "catalog-missing", f"the version catalog is not valid TOML: {e}")]
    versions = data.get("versions") or {}

    def where(name):
        match = re.search(rf'(?m)^{re.escape(name)}\s*=', text)
        return line_of(text, match.start()) if match else 1

    for section, what in (("libraries", "library"), ("plugins", "plugin")):
        for name, entry in (data.get(section) or {}).items():
            line = where(name)
            if isinstance(entry, str):
                found.append(violation(CATALOG, line, "catalog-version-ref",
                                       f"the {what} `{name}` is a string: write it as a table with `version.ref` and add its version under [versions]"))
                continue
            version = entry.get("version")
            if version is None:
                continue  # a BOM manages it (or it has none)
            ref = version.get("ref") if isinstance(version, dict) and set(version) == {"ref"} else None
            if ref is None:
                found.append(violation(CATALOG, line, "catalog-version-ref",
                                       f"the {what} `{name}` has its version inline: use `version.ref` and add the version under [versions]"))
            elif ref not in versions:
                found.append(violation(CATALOG, line, "catalog-version-ref",
                                       f"the {what} `{name}` refers to the version `{ref}`, which is not under [versions]"))

    if requires_common:
        common = versions.get("common")
        entry = next((e for e in (data.get("libraries") or {}).values() if isinstance(e, dict) and e.get("module") == COMMON_MODULE), None)
        if not isinstance(common, str) or not SEMVER.match(common):
            found.append(violation(CATALOG, where("common") if common is not None else 1, "catalog-common",
                                   'the version of the shared library is `common = "X.Y.Z"` under [versions]: CI bumps it there (docs/app-conventions.md#the-version-of-common)'))
        elif entry is None or entry.get("version") != {"ref": "common"}:
            found.append(violation(CATALOG, 1, "catalog-common",
                                   'the catalog has no library `common = { module = "com.lukeneedham:common", version.ref = "common" }`'))
    return found


def build_file_problems(root, violation):
    found = []
    root = Path(root)
    for path in build_files(root):
        relative = path.relative_to(root)
        text = path.read_text(errors="replace")
        for match in COORDINATES.finditer(text):
            found.append(violation(relative, line_of(text, match.start()), "no-inline-dependency",
                                   f'`"{match.group(1)}"` is written in the build file: declare it in `gradle/libs.versions.toml` and use `libs.x` '
                                   "(`platform(libs.x)` for a BOM)"))
        for block in PLUGINS_BLOCK.finditer(text):
            start = block.end() - 1
            end = block_end(text, start)
            for offset, line in enumerate(text[start:end].splitlines()):
                plugin = PLUGIN_LINE.match(line)
                if plugin:
                    found.append(violation(relative, line_of(text, start) + offset, "no-inline-plugin",
                                           f'the plugin `{plugin.group(2)}` is applied by its id: declare it under [plugins] of the catalog and write `alias(libs.plugins.x)`'))
        uncommented = re.sub(r"//[^\n]*", lambda m: " " * len(m.group(0)), text)
        for match in PREVIEW_ACCESSOR.finditer(uncommented):
            found.append(violation(relative, line_of(text, match.start()), "no-preview-accessor",
                                   "`compose.components.uiToolingPreview` is the deprecated JetBrains `@Preview`, which CI does not render: use "
                                   "`implementation(libs.compose.ui.tooling.preview)` (`org.jetbrains.compose.ui:ui-tooling-preview` in the catalog), "
                                   "and import `androidx.compose.ui.tooling.preview.Preview` (docs/previews.md#the-preview-annotation)"))
        for match in VERSION_CONSTANT.finditer(text):
            found.append(violation(relative, line_of(text, match.start()), "no-version-constant",
                                   f"`val {match.group(1)}` is a version in a build file: it belongs under [versions] of the catalog"))
    build_src = root / "buildSrc"
    if build_src.is_dir():
        for path in sorted(p for p in build_src.rglob("*") if p.is_file() and p.suffix in {".kt", ".kts", ".gradle"} and "build" not in p.relative_to(build_src).parts[:1]):
            match = BUILDSRC_VERSION.search(path.read_text(errors="replace"))
            if match:
                found.append(violation(path.relative_to(root), line_of(path.read_text(errors="replace"), match.start()), "no-version-constant",
                                       "versions are not kept in `buildSrc`: they belong under [versions] of the catalog"))
    return found


def check(root, violation, requires_common=True):
    """Every violation of the version catalog rules in the app at [root]."""
    return catalog_problems(root, violation, requires_common) + build_file_problems(root, violation)
