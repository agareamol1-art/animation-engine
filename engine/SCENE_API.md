# Writing a scene

Use Python 3.10+ and run `python -m pip install .` to install the package with its templates. For development, run `python -m pip install -r requirements.txt` and work from the checkout. Run `python -m engine doctor` in either case.

## First scene (legacy tutorial)

~~~sh
python -m engine new stories/trail --from quick-test
python -m engine still stories/trail --at 0 1.5 3
python -m engine render stories/trail --quality draft --shot clearing
python -m engine sheet stories/trail/out/draft.mp4
python -m engine check stories/trail --video stories/trail/out/draft.mp4
~~~

`new` preserves existing narration and notes, and refuses to replace a scene. Each folder needs `scene.py`, `voice.mp3` and UTF-8 `words.json`. Keep `story.md` and `brief.md` alongside them. Only run trusted scenes. The CLI executes their Python code.

This minimal example demonstrates the rig. For production, add the full timed plan and three-act shot schedule below. A unit is roughly one head width. +Y is up. At yaw zero, characters face +Z. Use radians for object rotations, degrees for camera FOV and bank, seconds for all times.

~~~python
import numpy as np
from engine.scene import Scene
from engine.camera import Shot
from engine.characters.presets import pip
from engine.animation import gesture, walk
from engine.environments import terrain, pine
from engine.core import V

def world(m):
    axis = np.linspace(-40, 40, 65)
    terrain(m, axis, axis, lambda x, z: 0)
    for x in range(-10, 11, 3):
        pine(m, V(x, 0, -4), 6, phase=x)

def animate(m, t):
    head, axes = walk(m, t, pip, V(-3, 0, 0), yaw=1.2, stride=.7,
                      turn=-.7, wave=gesture(t, 2.5, 4))
    m.air.breath(head, axes, t)
    m.air.snow(m.eye, t)

shot = Shot("clearing", 0, [
    (0, (-1, 2, 7), (-3, 1.8, 0), 55),
    (4.5, (6, 2.4, 7), (3.7, 2, 2.6), 53, -2)
], light="dawn", shadow=((0, 0, 0), 18))
scene = Scene(length=4.5, fps=30, shots=[shot], world=world, animate=animate,
              cast=(pip,), cues=[(1, "step"), (3.1, "chime")])
~~~

## Timing and files

- `Scene(length, shots, world, animate, cast=(), cues=(), fps=30, audio_start=0, music=1, signs=(), shader="")`. The renderer calls `world(m)` once, then `animate(m,t)` with a fresh mesh at each shutter sample. Add geometry in place. Use fixed seeds and functions of time so seeking works. Shutter samples can fall just outside a shot. `m.eye` and `m.shot` give the current camera position and shot name.
- Use scene time for every shot, key, effect and cue, including a second shot. Set `audio_start` to the offset in the supplied MP3 and word list. For example, `examples/avalanche` uses 34.6. Local time 1.4 is narration time 36.0. `--shot flight` renders the 261-frame flight alone. The following `freeze` runs through narration time 44.933.
- `words.json` is a list like `[{"w":"Hi!","s":0.1,"e":0.39}]` in recording seconds, ordered without overlaps. The caption pops at the nearest frame and can pair a short article with its noun. Fredoka Bold is bundled. The mixer pads short recordings and trims longer ones. Set `length` to cover the intended recording.
- Use `python -m engine voices` and `python -m engine voice stories/trail --text script.txt --speed 1.0`. Optional `--voice ID` and `--model NAME` select the voice and model. The default model is `eleven_multilingual_v2`. Use `--audio recording.wav` to transcribe a recording instead. Optional `--text` then supplies spellings in transcript order and must match its word count. These voice commands use ElevenLabs and read `ELEVENLABS_API_KEY` from the environment or `./.env`. The voice command sends the script or recording to the service and replaces the two narration files. Local rendering needs no key.
- Cue pairs accept `step`, `chime`, `pass`, `ski`, `wind`, `click`, `thump`, `crack` and `rumble`. Set `music=0` for effects and voice alone. Output uses a single raw frame stream, H.264 and 48 kHz stereo AAC.
- `still` accepts the exact end time for the last frame and writes frame-numbered PNGs and `out/grid.jpg`. `sheet` decodes the video and writes labelled `sheet.jpg` beside it. `draft`, `preview` and `final` write `out/<quality>.mp4` at 540×960, 1080×1920 and 2160×3840. A single-shot render uses the same filename. Scratch audio goes under `.cache` or `ENGINE_CACHE`.
- For a swap, export a dictionary such as `scene = {"pip": make(pip), "ren": make(ren)}` where `make` returns a Scene. Keep one actor and identical staging per variant. `still --at 2.4` makes the side-by-side grid. Render and check write under `out/pip` and `out/ren`. For `--video`, supply one variant's path and keep matching filenames in sibling folders.

