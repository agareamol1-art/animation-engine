# Punishment • 16.600–21.600 • frames 498–647

Start close on the seated king, looking slightly up toward his eyes. Keep the centreline of the throne behind his turban. Follow his rising shoulders, then widen down the carpet along the path of his order.

| Word | Time in seconds | Picture |
|---|---:|---|
| Yeh | 16.700 | Hold the shock from the verdict |
| badshah | 17.332 | Rise from the cushion as the camera lifts |
| krodhit | 17.774 | Red light swells and brows drop |
| Use | 18.595 | Point down the aisle and accelerate back |
| buri | 19.479 | Reveal the two sentries on either side of the scholar |
| mufassir | 20.363 | Centre his frightened face under the king |
| saza | 20.995 | Guards march him toward us |
| di | 21.374 | End with both grips and the prisoner in the foreground |

The order must be legible on mute. Look for a continuous line of action from the extended finger to the two hands restraining the scholar. Keep the king visible above the trio. Check the encoded clip for head, rim, feet and camera. Preserve the source track with engine music disabled.

## Review commands

Run from the engine root. The isolated shot has the king, the first interpreter and two instances of the guard rig. BADSHAH_SHOT selects those three designs for rim sampling since the second interpreter enters in the next shot. The full scene includes all four designs by default.

```bash
d=stories/badshah_ka_sapna
BADSHAH_SHOT=punishment .venv/bin/python -m engine render "$d" --shot punishment --quality draft
mv "$d/out/draft.mp4" "$d/out/punishment-draft.mp4"
.venv/bin/python -m engine sheet "$d/out/punishment-draft.mp4"
BADSHAH_SHOT=punishment .venv/bin/python -m engine check "$d" --video "$d/out/punishment-draft.mp4"
```

The edit uses 2,415 frames at 30 fps. The final spoken word ends at 78.000. Hold the invitation through frame 2414. The engine trims to the frame boundary and fades the last 50 ms of the soundtrack.

## Approval frames

```bash
.venv/bin/python -m engine still stories/badshah_ka_sapna --at 3.1 6.9 29.4 39.17 79.5
```

The dream still catches “daant” just before the break. The darbar frames the first scholar with the scroll, and the elder opens his palms on “mubarak”. The two sides meet under a single SACH inscription. The final frame shows the callout during the caption-free music tail.
