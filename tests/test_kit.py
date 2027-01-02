"""What can be checked without a browser. Usage: python3 -m pytest -q tests/test_kit.py"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import vendor_into as v  # noqa: E402

CSS = (ROOT / "kit" / "kit.css").read_text()
JS = (ROOT / "kit" / "kit.js").read_text()
CODE = re.sub(r"/\*.*?\*/", "", CSS, flags=re.S)


def test_one_version_everywhere():
    assert f"## [{v.version()}]" in (ROOT / "CHANGELOG.md").read_text()


def test_every_rule_stays_inside_the_screens_that_ask_for_it():
    depth, top = 0, []
    for part in re.split(r"([{}])", CODE):
        if part == "{":
            depth += 1
        elif part == "}":
            depth -= 1
        elif depth == 0 and part.strip():
            top += [s.strip() for s in re.split(r",(?![^()]*\))", part)]
    assert depth == 0 and top and all(".wrap.ak" in s or s.startswith("@keyframes ak-") for s in top), top


def test_the_script_says_its_version():
    assert f"var version = '{v.version()}';" in JS


def test_no_rule_names_a_side():
    """start and end, so a right-to-left language gets the screen mirrored. A spinner has no side, and code runs left to right."""
    rules = re.sub(r"url\('.*?'\)", "", CODE)
    sides = [line.strip() for line in rules.splitlines() if re.search(r"(?<![-\w])(left|right)\b|-(left|right)\b", line)]
    assert all("aria-busy" in s or s.startswith(".ak-code ") for s in sides), sides
    uneven = [m for m in re.findall(r"(?:margin|padding): ([^;{}]+);", rules)
              if len(p := re.findall(r"calc\([^)]*\)|\S+", m.replace("!important", ""))) == 4 and p[1] != p[3]]
    assert not uneven, uneven


def test_the_ring_of_a_tick_box_can_be_seen():
    def light(hexa):
        parts = [int(hexa[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        r, g, b = (c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in parts)
        return .2126 * r + .7152 * g + .0722 * b

    ring = re.search(r"outline: 3px solid (#[0-9a-f]{6})", CODE).group(1)
    for ground in ("#ffffff", *(re.search(rf"--{n}: (#[0-9a-f]{{6}})", CODE).group(1) for n in ("panel", "page"))):
        a, b = sorted((light(ring), light(ground)), reverse=True)
        assert (a + .05) / (b + .05) >= 3, ground


needs_list = pytest.mark.skipif(not v.names_file().is_file(), reason="git config plugins-ui-kit.names is not set")


@needs_list
def test_no_public_file_names_us():
    words = v.names()
    assert not [(f, v.named(ROOT / "kit" / f, words)) for f in v.FILES if v.named(ROOT / "kit" / f, words)]


def test_classes_the_script_needs_are_in_the_styles():
    for name in ("ak-main", "ak-caret", "ak-tabs"):
        assert f".{name}" in CSS and name in JS


def git(where, *args):
    subprocess.run(["git", "-C", str(where), "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
                   check=True, capture_output=True)


@pytest.fixture
def kit(tmp_path, monkeypatch):
    """A copy of the kit on its tag, and an empty plugin."""
    k = tmp_path / "kit-repo"
    shutil.copytree(ROOT, k, ignore=shutil.ignore_patterns(".git", "__pycache__", ".pytest_cache"))
    git(k, "init", "-q")
    git(k, "add", "-A")
    git(k, "commit", "-qm", "x")
    git(k, "tag", "v" + v.version())
    monkeypatch.setattr(v, "ROOT", k)
    plugin = tmp_path / "site"
    (plugin / "thing").mkdir(parents=True)
    (plugin / "thing" / "thing.php").write_text("<?php\n")
    return k, plugin


def php(plugin):
    return subprocess.run(["php", str(plugin / "tests" / "plugins-ui-kit.php")], capture_output=True, text=True).returncode


def test_copy_then_edit_then_refuse(kit):
    _, plugin = kit
    assert v.copy(plugin, "thing", check_names=False) == 0
    assert v.status(plugin) == 0 and php(plugin) == 0
    assert set(json.loads((plugin / v.LOCK).read_text())["files"]) == set(v.FILES)
    css = plugin / "thing" / "assets" / "kit" / "kit.css"
    css.write_bytes(css.read_bytes().replace(b"\n", b"\r\n"))
    assert v.status(plugin) == 0 and php(plugin) == 0  # Windows line ends are no edit.
    css.write_text(css.read_text() + "/* mine */")
    assert v.status(plugin) == 1 and php(plugin) == 1
    with pytest.raises(SystemExit, match="edited in place"):
        v.copy(plugin, "thing", check_names=False)


def test_only_from_the_clean_tag(kit):
    k, plugin = kit
    (k / "kit" / "kit.css").write_text(CSS + "\n")
    with pytest.raises(SystemExit, match="not committed"):
        v.copy(plugin, "thing")
    git(k, "commit", "-qam", "y")
    with pytest.raises(SystemExit, match="not the tag"):
        v.copy(plugin, "thing")
    assert not (plugin / v.LOCK).exists()


def test_a_name_or_a_missing_list_stops_the_copy(kit, monkeypatch, tmp_path):
    k, plugin = kit
    monkeypatch.setattr(v, "names", lambda: ["white cards"])
    with pytest.raises(SystemExit, match="would be public"):
        v.copy(plugin, "thing")
    monkeypatch.undo()
    with pytest.raises(SystemExit, match="cannot be checked"):
        v.names(tmp_path / "gone.yaml")


@needs_list
def test_a_site_is_found_however_it_is_written(tmp_path):
    words = v.names()
    host = next(w for w in words if "." in w and len(w.split(".")[0]) > 9).split(".")[0]
    for text in (host.upper(), host[:4] + " " + host[4:], host[:4] + "-" + host[4:]):
        (tmp_path / "x.css").write_text(f"/* as on {text} */")
        assert v.named(tmp_path / "x.css", words)
    (tmp_path / "x.css").write_text("/* a plain comment */")
    assert not v.named(tmp_path / "x.css", words)


def test_no_lock_and_another_folder_are_refused(kit):
    _, plugin = kit
    v.copy(plugin, "thing", check_names=False)
    (plugin / "other").mkdir()
    (plugin / "other" / "other.php").write_text("<?php\n")
    with pytest.raises(SystemExit, match="one plugin a repo"):
        v.copy(plugin, "other", check_names=False)
    (plugin / v.LOCK).unlink()
    with pytest.raises(SystemExit, match="no lock"):
        v.copy(plugin, "thing", check_names=False)


def test_not_a_plugin_folder(kit):
    _, plugin = kit
    with pytest.raises(SystemExit, match="not a plugin folder"):
        v.copy(plugin, "elsewhere")
