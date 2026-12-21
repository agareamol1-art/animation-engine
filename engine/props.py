"""Diegetic props. Local +Z faces the viewer and Y is up."""

from math import cos, pi, sin

import numpy as np

from .core import V, contact_shadow, eye3, rot, sat, tilt, up
from .textures import panel, signboard_texture


def signboard(m, center, text, size=(3, 1), R=eye3, background="#164550", foreground="#fff1bd"):
    w, h = size
    face = signboard_texture(text, background, foreground, w / h)
    m.box(center, (w, h, 0.09), 44, R=R)
    panel(m, center + R[:, 2] * 0.046, size, face, R)


def chalkboard_math(m, center, text, size=(2.6, 1.4), R=eye3):
    """A wood-framed slate with a chalk tray. Use newline-separated equations."""
    w, h = size
    center = np.asarray(center)
    frame = min(w, h) * 0.062
    face = signboard_texture(text, "#163932", "#fffae2", w / h, False)
    m.box(center, (w + 2 * frame, h + 2 * frame, 0.1), 44, R=R)
    panel(m, center + R[:, 2] * 0.052, size, face, R)
    tray = center + R @ V(0, -h / 2 - frame / 2, 0.095)
    m.box(tray, (w + 2 * frame, frame, 0.2), 44, R=R)
    m.box(tray + R @ V(w * 0.27, frame * 0.73, 0.02), (w * 0.12, frame * 0.46, 0.038), 13, R=R)


def balance_scale(m, base, angle=0, scale=1, yaw=0):
    """Return the two level pan centers for placing items. Positive angle raises the right pan."""
    base = np.asarray(base)
    axis = rot(yaw)
    pivot = base + up * (1.37 * scale)
    beam = axis @ V(cos(angle), sin(angle), 0) * (0.87 * scale)
    contact_shadow(m, base, 0.54 * scale)
    m.shape(
        base,
        scale * V(0.38, 0.38, 0.31, 0.14, 0.11, 0.001),
        scale * V(0, 0.065, 0.12, 0.15, 0.24, 0.24),
        48,
    )
    m.rod(base, pivot, 0.054 * scale, 48)
    m.rod(pivot - beam, pivot + beam, 0.042 * scale, 48)
    m.ball(pivot, 0.115 * scale, 48)
    m.ball(pivot + axis[:, 2] * (0.092 * scale), 0.052 * scale, 59)
    pans = []
    for side in (-1, 1):
        hook = pivot + side * beam
        pan = hook - up * (0.75 * scale)
        m.ball(hook, 0.067 * scale, 48)
        for a in (pi, pi / 3, -pi / 3):
            m.rod(hook, pan + axis @ V(0.34 * sin(a), 0.085, 0.34 * cos(a)) * scale, 0.012 * scale, 48)
        m.shape(
            pan,
            scale * V(0.001, 0.22, 0.34, 0.35, 0.33, 0.2, 0.001),
            scale * V(-0.04, -0.035, 0.056, 0.097, 0.1, 0, 0),
            48,
        )
        pans.append(pan)
    return tuple(pans)


def flip_calendar(m, center, current, following, progress=0, scale=1, R=eye3):
    """Turn one leaf about the binding. Progress runs from 0 to 1."""
    center = np.asarray(center)
    w, h = scale, scale * 0.86
    m.box(center, (1.09 * w, 1.28 * h, 0.09 * scale), 32, R=R)
    page = center + R @ V(0, -0.067, 0.05) * scale
    hinge = page + R @ V(0, h / 2, 0.014 * scale)
    for side in (-1, 1):
        m.ball(hinge + R @ V(side * 0.31, 0.041, 0) * scale, scale * V(0.038, 0.115, 0.039), 48, R=R)

    def leaf(label, origin, axis):
        face = signboard_texture(str(label), "#fff1cd", "#9a1836", w / h, False)
        panel(m, origin, (w, h), face, axis)

    leaf(following, page, R)
    # Carry the leaf over the spine and down behind the backing board.
    if progress < 1:
        angle = 2 * pi * sat(progress)
        axis = R @ tilt(-angle)
        pivot = hinge - R[:, 2] * (0.13 * scale * sat(angle / pi - 0.5))
        origin = pivot - axis[:, 1] * h / 2
        if cos(angle) < 0:
            m.box(origin, (w, h, 0.006 * scale), 57, R=axis)
        else:
            leaf(current, origin, axis)


def wireframe_hologram(m, base, t, scale=1):
    """A rotating luminous lattice above a physical projector."""
    base = np.asarray(base)
    contact_shadow(m, base, scale * 0.58)
    m.shape(base, scale * V(0.46, 0.46, 0.39, 0.001), scale * V(0, 0.08, 0.15, 0.15), 35)
    m.ball(base + up * scale * 0.15, scale * V(0.33, 0.027, 0.33), 1001)
    axis = rot(1.6 * t) @ tilt(0.31)
    center = base + up * (0.87 + 0.046 * sin(3 * t)) * scale
    for i in range(3):
        for j in (-1, 0, 1):
            for k in (-1, 0, 1):
                a, b = (center + axis @ np.roll(V(d, j, k), i) * (0.32 * scale) for d in (-1, 1))
                m.rod(a, b, 0.009 * scale, 1001, n=6)