## Camera and lights

`Shot(name, start, keys, light="noon", shadow=((0,0,0),24), sd=.145, fast=(), rush=(), rim=1)` starts at the nearest frame. The first shot starts at zero. Each ends at the next cut or scene end. Use unique names and at least two increasing keys `(time, eye, aim, vertical_fov[, bank])`. Avoid looking exactly straight up or down. For new stories, keep the camera moving through every beat. The focus distance follows the aim point.

The spline smooths position, direction, focus, lens and bank with a Gaussian of width `sd` seconds. Put extra keys beyond cuts to keep moving through them. `fast=((1,2),)` increases shutter samples over a fast move. `rush=((1.3,1.6),)` uses the highest count. `shadow=(center, half_extent)` sizes the static sun projection. A second map follows the focus. `light` selects `morning`, `conflict_dark`, `golden_hour`, `dawn`, `noon`, `dusk`, `night` or `alpine`. The sky and rim follow the lighting. `rim=0` disables the character edge light.

~~~python
from engine.camera import project, metrics
from engine.lighting import SUNS, sunlight
from engine.core import unit

frames = scene.frames("clearing")           # omit the name for all frames
active = scene.shot(15)
eye, basis, lens, vp, focus = project(active.spline(.5))
geometry = scene.geometry(.5, eye, active)
stats = metrics(active, np.array(frames) / scene.fps)
shadow_matrix = sunlight(V(0,0,0), 18, unit(V(*SUNS["noon"][0])), snap=2048)
~~~

## Author a voice-synced scene

Read [STYLE_BIBLE.md](../STYLE_BIBLE.md) before the brief. Use the required
`Start | Voice | Visual | Motion` table, one row per one or two phrases. Use
`Format: parable` for the parable pacing rules. An omitted format uses business
thresholds. The [test brief](../tests/sync_story/brief.md) and [matching
scene](../tests/sync_story/scene.py) illustrate how to drive a shot and its
props from the same table.

~~~sh
python3 scripts/audit_story.py stories/my-short
python3 -m engine still stories/my-short --at 0 1.5 3
~~~

Run with the project's Python dependencies installed. Both commands execute
trusted scene code. The audit returns 1 on failure and creates no GL context.
The CLI checks the full plan even for a single shot before `still` or `render`.
The original Badshah scene and bundled examples, including unmodified tutorial
copies, receive advisory findings in the CLI. The standalone audit stays strict.
Check every variant. The audit compares transcript coverage, cue starts, duration,
beat counts, moving camera key intervals, declared prop motion, ordered shot
lights and actual font shaping. Use frame review to verify semantic matches,
prop activity, expression, composition and the hook.

~~~python
from engine.audit import cue_sheet
from engine.camera import orbit, cutaway_pan
from engine.core import ease
from engine.effects import steam_ribbon, sparkle_glint, emotion_icon
from engine.props import (before_after_clean, cutaway_building, hindi_signboard,
                          stamp_slam, sticky_note_label, stopwatch_timer)

