"""The placeholder launcher icon of a new app (docs/app-icon.md). A new app starts with the template's icon: a white diamond on blue. The hook of a
Claude Code session (hooks/check_app_icon.py) blocks a `git push` while the app's foreground or background is still the template's, so a session
never ships a PR for an app that has no icon of its own.

What the template's icon is is not written here: the sync copies the template's own files (`templates/.../ic_launcher_foreground.xml.tmpl` and
`values/colors.xml.tmpl`) into `.claude/icon-template/` of the app, and the app's files are compared with those copies. Change the template and
the check follows. Pure functions, but for the git call of `check`."""

import re
from pathlib import Path

from checks import pr_json

TEMPLATE_DIR = ".claude/icon-template"
FOREGROUND = "ic_launcher_foreground.xml"
BACKGROUND_COLOR = re.compile(r'<color\s+name="ic_launcher_background"\s*>\s*([^<\s]+)\s*</color>')
XML_COMMENT = re.compile(r"<!--.*?-->", re.S)


def normalized(text):
    """[text] without XML comments and whitespace, so a reformatted or re-commented copy of the template still equals it."""
    return re.sub(r"\s+", "", XML_COMMENT.sub("", text))


def background_of(text):
    """The colour of `ic_launcher_background` in a colours file, in lower case, or None."""
    match = BACKGROUND_COLOR.search(text)
    return match.group(1).lower() if match else None


def app_files(project, pattern):
    return sorted(Path(project).glob(f"app/src/*/res/{pattern}"))


def unchanged(project):
    """What the app still has of the template, as names for a message: `foreground` and `background`. Nothing when the template's copies are
    missing (an app that was never synced, or has no launcher icon), so an unknown template never blocks."""
    template = Path(project) / TEMPLATE_DIR
    foreground, colors = template / FOREGROUND, template / "colors.xml"
    if not foreground.is_file() or not colors.is_file():
        return []
    found = []
    template_foreground, template_background = normalized(foreground.read_text()), background_of(colors.read_text())
    if any(normalized(path.read_text()) == template_foreground for path in app_files(project, f"drawable*/{FOREGROUND}")):
        found.append("foreground")
    if template_background and any(background_of(path.read_text()) == template_background for path in app_files(project, "values*/*.xml")):
        found.append("background")
    return found


FIX = {
    "foreground": "replace the foreground vector (`ic_launcher_foreground.xml`), keeping it inside the safe zone",
    "background": "replace the `ic_launcher_background` colour",
}


def message(found):
    """Names only the parts that are still the template's, and asks for the minimal fix: a part that already passes is left alone."""
    names = " and ".join(found)
    parts = [FIX[name] for name in found]
    left = [name for name in FIX if name not in found]
    only = f" Change only that: the {left[0]} already passes, so leave it as it is." if left else ""
    return (f"The launcher icon's {names} is still the template's (the same as in `{TEMPLATE_DIR}/`, a white diamond on blue). Before pushing, "
            f"{' and '.join(parts)}, from what the app is about, or ask the user what it should show if that is not clear.{only} "
            "Never draw or edit `app-icon.png`: CI renders it (docs/app-icon.md of LukeNeedham/ci-workflows)")


def check(event, project):
    """The message to block with, or None. Only a `git push` on a branch other than the default one is checked."""
    if event.get("hook_event_name") != "PreToolUse" or event.get("tool_name") != "Bash":
        return None
    if not pr_json.GIT_PUSH.search(str((event.get("tool_input") or {}).get("command") or "")):
        return None
    if not pr_json.branch_of(project):
        return None
    found = unchanged(project)
    return message(found) if found else None
