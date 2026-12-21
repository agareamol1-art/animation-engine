"""Preflight for trusted story code. No GL context or rendering required."""

import filecmp
import json
import re
import runpy
from dataclasses import dataclass
from itertools import groupby, pairwise
from math import isfinite
from pathlib import Path

from .voice import _validate


@dataclass(frozen=True)
class Beat:
    start: float
    voice: str
    visual: str
    motion: str


def read_story(folder):
    words = _validate(json.loads((folder / "words.json").read_text(encoding="utf-8-sig")))
    if not words:
        raise ValueError("words.json needs at least one timed word")
    scene = runpy.run_path(str(folder / "scene.py"))["scene"]
    scenes = scene if isinstance(scene, dict) else {"": scene}
    if not scenes or any(name and not re.fullmatch(r"[\w-]+", name) for name in scenes):
        raise ValueError("Invalid variant names")
    return scenes, words


def _plan(brief):
    match = re.search(r"^Format:[ \t]*(\w+)[ \t]*$", brief, re.I | re.M)
    genre = match.group(1).lower() if match else "business"
    if genre not in ("business", "explainer", "parable"):
        raise ValueError("Use Format: business, explainer or parable in brief.md")
    rows = []
    in_table = False
    for number, line in enumerate(brief.splitlines(), 1):
        cells = [x.strip() for x in line.strip().strip("|").split("|")]
        if not in_table:
            in_table = [x.lower() for x in cells] == ["start", "voice", "visual", "motion"]
            continue
        if "|" not in line:
            break
        if all(re.fullmatch(r":?-+:?", x) for x in cells):
            continue
        if len(cells) != 4 or not all(cells):
            raise ValueError(f"brief.md line {number} needs Start | Voice | Visual | Motion")
        try:
            start = float(cells[0].removesuffix("s"))
        except ValueError:
            raise ValueError(f"brief.md line {number} needs a numeric Start in seconds") from None
        if not isfinite(start) or start < 0 or (rows and start <= rows[-1].start):
            raise ValueError(f"brief.md line {number} needs a strictly increasing nonnegative Start")
        rows.append(Beat(start, *cells[1:]))
    return genre, rows


def cue_sheet(scene_file):
    """Load the same immutable cue times in scene.py and in preflight."""
    path = Path(scene_file).with_name("brief.md")
    _, rows = _plan(path.read_text(encoding="utf-8-sig"))
    if not rows:
        raise ValueError("Missing Start | Voice | Visual | Motion table in brief.md")
    return tuple(rows)


def _sync(rows, words, scene):
    if not rows:
        return "Add the Start | Voice | Visual | Motion table to brief.md"
    if rows[0].start != 0 or rows[-1].start >= scene.length:
        return "Begin at 0.0 and keep every beat inside the scene"
    if len({round(row.start * scene.fps) for row in rows}) != len(rows):
        return "Two beats start on the same frame"
    index = 0
    for row, end in zip(rows, [r.start for r in rows[1:]] + [scene.length]):
        if row.voice == "-":
            continue
        spoken = row.voice.split()
        actual = words[index : index + len(spoken)]
        if spoken != [word["w"].strip() for word in actual]:
            expected = " ".join(word["w"] for word in actual)
            return f"{row.start:g}s expected {expected!r}, found {row.voice!r}"
        cue = actual[0]["s"] - scene.audio_start
        if abs(row.start - cue) > 0.0005:
            return f"{row.voice!r} starts at {cue:g}s, brief says {row.start:g}s"
        if actual[-1]["s"] - scene.audio_start >= end:
            return f"{row.voice!r} contains a word that belongs to the next beat"
        index += len(spoken)
    if index != len(words):
        return f"Unmapped narration from {words[index]['s']:g}s ({words[index]['w']})"
    return ""


def _camera_intervals(shot):
    def pose(key):
        # Normalize keys with NumPy vectors or omitted bank.
        return (*key[1], *key[2], key[3], key[4] if len(key) > 4 else 0)

    for a, b in pairwise(shot.keys):
        if pose(a) != pose(b):
            yield a[0], b[0]


