from functools import lru_cache
from math import pi, sin

import numpy as np

from ..core import lerp


class Air:
    def __init__(self):
        self.rows = []

    def emit(self, p, r, a, k, i):
        p = np.atleast_2d(p)
        self.rows.append(np.array(np.broadcast_arrays(*p.T, r, a, k, i)).T)

    def breath(self, h, H, t):
        u = (np.arange(19) / 19 + t * 1.67) % 1
        self.emit(
            h + (H @ np.array([0.032 * np.cos(9 * u), -0.228 + u * 0.284, 0.57 + 0.88 * u])).T,
            0.046 + 0.155 * u,
            0.132 * (1 - u) * (0.64 + 0.36 * sin(7 * t)),
            2,
            u,
        )

    def smoke(self, o, t, r=1):
        a = np.arange(35) / 35
        u = (a + t * 0.51) % 1
        self.emit(
            o + r * np.stack((0.71 * u + 0.072 * np.cos(9 * u + t * 4), u * 2.9, 0.13 * np.sin(10 * u)), 1),
            r * (0.18 + 0.58 * u),
            (0.78 if r > 3 else 0.38) * (1 - u),
            3,
            a,
        )

    def snow(self, eye, t, count=620, span=16):
        a, b, c, d, e = np.random.default_rng(128).random((5, count))
        pos = np.stack((a * span + t * 0.53, b * span - t * 1.6, c * span + t * 0.13), 1)
        self.emit(eye + (pos - eye) % span - span * 0.5, 0.009 + 0.028 * d**3, 0.5 + 0.48 * e, 0, e)

    def powder(self, o, age, size=1):
        if not 0 <= age < 1:
            return
        a, b, c, d = np.random.default_rng(268).random((4, 90))
        pos = np.stack((a * 2 - 1, 2 * b - age, c * 2 - 1), 1)
        self.emit(o + size * age * pos, size * (0.045 + 0.32 * age) * (0.5 + d), 0.55 * (1 - age), 1, a)

    def pack(self):
        if self.rows:
            return np.vstack(self.rows).astype("f4")


@lru_cache(None)
def chunks():
    rng = np.random.default_rng(42)
    pieces = []
    for j in range(129):
        r = rng.uniform
        # Irregular fractured footprint, short bevels and a planar cap.
        a = np.arange(6) * pi / 3 + r(-0.2, 0.2, 6)
        corner = np.stack((np.sin(a), np.zeros(6), np.cos(a)), 1) * r(0.78, 1.22, (6, 1))
        ring = np.stack([lerp(corner, np.roll(corner, -d, axis=0), 0.087) for d in (-1, 1)], 1).reshape(-1, 3)
        p = ring[None] * np.array([0, 0.81, 0.94, 1, 0.946, 0.83, 0])[:, None, None]
        p[:, :, 1] = np.array([-0.97, -0.97, -0.79, 0.72, 0.93, 1.0, 1.0])[:, None]
        p[2:4] += r(-0.057, 0.057, p[2:4].shape)
        p = np.concatenate((p, p[:, :1]), axis=1)
        pieces.append(p)
    return pieces


def slab(m, i, center, size, R):
    q = chunks()[i] * size
    m.add(q @ R.T + center, 43, sin(71 * i), uv=q)


def _plume(m, origin, t, scale, kind):
    u = (np.arange(24) / 24 + t * 0.67) % 1
    drift = np.sin(9 * u - t * 4) * (0.042 + u * 0.09)
    centers = origin + scale * np.stack((drift, 1.16 * u, 0.06 * np.cos(7 * u)), 1)
    m.air.emit(centers, scale * (0.084 + 0.23 * u), 0.36 * (1 - u) * np.sin(pi * u), kind, u)


def steam(m, origin, t, scale=1):
    _plume(m, origin, t, scale, 2)


def stink_cloud(m, origin, t, scale=1):
    _plume(m, origin, t, scale, 4)


def sparkle(m, origin, t, scale=1):
    """Pulsing four-point glint that stays aligned to the camera."""
    m.air.emit(origin, scale * (0.14 + 0.08 * sin(10 * t)), 1, 5, t)


def emotion_icon(m, origin, kind="!", scale=1):
    """Camera-facing punctuation, droplet or thought bubble above a character."""
    kinds = {"!": 6, "sweat": 7, "thought": 8, "zzz": 9}
    if kind not in kinds:
        raise ValueError("Choose !, sweat, zzz or thought")
    m.air.emit(origin, 0.29 * scale, 1, kinds[kind], 0)


def steam_ribbon(m, origin, t, scale=1):
    """Two thin, curling filaments with continuous fade at the source and tip."""
    for phase in (0, pi):
        u = (np.arange(46) / 46 + 0.62 * t) % 1
        a = 9 * u - 3 * t + phase
        width = 0.044 + 0.071 * u
        centers = origin + scale * np.stack((width * np.sin(a), u, width * np.cos(a)), 1)
        m.air.emit(centers, scale * (0.041 + 0.047 * u), 0.48 * np.sin(pi * u) * (1 - u), 2, u)


def sparkle_glint(m, origin, t, scale=1):
    """A short starburst, brightest at impact and gone after 0.32 seconds."""
    if 0 <= t < 0.32:
        u = t / 0.32
        m.air.emit(origin, scale * (0.28 - 0.20 * u), 1 - u**2, 5, t)