beats = cue_sheet(__file__)  # immutable rows with start, voice, visual and motion
# This excerpt uses the seven rows from tests/sync_story/brief.md.
timer, stains, wipe, note, stamp, tea, nap = beats
dial = orbit("dial", 0, stains.start, (0, 3, 3), (0, 3, 0), angle=.32, light="morning")
descent = cutaway_pan("rooms", stains.start, note.start - stains.start,
                      (0, 3, 6), (0, 3, 0), height=-2, light="conflict_dark")

def world(m):
    floors = cutaway_building(m, (0, 0, 0), floors=3)
    hindi_signboard(m, (0, 5, 0), "चाय", "CHAI")

def animate(m, t):
    stopwatch_timer(m, (0, 3.3, .1), t - timer.start)
    before_after_clean(m, (0, 2.45, 0), ease(wipe.start, wipe.start + 1, t))
    sparkle_glint(m, (1, 2.45, .1), t - wipe.start - 1)
    sticky_note_label(m, (0, 1.5, 0), "जंग छिपाई नहीं", t - note.start)
    stamp_slam(m, (0, .8, 0), "REGISTERED", t - stamp.start)
    if t >= tea.start:
        steam_ribbon(m, (0, 0, .3), t - tea.start)
    if t >= nap.start:
        emotion_icon(m, (.6, .4, .5), "zzz")
~~~

`orbit` takes radians. `cutaway_pan` translates the camera and target together
by signed height. The cutaway returns the floor centers. The timer snaps in
at zero, displays 0.1–2.0 s and holds at 2.0. The note starts moving at zero.
The stamp approaches for 0.18 s before zero, strikes at zero and leaves the
seal behind. Pass the local +Z surface point as center and its rotation as
`R`. The wipe takes normalized progress and material 1002. The glint lasts
0.32 s. Use time-dependent helpers in `animate` and give every timing argument
in seconds relative to the cue unless it specifies progress.

## V2 visual and camera helpers

Apply [STYLE_BIBLE.md](../STYLE_BIBLE.md) to all new briefs and scenes. From a checkout run `python -m tests.smoke_v2` to render the shop and expression sheet in `out/v2/` and test the transition between them. See [the smoke scene](../tests/smoke_v2.py) for the complete staging.

### Camera

Each helper returns a regular `Shot` and accepts shot options such as `light`, `shadow`, `rim` and `sd`. Start the next shot at the end of the move. As with other keys, the renderer smooths the endpoints. The whip defaults to 0.30 seconds, accepts 0.25–0.40 seconds and enables rush sampling. Its signed yaw is in radians. Use world units for push distance and crane height.

~~~python
from math import pi
from engine.camera import push_in, whip_pan, crane_up

shots = [
    push_in("setup", 0, 1.5, (0, 2, 7), (0, 2, 0), distance=2, light="morning"),
    whip_pan("turn", 1.5, (0, 2, 5), (0, 2, 0), angle=pi/2, light="conflict_dark"),
    crane_up("reveal", 1.8, 2, (0, 2, 5), (-5, 2, 5), height=3, light="golden_hour"),
]
~~~

### Set dressing and action

~~~python
from math import pi
from engine.characters import CharacterSpec, pose
from engine.core import V, contact_shadow, ease, tilt, up
from engine.effects import steam, sparkle, stink_cloud, emotion_icon
from engine.props import signboard, balance_scale, chalkboard_math, flip_calendar, wireframe_hologram
from engine.textures import panel, weathered_texture, signboard_texture

hero = CharacterSpec("Owner", style="swept", expression="happy", toon=True)

def world(m):
    panel(m, (0, 3, -2), (12, 6), weathered_texture("plaster", seed=7))
    panel(m, (0, 0, 0), (12, 8), weathered_texture("tile"), tilt(-pi/2), repeat=(3, 4))
    signboard(m, (0, 5, -1.9), "चाय • CHAI", size=(3, 1))
    chalkboard_math(m, (-1, 3.4, -1.9), "₹20 × 5 = ₹100")
    contact_shadow(m, (0, 0, 1), radius=.23)
    m.ball(V(0, .16, 1), .16, 48)

