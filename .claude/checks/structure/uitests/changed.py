"""UIT-21 (a warning): the PR adds a UI test that its pr.json does not list in `demos`, or changes a page whose tags other tests use.
It needs the files of the PR (`--changed-files FILE` of scripts/check_conventions.py, one path per line): without them the rule does not run."""

import json
import re
import subprocess
from pathlib import Path

from ..roles import page_of, role, sheet_role

PR_FILE = re.compile(r"^PRs/.+/pr\.json$")
BASES = ("origin/main", "origin/master", "main", "master")


def demos_of(root, changed):
    """The `demos` of the pr.json that the PR changes, as a list."""
    for path in changed:
        if PR_FILE.match(path) and (Path(root) / path).is_file():
            try:
                demos = json.loads((Path(root) / path).read_text()).get("demos")
            except (ValueError, AttributeError):
                return []
            return [d for d in demos if isinstance(d, str)] if isinstance(demos, list) else []
    return []


def base_text(root, path):
    """The text of [path] on the default branch: the text, "" when the file is not there yet, None when that is not known (no git, a shallow clone)."""
    for base in BASES:
        def git(*args):
            return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, timeout=20)
        try:
            if git("rev-parse", "--verify", "-q", base).returncode != 0:
                continue
            shown = git("show", f"{base}:{path}")
        except (OSError, subprocess.SubprocessError):
            return None
        return shown.stdout if shown.returncode == 0 else ""
    return None


def page_tags_of(ctx, f):
    """The name of the tags object of the page or sheet whose file [f] is, or None."""
    for d in f.decls:
        if role(d) in ("Page", "PageContent", "ViewModel", "UiState"):
            return f"{page_of(d)}PageTags"
        if sheet_role(d):
            return d.name[:-len(sheet_role(d))] + "SheetTags"
    return None


def check(ctx, app, changed, demos=None, reader=None):
    """The UIT-21 violations of [changed] (paths relative to the app)."""
    if not changed:
        return
    reader = reader or base_text
    root = ctx.app_dir
    listed = set(demos if demos is not None else demos_of(root, changed))
    by_path = {t.cls.f.path: [] for t in app.tests}
    for t in app.tests:
        by_path[t.cls.f.path].append(t)
    for path in changed:
        for t in by_path.get(path, []):
            before = reader(root, path)
            if before is None or re.search(rf"\bfun\s+{re.escape(t.member.name)}\s*\(", before) or t.id in listed:
                continue
            app.report(t.cls.f, t.member.keyword, "UIT-21", f"`{t.member.name}` is a new test that is not in `demos` of `PRs/<branch>/pr.json`: add `{t.id}` to it, or the PR shows no video of it", t.member.first_line)
    touched = {tags for f in ctx.files if f.path in changed for tags in [page_tags_of(ctx, f)] if tags}
    for t in app.tests:
        if t.id in listed or not t.body:
            continue
        used = [x for x in touched if re.search(rf"\b{re.escape(x)}\b", t.cls.f.clean[t.body.span[0]:t.body.span[1]])]
        if used:
            app.report(t.cls.f, t.member.keyword, "UIT-21", f"`{t.member.name}` uses `{used[0]}`, a page this PR changes, and is not in `demos`: list it, so that the PR shows the page as it is now", t.member.first_line)
