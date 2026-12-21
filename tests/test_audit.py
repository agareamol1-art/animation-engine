import io
import json
import shutil
import subprocess
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np

from engine.audit import Beat, _holds, audit, read_story
from engine.camera import Shot
from engine.core import Mesh
from engine.export import _label
from engine.props import stamp_slam, stopwatch_timer
from engine.scene import Scene

FIXTURE = Path(__file__).with_name("sync_story")
ROOT = FIXTURE.parents[1]


class StoryAuditTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        for name in ("scene.py", "brief.md", "words.json"):
            shutil.copyfile(FIXTURE / name, self.folder / name)
        self.scenes, self.words = read_story(self.folder)

    def report(self, ok):
        out = io.StringIO()
        with redirect_stdout(out):
            result = audit(self.folder, self.scenes, self.words)
        self.assertEqual(result, ok, out.getvalue())
        return out.getvalue()

    def test_cues_and_lighting(self):
        self.report(True)
        self.words[3]["w"] = "wrong"
        self.words[0]["s"] = 0.03
        self.scenes[""].shots[-1].light = "morning"
        report = self.report(False)
        self.assertIn("starts at 0.03s", report)
        self.assertIn("[FAIL] Three-act lighting", report)
        self.words[0]["s"] = 0
        self.assertIn("wrong", self.report(False))

    def test_business_threshold_and_parable(self):
        scene = self.scenes[""]
        scene.length = 70
        for count, genre, ok in ((39, "business", False), (40, "explainer", True), (39, "parable", True)):
            self.words = [dict(w=str(i), s=i * 1.7, e=i * 1.7 + 1) for i in range(count)]
            self.words[-1]["e"] = 70
            table = [f"Format: {genre}", "| Start | Voice | Visual | Motion |"]
            table.extend(
                f"| {w['s']} | {w['w']} | tick {i} | prop: clock ticks |" for i, w in enumerate(self.words)
            )
            (self.folder / "brief.md").write_text("\n".join(table), encoding="utf-8")
            self.assertIn(f"{genre} beats {count}", self.report(ok))

    def test_static_tail_and_prop(self):
        def key(t, x):
            return (t, (x, 1, 5), (0, 1, 0), 50)

        shot = Shot("stop", 0, [key(0, 0), key(1, 1), key(5, 1)])
        scene = Scene(5, [shot], None, None)
        self.assertEqual(_holds(scene, []), ["1–5s"])
        self.assertFalse(_holds(scene, [Beat(3.5, "-", "wipe", "prop: glass wipes clean")]))
        self.assertTrue(_holds(scene, [Beat(3.51, "-", "wipe", "prop: glass wipes clean")]))
        self.assertTrue(_holds(scene, [Beat(1, "-", "wipe", "no prop animation")]))

    def test_font_and_captions(self):
        with patch("engine.typography._typeface", side_effect=OSError("missing font")):
            self.assertIn("[FAIL] Devanagari", self.report(False))
        self.assertFalse(np.array_equal(_label("क"), _label("ख")))

    def test_script_and_cli_gate(self):
        def run(*cmd):
            return subprocess.run([sys.executable, *cmd], cwd=ROOT, capture_output=True, text=True)

        result = run("scripts/audit_story.py", self.folder)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.words[-1].update(s=10, e=10.2)
        self.words[-2].update(s=9, e=9.4)
        path = self.folder / "brief.md"
        text = path.read_text(encoding="utf-8").replace("9.000", "10.000").replace("7.500", "9.000")
        # Five starts before 10.0 s. Merge the first two cues in the table.
        text = text.replace("| 0.000 | दो सेकंड |", "| 0.000 | दो सेकंड चाय के दाग |")
        text = "\n".join(line for line in text.splitlines() if not line.startswith("| 2.000"))
        path.write_text(text, encoding="utf-8")
        (self.folder / "words.json").write_text(json.dumps(self.words), encoding="utf-8")
        # Keep a valid shot schedule independent of the shortened brief.
        code = (
            (FIXTURE / "scene.py")
            .read_text(encoding="utf-8")
            .replace("cue_sheet(__file__)", f"cue_sheet({str(FIXTURE/'scene.py')!r})")
        )
        (self.folder / "scene.py").write_text(code, encoding="utf-8")
        for args in (
            ("scripts/audit_story.py", self.folder),
            ("-m", "engine", "still", self.folder, "--at", "0"),
            ("-m", "engine", "render", self.folder, "--quality", "draft"),
        ):
            result = run(*args)
            self.assertEqual(result.returncode, 1)
            self.assertIn("[FAIL] Opening beats 5", result.stdout)
            self.assertFalse((self.folder / "out").exists())

    def test_timer_and_impact(self):
        for elapsed, expected in ((-0.1, None), (0, 0.1), (0.3, 0.3), (1.99, 1.9), (2, 2), (3, 2)):
            self.assertEqual(stopwatch_timer(Mesh(), (0, 0, 0), elapsed), expected)
        for t, labels in ((-0.1, 0), (0, 1), (0.4, 1)):
            mesh = Mesh()
            stamp_slam(mesh, (0, 0, 0), "REGISTERED", t)
            self.assertEqual(len(mesh.textures), labels)