def animate(m, t):
    head, axes = pose(m, t, hero, V(-1, 0, 0), expression="thinking" if t < 1 else "proud")
    emotion_icon(m, head + V(.65, .45, 0), "thought" if t < 1 else "!")
    flip_calendar(m, (1.3, 3.4, -1.9), 14, 15, progress=ease(.4, .9, t))
    left, right = balance_scale(m, (1, 0, 0), angle=.26 * ease(.5, 1.1, t))
    m.ball(left + .13 * up, .13, 48)
    sparkle(m, left + .32 * up, t)
    steam(m, right, t)
    stink_cloud(m, V(2, .8, -1), t)
    wireframe_hologram(m, (-2, 0, -1), t)
~~~

- `panel` faces local +Z. It accepts a cached 1024 × 512 RGB array from `weathered_texture` (`plaster`, `brick`, `tile`) or `signboard_texture(text, background, foreground, aspect, border)`. Set aspect to the physical width divided by height. Treat cached arrays as read-only. Signs support newlines, mixed English and Hindi, and ₹. Hindi shaping uses bundled Noto Sans Devanagari Bold and a Pillow build with libraqm. Materials 1000 and 1001 are reserved for panels and holograms.
- Choose `happy`, `shocked`, `angry`, `sweat`, `smirk`, `crying`, `worried`, `proud`, `dizzy`, `eyes_wide`, `talking` or `thinking` on any costume. These faces enable the dark outline. Set `toon=True` to retain it when switching back to an older expression. The talking mouth cycles with scene time.
- A scale returns both pan centers. Positive angles raise the right pan. Calendar progress runs from 0 to 1. The scale and hologram add their own soft base shadows. Use `contact_shadow` at the surface below other props, up to 24 explicit shadows across world and animation per frame. Character foot shadows work on the new textured floors automatically.
- Call the four effects inside `animate`. They accept an optional `scale`. Icon choices are `"!"`, `"sweat"`, `"zzz"` and `"thought"`.

## Cast and movement

`engine.characters.presets` exports `dew`, `pip`, `ren`, `skier`, `guest`, `fur`, `gunner`, `mayor`, `owner`, `waiter`, `baker`, `driver`, `flat`, `bowler` and `brim`. Use the same spec in `cast` and in the animation. Give repeated actors unique `id` strings for contacts.

~~~python
from engine.characters import CharacterSpec, pose
from engine.animation import steps, turn, walk, gesture
from engine.core import rot

hero = CharacterSpec("Jo", style="knit", skin="#ffe1c1", body="#327971",
                     clothes="#ffe487", hair="#251728", hat="#ea632d",
                     cheek="#ed8076", eyes="#160f23", mouth="#231224",
                     ratio=1.07, band=(1.03,1.11), expression="smile")

def animate(m, t):
    angle = turn(t, 1, 2, -.3, .4)
    head, axes = pose(m, t, hero, V(0,0,0), turn=angle, nod=.1, id="guide")
    walk(m, t, pip, V(-3,0,-1), yaw=.6, stride=.93, cadence=3.4,
         running=True, wave=gesture(t, .5, 1.5), id="runner")
    feet = steps(t*2, lambda j,d: V(.17*d, .2*j, .65*j), heading=lambda j: 0)
    pose(m, t, hero, V(0,.4*t,1.3*t), feet=feet, id="climber")
~~~

