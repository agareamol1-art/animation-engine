from dataclasses import dataclass, field

import numpy as np
from scipy.spatial.transform import Rotation

from ..core import roll, rot, smooth, unit, up
from ..lighting import SUNS


@dataclass
class Shot:
    name: str
    start: float
    keys: list
    light: str = "noon"
    shadow: tuple = ((0, 0, 0), 24)
    sd: float = 0.145
    fast: tuple = ()
    rush: tuple = ()
    rim: float = 1.0
    spline: object = field(init=False, repr=False)

    def __post_init__(self):
        if self.light not in SUNS or self.shadow[1] <= 0 or self.sd <= 0:
            raise ValueError(f"{self.name}: invalid light, shadow size or smoothing")
        rows = []
        for t, p, q, f, *b in self.keys:
            d = np.asarray(q) - p
            if np.linalg.norm(d[[0, 2]]) < 1e-8 or not 0 < f < 180:
                raise ValueError("Aim away from the vertical camera axis and use 0 < FOV < 180")
            rows.append([t, *p, *unit(d), np.linalg.norm(d), f, b[0] if b else 0])
        self.spline = smooth(rows, self.sd)


def project(a):
    eye = a[:3]
    direction = unit(a[3:6])
    focus, fov, bank = a[6:9]
    right = unit(np.cross(direction, up))
    basis = np.column_stack((right, np.cross(right, direction), -direction)) @ roll(np.deg2rad(bank))
    view = np.eye(4)
    view[:3, :3] = basis.T
    view[:3, 3] = -basis.T @ eye
    lens = np.tan(np.deg2rad(fov / 2))
    near, far = 0.06, 900
    proj = np.array(
        [
            [16 / 9 / lens, 0, 0, 0],
            [0, 1 / lens, 0, 0],
            [0, 0, -(far + near) / (far - near), -2 * near * far / (far - near)],
            [0, 0, -1, 0],
        ]
    )
    return eye, basis, lens, proj @ view, focus


def metrics(shot, t):
    spline = shot.spline
    data = spline(t)
    vel, acc, jerk = (np.linalg.norm(spline(t, i)[:, :3], axis=1) for i in [1, 2, 3])
    rotation = Rotation.from_matrix(np.stack([project(a)[1] for a in data]))
    steps = np.rad2deg((rotation[1:] * rotation[:-1].inv()).magnitude()) if len(t) > 1 else np.zeros(1)

    def isolated(x):
        return max(0.0, np.max(x[1:-1] - np.maximum(x[2:], x[:-2]))) if len(x) > 2 else 0.0

    return dict(
        distance_H=np.linalg.norm(np.diff(data[:, :3], axis=0), axis=1).sum(),
        speed=max(vel),
        acceleration=max(acc),
        jerk=max(jerk),
        rotation_step_degrees=max(steps),
        isolated_rotation_deg=isolated(steps),
        isolated_jerk_pct=100 * isolated(jerk) / max(1e-8, max(jerk)),
    )


def _move(name, start, duration, path, fov, options, ease=lambda u: u * u * (3 - 2 * u)):
    if duration <= 0:
        raise ValueError("Camera moves need a positive duration")
    # Sample the ease before smoothing. The normal 145 ms filter swallows short pans.
    options.setdefault("sd", min(0.09, duration * 0.05))
    keys = [(start + u * duration, *path(ease(u)), fov) for u in np.linspace(0, 1, 61)]
    return Shot(name, start, keys, **options)


def push_in(name, start, duration, eye, aim, distance, fov=50, **options):
    """Dolly toward a fixed target by distance world units."""
    eye = np.asarray(eye)
    delta = np.asarray(aim) - eye
    if not 0 < distance < np.linalg.norm(delta):
        raise ValueError("Push distance must stop before the target")
    travel = unit(delta) * distance
    return _move(name, start, duration, lambda u: (eye + travel * u, aim), fov, options)


def crane_up(name, start, duration, eye, aim, height, fov=50, **options):
    """Lift the camera while keeping the subject in frame."""
    if height <= 0:
        raise ValueError("Crane height must be positive")
    eye = np.asarray(eye)
    return _move(name, start, duration, lambda u: (eye + up * height * u, aim), fov, options)


def whip_pan(name, start, eye, aim, angle, duration=0.30, fov=50, **options):
    """Ease through a signed yaw in radians, retaining focus distance."""
    if not 0.25 <= duration <= 0.40:
        raise ValueError("Whip pans take 0.25–0.40 seconds")
    eye = np.asarray(eye)
    delta = np.asarray(aim) - eye
    options.setdefault("rush", ((start, start + duration),))

    # Constant angular speed through the middle avoids a one-frame rotation spike.
    def ramp(u):
        x = min(u, 1 - u)
        travel = (2.5 * x**2 if x < 0.2 else x - 0.1) / 0.8
        return travel if u < 0.5 else 1 - travel

    return _move(name, start, duration, lambda u: (eye, eye + rot(angle * u) @ delta), fov, options, ramp)


def orbit(name, start, duration, eye, aim, angle, fov=50, **options):
    """Orbit a fixed subject by a signed yaw in radians."""
    aim = np.asarray(aim)
    offset = np.asarray(eye) - aim
    return _move(name, start, duration, lambda u: (aim + rot(angle * u) @ offset, aim), fov, options)


def cutaway_pan(name, start, duration, eye, aim, height, fov=50, **options):
    """Track up or down through successive floors at constant focus."""
    eye, aim = np.asarray(eye), np.asarray(aim)
    travel = up * height
    return _move(name, start, duration, lambda u: (eye + travel * u, aim + travel * u), fov, options)
