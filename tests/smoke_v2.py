"""Run from the checkout with python -m tests.smoke_v2. No voice or network required."""

from math import pi
from pathlib import Path

import numpy as np

from engine.audit import audit, read_story
from engine.camera import crane_up, push_in, whip_pan
from engine.characters import CharacterSpec, V2_EXPRESSIONS, _material, _skull, pose
from engine.core import V, eye3, tilt, up
from engine.effects import emotion_icon, sparkle, steam, stink_cloud
from engine.props import balance_scale, chalkboard_math, flip_calendar, signboard, wireframe_hologram
from engine.renderer import Renderer
from engine.review import save
from engine.scene import Scene
from engine.textures import panel, weathered_texture

hero = CharacterSpec("Meera", "swept", skin="#edab76", body="#077e82", clothes="#ffba45", toon=True)


def world(m):
    panel(m, (0, 0, 0), (12, 12), weathered_texture("tile"), tilt(-pi / 2), (3, 6))
    panel(m, (0, 3, -1.5), (12, 8), weathered_texture("plaster"), repeat=(2, 2))
    panel(m, (0, 0.65, -1.48), (12, 1.3), weathered_texture("brick"), repeat=(4, 1))
    for side in (-1, 1):
        m.box((side * 2.28, 3, -1.2), (0.26, 6, 0.42), 44)
    signboard(m, (0, 5.76, -1.25), "मसाला चाय  •  CHAI", (4.2, 0.88))
    chalkboard_math(m, (-0.68, 4.34, -1.24), "₹20 × 5 = ₹100", size=(2.55, 1.18))
    m.box((1.1, 1.95, -1), (1.88, 0.12, 0.86), 44)
    m.shape(V(0.55, 2.01, -0.88), [0.093, 0.145, 0.128, 0.001], [0, 0.25, 0.25, 0.24], 58)


def animate(m, t):
    if m.shot == "faces":
        m.box((0, 3, -0.57), (7, 8, 0.05), 35)
        for i, name in enumerate(V2_EXPRESSIONS):
            head = V((i % 3 - 1) * 1.18, 2.85 + (1.5 - i // 3) * 1.48, 0)
            who, slot = _material(m, hero, name)
            _skull(m, head, eye3, who, hero, slot)
        for x, kind in zip((-1.18, 0, 1.18), ("!", "sweat", "thought")):
            emotion_icon(m, (x, 5.91, 0), kind)
        return
    pose(m, t, hero, V(-0.84, 0, 0), turn=0.21, expression="shocked")
    emotion_icon(m, (-0.1, 3.12, 0.18))
    flip_calendar(m, (1.38, 4.33, -1.14), 14, 15, t / 6, scale=1.2)
    wireframe_hologram(m, (1.45, 2.01, -0.98), t, 0.87)
    steam(m, (0.55, 2.26, -0.88), t)
    left, right = balance_scale(m, (0.76, 0, 0.4), angle=0.23, scale=0.86)
    for j in range(4):
        m.ball(left + up * (0.04 + j * 0.059), (0.14, 0.042, 0.14), 48)
    m.ball(right + up * 0.1, (0.15, 0.12, 0.15), 58, 1)
    stink_cloud(m, right + up * 0.16, t, 0.98)
    sparkle(m, left + V(-0.11, 0.29, 0.18), t)


def smoke():
    target = (0, 2.83, 0)
    shots = [
        push_in("shop", 0, 1.5, (0, 3.9, 9.7), target, 1, 44, light="morning"),
        whip_pan("turn", 1.5, (0, 3.8, 8.7), target, 1.2, light="conflict_dark"),
        crane_up("faces", 1.8, 1.2, (0, 2.6, 8.5), target, 0.6, 44, light="golden_hour"),
    ]
    out = Path("out/v2")
    out.mkdir(parents=True, exist_ok=True)
    render_frames(Scene(3, shots, world, animate, cast=(hero,)), (), (21, 48, 72), out)
    folder = Path(__file__).with_name("sync_story")
    scenes, words = read_story(folder)
    if not audit(folder, scenes, words):
        raise RuntimeError("Failed smoke story audit")
    render_frames(scenes[""], words, (48, 120, 135, 180, 192, 273), out)


def render_frames(scene, words, frames, out):
    renderer = Renderer(scene, words=words)
    try:
        for frame in frames:
            image = renderer.draw(frame, still=True)
            error = renderer.ctx.error
            if error != "GL_NO_ERROR" or np.std(image) < 10:
                raise RuntimeError(f"Unusable frame {frame}, {error}")
            if renderer.current.name == "turn" or (words and frame in (135, 180)):
                print(f"Frame {frame}", error)
                continue
            path = out / (("sync-" if words else "") + renderer.current.name + ".png")
            save(path, image)
            print(path, error)
    finally:
        renderer.ctx.release()


if __name__ == "__main__":
    smoke()