- Custom styles are `plain`, `curl`, `knit` and `swept`. Each uses the applicable colors for its trim, cap or hair. The original winter costumes have their own painted details. `ratio` controls bare skull width/height. `band` sets its independent check limits. Expressions include `neutral`, `smile`, `surprised`, `squint`, `determined`, `blink` and `sad`. Pass `expression="blink"` on a pose to override the default. The older costumes have a smaller set of custom expressions.
- `pose(m,t,spec,o,yaw=0,turn=0,nod=0,lean=0,bank=0,feet=None,bob=0,hands=None,id=None,expression=None)` returns the head center and orientation. `o` is on the ground. `hands` holds two optional world positions in side order −1 then +1. `feet` takes two `(heel, plant_id[, rotation])` tuples. Use `None` for a swinging foot's plant ID.
- `walk` takes a fixed origin and yaw, stride in world units and cadence in steps/second. It supplies hands, feet, bob, lean and bank. `steps(phase,at,heading=None,contact=1)` evaluates a custom route with `at(step_number,side)` and optional yaw per step. Allow adjacent steps outside the shot. `turn` eases between angles and `gesture` returns a 0–1–0 envelope.
- For a custom winter pose, import these helpers from `engine.characters`. For example, `outfit(m,hip,B,head,H,skier,"surprised")` draws torso and head, `mitten(m,hand,elbow,1,B)` adds a glove and `fringe(m,ribbon,B,hip,12,0)` adds tassels to a local N×2×3 strip. `B` and `H` are rotation matrices. `head_form()` returns the cached sculpt, UVs and cheek falloff. Treat cached arrays as read-only.
- Append `(heel,toe)` to `m.soles` for contact shadows on custom rigs. Append `("actor",side,plant_id,heel,toe)` to `m.contacts` only during a plant. Positions must come from the posed rig in world space. Keep the ID unchanged until lift-off.

## World and effects

Use these builders with a mesh `m`. The tower origin is the top deck and the bridge origin is the middle of the walking surface. Houses return the chimney position.

~~~python
from engine.environments import terrain, pine, bank, house, tower, bridge, frost, lantern, bell
from engine.effects import Air, chunks, slab
from engine.core import rot

def world(m):
    a = np.linspace(-60,60,101)
    terrain(m, a, a, lambda x,z: .01*x**2)
    pine(m, V(4,0,1), 5, phase=.8)
    bank(m, V(4,0,1), (2,.6,1))
    top = house(m, V(0,0,-10), w=8, h=7, c=.7, shop=True)
    tower(m, V(-12,12,-10))
    bridge(m, V(0,0,14))
    frost(m, top, .4)
    lantern(m, V(2,2,2))
    bell(m, V(3,3,3), wool=True)

def particles(m, t, head, axes):
    fx = m.air                         # the renderer supplies Air()
    fx.snow(m.eye, t, count=500, span=16)
    fx.breath(head, axes, t)
    fx.smoke(V(1,4,0), t, r=1)
    fx.powder(V(0,0,0), t-1, size=1.2)
    fx.emit(V(0,1,0), .1, .7, 0, .3)   # center, radius, opacity, kind, noise seed
    slab(m, 3 % len(chunks()), V(1,.4,0), V(.4,.1,.2), rot(t))
    particles = fx.pack()              # N×7 float32 array or None
~~~

`Air.emit` also takes N×3 centers and broadcastable arrays. Kinds 0–3 mean flakes, powder, steam and smoke. `powder` takes normalized age in [0,1). The scene may update `m.uniforms` with `flash` (intensity), `burst` (world position), `tm` (shader clock), `normalBlend` or `glint`. Optional `Scene(shader=...)` takes trusted GLSL defining `deform(inout vec3 p,inout vec3 n)` for terrain and `paint(inout vec3 col,int k,vec3 p,vec3 n,float nl,float a,float grit)` for surfaces. See the flight's `slope.glsl` for both hooks.

## Geometry reference

~~~python
from engine.core import (Mesh, V, up, eye3, rot, tilt, roll, align, unit, ease, lerp,
                         sat, smooth, lathe, normals, triangles, roundmesh)
