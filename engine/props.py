"""Diegetic props. Local +Z faces the viewer and Y is up."""

from math import cos, pi, sin

import numpy as np

from .core import V, contact_shadow, ease, eye3, roll, rot, sat, tilt, up
from .textures import panel, signboard_texture, weathered_texture


def signboard(m, center, text, size=(3, 1), R=eye3, background="#164550", foreground="#fff1bd"):
    w, h = size
    face = signboard_texture(text, background, foreground, w / h)
    m.box(center, (w, h, 0.09), 44, R=R)
    panel(m, center + R[:, 2] * 0.046, size, face, R, lettering=True)


def chalkboard_math(m, center, text, size=(2.6, 1.4), R=eye3):
    """A wood-framed slate with a chalk tray. Use newline-separated equations."""
    w, h = size
    center = np.asarray(center)
    frame = min(w, h) * 0.062
    face = signboard_texture(text, "#163932", "#fffae2", w / h, False)
    m.box(center, (w + 2 * frame, h + 2 * frame, 0.1), 44, R=R)
    panel(m, center + R[:, 2] * 0.052, size, face, R, lettering=True)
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
        panel(m, origin, (w, h), face, axis, lettering=True)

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


def hindi_signboard(m, center, hindi, english="", size=(3, 1), R=eye3, **colors):
    """Use one shaped Hindi line and an optional English line on the same board."""
    text = f"{hindi}\n{english}" if english else hindi
    signboard(m, center, text, size, R, **colors)


def stopwatch_timer(m, center, elapsed, scale=1, R=eye3):
    """Snap in at elapsed zero, tick in tenths and stop at 2.0 seconds."""
    if elapsed < 0:
        return
    tick = min(20, max(1, int(elapsed * 10 + 1e-8)))
    size = scale * (0.68 + 0.42 * ease(0, 0.08, elapsed) - 0.10 * ease(0.08, 0.16, elapsed))

    def point(x, y, z):
        return center + R @ V(x, y, z) * size

    m.shape(
        center,
        size * V(0, 0.5, 0.5, 0.46, 0),
        size * V(-0.1, -0.1, 0.07, 0.11, 0.11),
        48,
        R=R @ tilt(pi / 2),
        n=49,
    )
    m.rod(point(0, 0.46, 0), point(0, 0.58, 0), size * 0.064, 48)
    m.box(point(0, 0.59, 0), size * V(0.21, 0.09, 0.14), 32, R=R)
    m.ball(point(0, 0, 0.11), size * V(0.44, 0.44, 0.027), 35, R=R, n=49, m=25)
    for i in range(20):
        angle = pi * i / 10
        mark = point(0.38 * sin(angle), 0.38 * cos(angle), 0.138)
        m.box(
            mark,
            size * V(0.029, 0.087 if i % 5 == 0 else 0.048, 0.012),
            46 if i < tick else 13,
            R=R @ roll(-angle),
        )
    dial = signboard_texture(
        f"{tick / 10:.1f}s", "#af1729" if tick == 20 else "#102036", "#fff6cc", 2, False
    )
    panel(m, point(0, 0, 0.141), size * V(0.62, 0.31), dial, R, lettering=True)
    return tick / 10


def sticky_note_label(m, center, text, elapsed, size=(1.4, 0.55), R=eye3):
    """Slap a bilingual paper label onto the local +Z surface at center."""
    if elapsed < 0:
        return
    u = 1 - ease(0, 0.14, elapsed)
    axis = R @ roll(0.29 * u) @ tilt(-0.36 * u)
    origin = center + R @ V(-0.21 * u, 0.42 * u, 0.012 + 0.88 * u)
    w, h = size
    m.box(origin, (w, h, 0.018), 31, R=axis)
    paper = signboard_texture(text, "#ffe277", "#392033", w / h, False)
    panel(m, origin + axis[:, 2] * 0.01, size, paper, axis, lettering=True)


def stamp_slam(m, center, text, elapsed, size=(1.5, 0.52), R=eye3):
    """Approach during the 0.18 s before impact, then leave a printed seal."""
    if elapsed < -0.18:
        return
    center = np.asarray(center)
    w, h = size
    if elapsed >= 0:
        ink = signboard_texture(text, "#fff0d3", "#ae1324", w / h)
        panel(m, center + R[:, 2] * 0.004, size, ink, R, lettering=True)
    if elapsed < 0.28:
        lift = 1 - ease(-0.18, 0, elapsed) + ease(0, 0.28, elapsed)
        base = center + R @ V(1.35 * w * ease(0, 0.28, elapsed), 0, 0.065 + lift * h * 1.8)
        m.box(base, (w, h, 0.12), 32, R=R)
        m.box(base + R[:, 2] * 0.11, (w * 1.04, h * 1.09, 0.12), 44, R=R)
        m.shape(
            base,
            h * V(0.34, 0.18, 0.23, 0.45, 0.38, 0),
            0.17 + h * V(0, 0.26, 0.53, 0.8, 1.04, 1.13),
            44,
            R=R @ tilt(pi / 2),
        )


def before_after_clean(m, center, progress, size=(2, 1), R=eye3):
    """Wipe three tea rings and grime off a panel from left to right."""
    w, h = size
    u = sat(progress)
    m.box(center, (w, h, 0.06), 1002, u, R)
    if 0 < u < 1:
        point = center + R @ V((u - 0.5) * w, 0.18 * h, 0.044)
        m.air.emit(point, 0.24 * h, sin(pi * u), 5, u)


def cutaway_building(m, base, floors=3, scale=1, yaw=0):
    """Open-front rooms with tiled floors. Return their floor centers for staging."""
    axis = rot(yaw)
    base = np.asarray(base)
    if floors < 1:
        raise ValueError("A cutaway needs at least one storey")
    centers = []
    for j in range(floors):
        floor = base + up * (j * 2 * scale)
        centers.append(floor)
        m.box(floor - up * (0.07 * scale), scale * V(3.2, 0.14, 1.65), 44, R=axis)
        panel(
            m,
            floor + up * (0.002 * scale),
            scale * V(3, 1.5),
            weathered_texture("tile"),
            axis @ tilt(-pi / 2),
        )
        panel(m, floor + axis @ V(0, 1, -0.75) * scale, scale * V(3, 2), weathered_texture("plaster"), axis)
        for side in (-1, 1):
            m.box(floor + axis @ V(1.54 * side, 1, 0) * scale, scale * V(0.12, 2, 1.62), 38, R=axis)
    m.box(base + up * (2 * floors * scale), scale * V(3.3, 0.16, 1.75), 32, R=axis)
    return centers
