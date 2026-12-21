"""Synthetic cues for a fast GL, font and timing smoke test."""

from engine.audit import cue_sheet
from engine.camera import cutaway_pan, orbit, push_in
from engine.core import V, contact_shadow, ease
from engine.effects import emotion_icon, sparkle_glint, steam_ribbon
from engine.props import (
    before_after_clean,
    cutaway_building,
    hindi_signboard,
    stamp_slam,
    sticky_note_label,
    stopwatch_timer,
)
from engine.scene import Scene

timer, stains, wipe, note, stamp, tea, nap = cue_sheet(__file__)


def world(m):
    cutaway_building(m, (0, 0, 0))
    hindi_signboard(m, (0, 5.0, -0.6), "टिंकू की दुकान", "TINKU MOTORS", (2.7, 1.35))
    m.box((0, 1, -0.22), (2.7, 1.47, 0.18), 35)
    m.shape(V(0, 0, 0.32), [0.12, 0.16, 0.14, 0.001], [0, 0.25, 0.25, 0.24], 58)
    contact_shadow(m, (0, 0, 0.32), 0.21)


def animate(m, t):
    stopwatch_timer(m, (0, 3.3, 0.16), t - timer.start, scale=1.12)
    before_after_clean(m, (0, 2.49, 0), ease(wipe.start, wipe.start + 1, t), (2.48, 0.68))
    sparkle_glint(m, (1.14, 2.52, 0.1), t - wipe.start - 0.97)
    sticky_note_label(m, (0, 1.36, -0.13), "जंग छिपाई नहीं", t - note.start, (2.2, 0.51))
    stamp_slam(m, (0, 0.65, -0.13), "SEALED", t - stamp.start, (1.86, 0.49))
    if t >= tea.start:
        steam_ribbon(m, (0, 0.25, 0.32), t - tea.start, 0.87)
    if t >= nap.start:
        emotion_icon(m, (0.64, 0.34, 0.5), "zzz", 1.2)


shots = [
    orbit("dial", 0, stains.start, (0.33, 3.3, 2.7), (0, 3.3, 0), -0.3, light="morning"),
    cutaway_pan(
        "wipe", stains.start, note.start - stains.start, (0, 3.3, 6), (0, 3.1, 0), -1, light="conflict_dark"
    ),
    push_in("seal", note.start, tea.start - note.start, (0, 1, 6), (0, 1, 0), 1.2, light="conflict_dark"),
    push_in("shop", tea.start, 3, (0, 3.6, 8.7), (0, 3, 0), 1, light="golden_hour"),
]
scene = Scene(10.5, shots, world, animate)
