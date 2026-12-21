import unittest
from math import pi

import numpy as np

from engine.camera import crane_up, metrics, push_in, whip_pan
from engine.characters import CharacterSpec, V2_EXPRESSIONS, _material, _palette
from engine.characters.presets import _EXPRESSIONS
from engine.core import Mesh, V, contact_shadow
from engine.props import balance_scale, flip_calendar
from engine.textures import panel, signboard_texture, weathered_texture


class TestVisualUpgrade(unittest.TestCase):
    def test_camera_paths(self):
        eye, aim = (0, 2, 6), (0, 2, 0)
        for duration in (0.25, 0.27, 0.30, 0.35, 0.40):
            pan = whip_pan("turn", 1, eye, aim, pi / 2, duration, light="conflict_dark")
            self.assertEqual(pan.rush, ((1, 1 + duration),))
            times = np.arange(1, 1 + duration, 1 / 30)
            self.assertLess(metrics(pan, times)["isolated_rotation_deg"], 0.1)
            self.assertLess(pan.spline(1 + duration)[3], -0.99)
            self.assertAlmostEqual(pan.spline(1 + duration / 2)[6], 6)
            self.assertLess(
                np.linalg.norm(pan.spline(1, 1)[3:6]), np.linalg.norm(pan.spline(1 + duration / 2, 1)[3:6])
            )
        for bad in (0.24, 0.41):
            with self.assertRaises(ValueError):
                whip_pan("turn", 0, eye, aim, 1, bad)
        push = push_in("in", 0, 2, eye, aim, 2, light="morning")
        crane = crane_up("up", 2, 2, eye, aim, 3, light="golden_hour")
        self.assertAlmostEqual(push.spline(1)[6], 5, places=4)
        self.assertAlmostEqual(crane.spline(3)[1], 3.5, places=4)
        with self.assertRaises(ValueError):
            push_in("in", 0, 2, eye, aim, 6)

    def test_texture_layers(self):
        mesh = Mesh()
        for name in ("plaster", "brick", "tile"):
            texture = weathered_texture(name, 7)
            self.assertFalse(texture.flags.writeable)
            self.assertFalse(np.array_equal(texture, weathered_texture(name, 8)))
            for _ in range(2):
                panel(mesh, (0, 0, 0), (2, 1), weathered_texture(name, 7))
        self.assertEqual(len(mesh.textures), 3)
        self.assertEqual(set(mesh.pack()[0][:, 10]), {0, 1, 2})
        # Two different conjuncts should not both become missing-glyph boxes.
        first = signboard_texture("क्ष CHAI ₹20")
        second = signboard_texture("त्र CHAI ₹20")
        self.assertGreater(np.std(first), 10)
        self.assertFalse(np.array_equal(first, second))

    def test_expression_slots(self):
        self.assertEqual(
            _EXPRESSIONS[:7], ("neutral", "smile", "surprised", "squint", "determined", "blink", "sad")
        )
        mesh = Mesh()
        spec = CharacterSpec("Hero")
        _material(mesh, spec, None)
        for name in V2_EXPRESSIONS:
            _material(mesh, spec, name)
        self.assertEqual(mesh.toon_slots, set(range(1, 13)))
        np.testing.assert_array_equal(_palette(mesh, (spec,))[1:13, 0, 1], np.arange(7, 19))

    def test_scale_and_calendar(self):
        mesh = Mesh()
        left, right = balance_scale(mesh, (0, 0, 0), angle=0.25)
        self.assertGreater(right[1], left[1])
        self.assertEqual(len(mesh.shadows), 1)
        with self.assertRaises(ValueError):
            contact_shadow(mesh, V(0, 0, 0), 0)
        for t in (0, 0.25, 0.5, 0.75, 1):
            page = Mesh()
            flip_calendar(page, (0, 0, 0), 30, 31, t)
            self.assertTrue(np.isfinite(page.pack()[0]).all())
            if t == 1:
                self.assertEqual(len(page.textures), 1)