m = Mesh()
o = V(0,0,0)
R = rot(.2) @ tilt(.3) @ roll(.4)
axis = align(unit(V(1,2,0)))            # local Y follows the supplied vector
point = lerp(o, up, ease(0,1,sat(.5)))
path = smooth([(0,0,0), (1,1,2)], .15) # first column is time, path(.5,1) gives velocity
q = lathe([.4,.4,.1], [0,1,2], 24)
n = normals(q, closed=True)
indices = triangles(3,24)
sphere = roundmesh(24,16)
m.add(q, 44, c=.3, n=n, uv=q)
m.ball(o, (.5,.7,.5), 24, R=R, n=16, m=10)
m.rod(o, up, .03, 35, n=12)
m.leg(o, V(.1,.5,0), up, -1, r=.03)
m.box(o, (2,.8,.2), 50, R=eye3)
m.shape(o, [.4,.4,.1], [0,1,2], 44, n=32, depth=.8)
buffers = m.pack()                     # vertices and indices, or None
~~~

`ball` takes radii. `box` takes full dimensions. `add` takes a rows×columns×3 surface and computes normals unless provided. `k` is the material number and `c` is its optional variation. Useful materials include 8 for limbs, 20 for terrain, 21 for mountains, 22 for bark, 23 for needles, 24 for snow, 25 for stone, 31 for cream, 32 for red, 34 for a lit window, 35 for navy, 38 for masonry, 43 for fragments, 44 for wood, 46 for warm light, 48 for brass and 49 for water. `signs=("LODGE","OPEN","CAFÉ")` supplies optional text for boxes 37 (along Z), 50 and 51 (along X).

## Review and pass criteria

`check` writes `out/checks.json` and `out/feet.json` and exits 1 on failure. A video can be the whole story or one shot with a unique frame count. Head and contact checks use the scene in both modes. Keep the video in sync with the scene.

| Check | How to read the result |
|---|---|
| Head | A straight-on GPU pass isolates the sculpt without headwear or outline. The pixel bounding box gives width divided by height. |
| Rim | Every sixth frame, a geometry pass labels the shaded edge and adjacent cheek. Compare linear BT.709 luminance of the graded frame or supplied video with the 17 nearest interior samples within 15% face width. Median paired gain must be at least 20%. The caption band is excluded. No pairs fails the check. |
| Feet | The fixed first plant and current float32 heel and toe are projected through the same moving camera at 1080×1920. Maximum visible drift must stay below 2 px. The cast needs a visible held plant. Swap variants also compare corresponding contacts across renders. |
| Camera | Each shot reports speed, acceleration, jerk and full-basis rotation including bank. Excess above the larger immediate neighbor must stay below 5% of peak jerk and 0.1° of rotation. Cuts are excluded. |

## Direct Python use

The scene examples above are the authoring API. These lower-level calls let tools reuse the CLI operations. Use `Path` objects for files and directories.

~~~python
import json
from pathlib import Path
from engine.renderer import Renderer
from engine.audio import ffmpeg, mix
from engine.export import caption, render
from engine.review import decode, grid, save, sheet
from engine.checks import check, summarize

story = Path("stories/trail")
words = json.loads((story/"words.json").read_text(encoding="utf-8"))
out = story/"out"
out.mkdir(exist_ok=True)
movie = out/"draft.mp4"
r = Renderer(scene, 540, words)
try:
    image = r.draw(30, still=True)     # BGR, already captioned
    save(out/"key.png", image)
    grid([("1s", image)], out/"grid.jpg")
    render(r, story/"voice.mp3", scene.frames(), movie, story/".cache")
    result = check(r, out, movie)
    status = summarize({"": result}, out)
finally:
    r.ctx.release()
sheet(movie)
levels = decode(movie)
exe = ffmpeg()
mix(scene, story/"voice.mp3", scene.frames(), out/"mix.wav")
caption(np.zeros_like(image), 1., words)
~~~

`engine.voice` provides `bool(key())` for presence, `voices()` for ID/name pairs, `synthesize(story, "Hello!", voice_id, "eleven_multilingual_v2", 1.0)` and `transcribe(story, Path("take.mp3"))`. Never print the key. See the ElevenLabs [timestamped speech](https://elevenlabs.io/docs/api-reference/text-to-speech/convert-with-timestamps) and [transcription](https://elevenlabs.io/docs/api-reference/speech-to-text/convert) references.