def _holds(scene, rows):
    # Check shot and beat boundaries independently. A small initial move
    # cannot excuse a static tail, and a cut cannot hide an idle long beat.
    beats = list(zip(rows, [r.start for r in rows[1:]] + [scene.length]))
    shots = list(zip(scene.shots, [s.start for s in scene.shots[1:]] + [scene.length]))
    moving = [(r.start, end) for r, end in beats if re.fullmatch(r"prop:\s*\S.*", r.motion, re.I)]
    for shot, end in shots:
        for a, b in _camera_intervals(shot):
            lo, hi = max(shot.start, a), min(end, b)
            if lo < hi:
                moving.append((lo, hi))
    moving.sort()
    holds = set()
    for item, end in shots + beats:
        cursor = item.start
        for lo, hi in moving:
            if lo >= end:
                break
            if lo - cursor > 2.5 + 1e-9:
                holds.add((cursor, lo))
            cursor = max(cursor, hi)
        if end - cursor > 2.5 + 1e-9:
            holds.add((cursor, end))
    return [f"{start:g}–{end:g}s" for start, end in sorted(holds)]


def _font():
    from .typography import _typeface

    path = Path(__file__).with_name("fonts") / "NotoSansDevanagari-Bold.ttf"
    if not path.is_file():
        raise FileNotFoundError(path)
    font = _typeface(48, True)
    if not font.getmask("जंग छिपाई नहीं").getbbox() or bytes(font.getmask("क")) == bytes(font.getmask("ख")):
        raise ValueError(f"Missing Devanagari glyphs in {path.name}")


def legacy_scene(folder):
    """Preserve the original story and unchanged tutorial copies made by engine new."""
    root = Path(__file__).resolve().parents[1]
    if folder.resolve() == root / "stories" / "badshah_ka_sapna":
        return True
    for name in ("quick-test", "character-swap", "avalanche"):
        template = root / "examples" / name
        if template.exists() and all(
            filecmp.cmp(folder / file, template / file, shallow=False)
            for file in ("scene.py", "words.json")
        ):
            return True
    return False


def audit(folder, scenes, words, advisory=False):
    """Print an actionable checklist and return True only when every variant passes."""
    failures = []
    severity = "WARN" if advisory else "FAIL"

    def check(label, problem):
        if problem:
            failures.append(label)
        print(f"[{severity if problem else 'PASS'}] {label}" + (f" — {problem}" if problem else ""))

    print(f"Story audit • {folder} • words.json ends at {words[-1]['e']:g}s")
    try:
        _font()
    except (ImportError, OSError, ValueError, RuntimeError) as exc:
        check("Devanagari font", f"Noto Sans Devanagari Bold / libraqm required ({exc})")
    else:
        check("Devanagari font", "")
    brief = folder / "brief.md"
    genre, rows = _plan(brief.read_text(encoding="utf-8-sig") if brief.exists() else "")
    for name, scene in scenes.items():
        if name:
            print(f"Variant {name}")
        spoken = [w for w in words if w["s"] >= scene.audio_start]
        duration = words[-1]["e"] - scene.audio_start
        check(
            "Narration inside scene",
            (
                ""
                if spoken and duration <= scene.length + 0.5 / scene.fps
                else "Check the final word, scene length and audio_start"
            ),
        )
        check("Exact cue coverage", _sync(rows, spoken, scene))
        starts = [r.start for r in rows] or [s.start for s in scene.shots]
        opening = sum(0 <= t < 10 for t in starts)
        check(f"Opening beats {opening}", "Need at least 6 before 10.0s" if opening < 6 else "")
        long_form = genre != "parable" and duration > 65
        check(
            f"{genre} beats {len(starts)}",
            "Need at least 40 above 65s" if long_form and len(starts) < 40 else "",
        )
        holds = _holds(scene, rows)
        check(
            "Static holds ≤ 2.5s", "Move camera or animate a prop at " + ", ".join(holds) if holds else ""
        )
        lights = [key for key, _ in groupby(s.light for s in scene.shots)]
        arc = ["morning", "conflict_dark", "golden_hour"]
        check(
            "Three-act lighting",
            "" if lights == arc else f"Use {' → '.join(arc)} on shots, found {' → '.join(lights)}",
        )
    if advisory and failures:
        print("Legacy production • findings are advisory for this original scene")
    else:
        print(
            "FAIL • fix the checklist before rendering"
            if failures
            else "PASS • review the visuals at each cue"
        )
    return not failures
