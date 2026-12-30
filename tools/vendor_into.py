#!/usr/bin/env python3
"""Copy the kit into a plugin, or look at the copy a plugin has.

    python3 tools/vendor_into.py <repo> <plugin folder>    copy the tagged kit
    python3 tools/vendor_into.py <repo> --status           edited? behind this checkout?

Example: python3 tools/vendor_into.py "../my-plugin" . --no-name-check

What lands in the plugin's repo:
    <plugin folder>/assets/kit/kit.css, kit.js    shipped with the plugin
    plugins-ui-kit.lock.json                      version, commit and sha256, not shipped
    tests/plugins-ui-kit.php                      fails when the copy was edited in place

It copies only from a clean checkout that stands exactly on the tag of its
version, so a lock never names a version the files are not. It refuses to
write over a copy that was edited in place, because that change would be lost,
and it refuses a file that names a person, the company or a site: these files
are public on every site that runs the plugin. The words
are yours: git config plugins-ui-kit.names <YAML file with lists of words>.
Without a list it copies only with --no-name-check.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILES = ("kit.css", "kit.js")
LOCK = "plugins-ui-kit.lock.json"


def sha(path: Path) -> str:
    """sha256 with LF line ends, so a checkout on Windows gives the same."""
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def version() -> str:
    found = {re.search(r"Plugins UI Kit (\d+\.\d+\.\d+)", (ROOT / "kit" / f).read_text()).group(1) for f in FILES}
    if len(found) != 1:
        raise SystemExit(f"error: the files name different versions: {sorted(found)}")
    return found.pop()


def git(*args: str) -> str:
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True).stdout.strip()


def names_file() -> Path:
    return Path(git("config", "--get", "plugins-ui-kit.names") or "no list set").expanduser()


def names(source: Path | None = None) -> list[str]:
    """The words no public file may carry. Without the list nothing is copied."""
    source = source or names_file()
    if not source.is_file():
        raise SystemExit(f"error: the list of names is not at {source}, so the files cannot be checked. "
                         "Set it with git config plugins-ui-kit.names, or use --no-name-check")
    out, on = [], False
    for line in source.read_text().splitlines():
        if re.match(r"\S", line):
            on = bool(re.match(r"(\w+_(terms|names|hosts)):", line))
        elif on and (m := re.match(r"\s+-\s+['\"]?([^'\"#]+)", line)):
            name = m.group(1).strip().lower()
            out += [name, name.split(".")[0], *(w for w in name.split() if len(w) > 4)]
    if len(out) < 5:
        raise SystemExit(f"error: read only {len(out)} names from {source}")
    return list(dict.fromkeys(out))


def named(path: Path, words: list[str]) -> list[str]:
    text = path.read_text().lower()
    joined = re.sub(r"[^a-z0-9]", "", text)  # "Site Name" and "site-name" are the site's name too.
    return [w for w in words if w in text or (len(w) > 6 and re.sub(r"[^a-z0-9]", "", w) in joined)]


def edited(repo: Path) -> list[str]:
    lock = json.loads((repo / LOCK).read_text())
    base = repo / lock["folder"]
    return [f for f, want in lock["files"].items() if not (base / f).is_file() or sha(base / f) != want]


def copy(repo: Path, plugin: str, check_names: bool = True) -> int:
    v = version()
    if git("status", "--porcelain"):
        raise SystemExit("error: the kit has changes that are not committed")
    if f"v{v}" not in git("tag", "--points-at", "HEAD").split():
        raise SystemExit(f"error: this checkout is not the tag v{v}; tag it, or check the tag out")
    if not (repo / plugin).is_dir() or not list((repo / plugin).glob("*.php")):
        raise SystemExit(f"error: {repo / plugin} is not a plugin folder")
    words = names() if check_names else []
    for f in FILES:
        if found := named(ROOT / "kit" / f, words):
            raise SystemExit(f"error: {f} names {', '.join(found)}, and would be public")
    if (repo / LOCK).is_file() and (bad := edited(repo)):
        raise SystemExit(f"error: edited in place: {', '.join(bad)}. Move the change to the kit first, "
                         "or put the old file back")
    folder = f"{plugin}/assets/kit"
    if (repo / LOCK).is_file() and (old := json.loads((repo / LOCK).read_text())["folder"]) != folder:
        raise SystemExit(f"error: the lock of this repo is for {old}; one plugin a repo")
    if not (repo / LOCK).is_file() and (repo / folder).is_dir() and any((repo / folder).iterdir()):
        raise SystemExit(f"error: {repo / folder} has files and no lock; look at them and move them away first")
    (repo / folder).mkdir(parents=True, exist_ok=True)
    for f in FILES:
        shutil.copyfile(ROOT / "kit" / f, repo / folder / f)
    (repo / "tests").mkdir(exist_ok=True)
    shutil.copyfile(ROOT / "tools" / "consumer-test.php", repo / "tests" / "plugins-ui-kit.php")
    lock = {"version": v, "commit": git("rev-parse", "HEAD"), "folder": folder,
            "files": {f: sha(ROOT / "kit" / f) for f in FILES}}
    (repo / LOCK).write_text(json.dumps(lock, indent=2) + "\n")
    print(f"kit {v} -> {repo / folder}")
    return 0


def status(repo: Path) -> int:
    if not (repo / LOCK).is_file():
        print("no kit here")
        return 1
    lock = json.loads((repo / LOCK).read_text())
    if bad := edited(repo):
        print(f"edited in place: {', '.join(bad)}")
        return 1
    behind = lock["files"] != {f: sha(ROOT / "kit" / f) for f in FILES}
    print(f"kit {lock['version']}, not edited" + (f"; this checkout is {version()}" if behind else ", same as this checkout"))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("repo", type=Path)
    ap.add_argument("plugin", nargs="?")
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--no-name-check", action="store_true", help="copy without a list of names to look for")
    a = ap.parse_args()
    if a.status:
        return status(a.repo)
    if not a.plugin:
        ap.error("name the plugin folder, or use --status")
    return copy(a.repo, a.plugin.strip("/"), not a.no_name_check)


if __name__ == "__main__":
    sys.exit(main())
