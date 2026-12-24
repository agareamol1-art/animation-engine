"""Meel Patthar. Coordinates in head widths, recording seconds, +Z toward the viewer."""

from functools import lru_cache
from math import atan2, cos, hypot, pi, sin

import numpy as np
from PIL import Image, ImageDraw

from engine.audit import cue_sheet
from engine.camera import Shot
from engine.characters import CharacterSpec, pose
from engine.core import V, contact_shadow, ease, eye3, lerp, roll, rot, tilt, unit, up
from engine.scene import Scene
from engine.textures import SIZE, panel, weathered_texture
from engine.typography import _line

bead, wo, inspect, years, pension, road, verge, stone, cap, stroke, finish = cue_sheet(__file__)
hero = CharacterSpec(
    "Dadaji",
    "plain",
    skin="#f6b17b",
    body="#fffdf5",
    clothes="#f2e7d8",
    cheek="#ee6852",
    eyes="#291929",
    expression="eyes_wide",
    toon=True,
)
GOLD = "golden_hour"
MORNING = "morning"


def shot(name, cue, light, a, b):
    return Shot(name, cue.start, [a, b], light=light, shadow=((0, 1, 0), 16), sd=0.085, rim=1.13)


shots = [
    shot(
        "bead",
        bead,
        MORNING,
        (-0.18, (-1.54, 2.84, 3.59), (-1.46, 2.72, 2.63), 34),
        (0.32, (-1.33, 2.65, 3.03), (-1.46, 2.69, 2.63), 32),
    ),
    shot(
        "directions",
        wo,
        MORNING,
        (0, (-1.93, 1.37, 9), (-2.25, 2.71, 2.45), 55),
        (0.59, (-1.37, 1.4, 8.23), (-2.14, 2.53, 2.24), 55),
    ),
    shot(
        "inspect",
        inspect,
        MORNING,
        (0.305, (-1.65, 1.34, 9.24), (-2.36, 2.26, 2.48), 61),
        (1.47, (1.28, 2.79, 3.41), (0.12, 2.56, -0.17), 38),
    ),
    shot(
        "calendar",
        years,
        MORNING,
        (1.16, (-3.42, 2.17, 2.38), (-1.92, 1.265, -1.24), 49),
        (2.32, (-1.43, 1.36, 1.09), (-2.07, 1.32, -1.24), 48),
    ),
    shot(
        "passbook",
        pension,
        "conflict_dark",
        (1.9, (-1.08, 2.48, 3.64), (-0.97, 0.14, 1.42), 45),
        (3.06, (-0.69, 1.64, 2.7), (-0.94, 0.14, 1.44), 45),
    ),
    shot(
        "highway",
        road,
        GOLD,
        (2.79, (-6.83, 0.66, 7.24), (-5.2, 1.184, -0.66), 58),
        (3.38, (-4.7, 1.66, 5.38), (-1.05, 1.39, 0.23), 54),
    ),
    shot(
        "shoulder",
        verge,
        GOLD,
        (3.1, (2.46, 3.14, 7.23), (-0.5, 1.12, 0.23), 46),
        (4.0, (-0.04, 3.41, 6.14), (-0.37, 1.26, 0.15), 45),
    ),
    shot(
        "marker",
        stone,
        GOLD,
        (3.6, (1.56, 1.0, 4.56), (0.47, 0.62, 0.61), 49),
        (4.48, (0.55, 1.27, 3.83), (0.43, 0.78, 0.65), 49),
    ),
    shot(
        "crown",
        cap,
        GOLD,
        (4.1, (2.13, 3.26, 4.72), (0.14, 2.13, 0.28), 46),
        (5.54, (1.04, 3.14, 4.29), (0.18, 2.17, 0.27), 48),
    ),
]

# The two scalar channels carry the swept distances of the brush. Only the stone
# material receives the mask. Pigment is #F5C518 before the light and wet sheen.
shader = """
#define FACE_FILL vec3(.20,.23,.18)
void deform(inout vec3 p,inout vec3 n){}
void paint(inout vec3 col,int k,vec3 p,vec3 n,float nl,float a,float grit){
    vec3 view=normalize(eye-p);
    float nv=abs(dot(n,view));
    float lit=.81+.18*nl+.08*n.y;
    vec3 yellow=vec3(245.,197.,24.)/255.;
    float shine=pow(max(0.,dot(reflect(-view,n),normalize(vec3(-.34,.28,.91)))),27.);
    if(k==101 || k==102){
        float grain=noise(p.xy*.91)-.5;
        col=vec3(.95,.91,.79)*lit + .15*grain+.16*grit;
        col-=.19*smoothstep(.72,.86,a+.3*grain);
        if(k==102){
            float x=p.x-.07;
            float stripe=1.842+.009*sin(31.*p.x)+.005*sin(83.*p.x);
            float ridge=.009*sin(182.*p.y)+.004*sin(357.*p.y);
            float edge=max(min(glint+ridge-x,p.y-stripe),
                           min(x-1.+normalBlend+ridge,stripe+.056-p.y));
            float wet=smoothstep(-.004,.004,edge);
            float curve=length(vec2(x-.5,(p.y-1.673)/.96));
            float strokeLight=exp(-sq((curve-.441)*82.))*smoothstep(.10,.36,x)*(1.-smoothstep(.45,.61,x));
            col=mix(col,yellow*(1.09+.1*nl+.15*n.y+.026*sin(225.*p.y))+
                vec3(1.,.91,.53)*(.83*strokeLight+.21*shine+.39*exp(-sq(edge*116.))+.35*pow(1.-nv,4.)),wet);
        }
    }
    if(k==103)col=yellow*(1.08+.16*nl)+.52*shine+.24*pow(1.-nv,4.);
    if(k==104)col=vec3(.98,.98,1.)*(.92+.23*nl);
    if(k==105)col=vec3(.102,.063,.084)+.15*shine;
    if(k==106)col=vec3(1.,.215,.052)*lit;
    if(k==107)col=vec3(1.,.75,.35)*lit;
    if(k==108)col=vec3(.52,.57,.57)*(.85+.38*nl)+.53*shine+.25*pow(1.-nv,3.);
    if(k==109)col=vec3(.1,.43,.38)*lit;
    if(k==110)col=vec3(.81,.29,.12)*lit+.08*grit;
    if(k==111)col=mix(vec3(.11,.33,.19),vec3(.61,.73,.18),.46+.41*nl+.22*grit);
    if(k==112)col=vec3(.99,.97,.81)*lit;
    if(k==113)col=vec3(.15,.18,.205)+.1*grit;
    if(k==114)col=vec3(.52,.19,.09)*lit;
}
"""


def ring(m, center, radius, tube, k, R=eye3, count=40):
    a, b = np.linspace(0, 2 * pi, count)[:, None], np.linspace(0, 2 * pi, 9)
    radial = np.stack((np.cos(a), np.sin(a), 0 * a), 2)
    normal = radial * np.cos(b)[:, None] + V(0, 0, 1) * np.sin(b)[:, None]
    m.add((radial * radius + normal * tube) @ R.T + center, k, n=normal @ R.T)


def text(im, label, xy, w, h, ink):
    mask = _line(label, 220).resize((w, h), Image.Resampling.LANCZOS)
    im.paste(
        ink,
        (round(xy[0] - w / 2), round(xy[1] - h / 2), round(xy[0] - w / 2) + w, round(xy[1] - h / 2) + h),
        mask,
    )


@lru_cache(None)
def lettering():
    im = Image.new("RGB", SIZE, "#ebe5d0")
    text(im, "नगर", (512, 131), 635, 97, "#211f26")
    text(im, "12", (512, 277), 514, 154, "#211f26")
    text(im, "कि.मी.", (512, 411), 658, 85, "#211f26")
    wear = weathered_texture("plaster", 4)[:, :, 0:1].astype(float)
    return np.clip(np.asarray(im) + 0.45 * (wear - 230), 0, 255).astype("u1")


def milestone(m):
    m.box((0.57, 0.14, 0.50), (1.12, 0.28, 0.64), 105)
    m.box((0.57, 0.97, 0.50), (1.0, 1.42, 0.52), 101)
    m.box((0.57, 1.65, 0.5), (1.008, 0.044, 0.53), 105)
    panel(m, (0.57, 0.98, 0.764), (0.986, 1.28), lettering(), lettering=True)
    # Semicircular cap, extruded along Z with two eased shoulders.
    angles = np.linspace(0, pi, 65)
    arc = np.stack([np.cos(angles), np.sin(angles) * 0.96, angles * 0], 1)
    for z, r in ((0.76, 0.48), (0.24, 0.48)):
        m.add(np.stack([arc * 0, arc * r]) + V(0.57, 1.673, z), 102, n=V(0, 0, 1 if z > 0.5 else -1))
    rows = [
        arc * r + V(0.57, 1.673, z)
        for z, r in ((0.76, 0.48), (0.75, 0.497), (0.73, 0.50), (0.27, 0.50), (0.25, 0.497), (0.24, 0.48))
    ]
    m.add(np.stack(rows[::-1]), 102, closed=False)
    contact_shadow(m, (0.57, 0, 0.5), 0.83)


def brush(m, t):
    outward = ease(stroke.start - 0.008, finish.start + 0.016, t)
    back = ease(finish.start + 0.01, 5.076, t)
    lift = ease(5.04, 5.31, t)
    m.uniforms.update(glint=-0.025 + 1.05 * outward, normalBlend=-0.025 + 1.05 * back)
    x = 0.135 + 0.87 * (outward - back)
    y = 1.902 + 0.092 * sin(pi * outward) - 0.158 * ease(4.735, 4.836, t)
    at = V(x + 0.036 * lift, y + 0.32 * lift, 0.772 + 0.19 * lift)
    raise_brush = ease(0.4, 1.16, t) - ease(1.34, 2.12, t)
    ready = V(-0.045, 1.64 + 0.80 * raise_brush + 0.05 * sin(6 * t), 0.41)
    tip = lerp(ready, at, ease(stone.start, stroke.start - 0.02, t))
    # Local X runs from the wooden handle to the edge of the bristles.
    axis = unit(
        lerp(
            V(0.35, 0.92, -0.25),
            V(0.75, -0.38 + 0.1 * sin(13 * t) - 0.34 * (outward - back), -0.60),
            ease(3.76, 4.48, t),
        )
    )
    z = unit(np.cross(axis, up))
    R = np.column_stack((axis, np.cross(z, axis), z))
    grip = tip - (0.565 + 0.18 * (outward - back)) * axis
    m.rod(tip - 0.86 * axis, tip - 0.18 * axis, 0.046, 114)
    m.ball(tip - 0.86 * axis, 0.047, 114)
    m.box(tip - 0.233 * axis, (0.149, 0.265, 0.085), 108, R=R)
    for s in (-1, 1):
        m.ball(tip + R @ V(-0.23, 0.082 * s, 0.048), 0.016, 105)
    for i in range(15):
        offset = R @ V(-0.004 * sin(i * 7), (i - 7) * 0.019, 0)
        m.box(tip + offset - 0.099 * axis, (0.167, 0.021, 0.069), 103 if i % 4 else 107, R=R)
        m.ball(tip + offset - 0.025 * axis, (0.058, 0.014, 0.039), 103, R=R, n=9, m=6)
    for x, start in ((0.91, 4.863), (0.69, 4.967), (0.3, 5.049)):
        if t > start:
            depth = 0.085 * ease(start, start + 0.42, t)
            m.ball((x, 1.687 - depth, 0.772), (0.016, 0.024 + depth, 0.012), 103)
    return tip, grip


def dadaji(m, t):
    tip, grip = brush(m, t)
    origin = V(-0.57, 0, -0.59)
    yaw = 0.55
    lean = 0.087 + 0.13 * ease(3.6, 4.55, t) - 0.15 * ease(4.93, 5.28, t)
    B = rot(yaw) @ tilt(lean)
    look = tip - (origin + 1.36 * up + B @ V(0, 1.49, 0.082))
    pride = ease(4.94, 5.22, t)
    turn = atan2(look[0], look[2]) - yaw - 0.18 * pride
    nod = 0.604 * atan2(-look[1], hypot(look[0], look[2])) * (1 - 0.84 * pride)
    blink = 0.817 < t < 0.902 or 3.56 < t < 3.64 or 5.005 < t < 5.074
    mood = "blink" if blink else "happy" if pride > 0.52 else "eyes_wide"
    head, H = pose(
        m,
        t,
        hero,
        origin,
        yaw=yaw,
        turn=turn,
        nod=nod,
        lean=lean,
        hands=(origin + V(-0.41, 1.57 + 0.046 * sin(6 * t), 0.47), grip),
        expression=mood,
    )
    hip = head - B @ V(0, 1.49, 0.082)
    # Gamcha wrap, two woven stripes and a tasseled end on the capsule.
    m.shape(hip, [0.26, 0.394, 0.397, 0.36, 0.27], [0.82, 0.858, 0.93, 1.05, 1.11], 106, R=B, depth=0.9)
    for y in (0.876, 0.916):
        m.shape(hip, [0.401, 0.401], [y, y + 0.014], 107, R=B, depth=0.9)

    def cloth(x, y, z, w, h, k):
        m.box(hip + B @ V(x, y, z), (w, h, 0.018), k, R=B)

    cloth(-0.171, 0.566, 0.318, 0.193, 0.809, 106)
    for x in (-0.249, -0.22, -0.12, -0.092):
        cloth(x, 0.566, 0.332, 0.012, 0.812, 107)
    for y in (0.203, 0.243, 0.82, 0.86):
        cloth(-0.171, y, 0.337, 0.195, 0.015, 112)
    for i in range(7):
        a = hip + B @ V(-0.25 + i * 0.026, 0.163, 0.32)
        m.rod(a, a - B @ V(0.008, 0.08 + 0.01 * sin(i), 0), 0.009, 106)
    for y in (0.58, 0.694, 0.81):
        m.ball(hip + B @ V(0.012, y, 0.306), 0.018, 48)
    for i in (-1, 0, 1):
        m.ball(head + H @ V(0.061 * i, 0.469, 0.006), (0.067, 0.043, 0.076), 104, R=H @ roll(-0.21 * i))
    for d in (-1, 1):

        def h(x, y, z):
            return head + H @ V(x * d, y, z)

        m.ball(h(0.459, -0.072, 0.03), (0.07, 0.097, 0.064), 104, R=H)
        for j in range(5):
            m.ball(h(0.427 - 0.019 * j, 0.056 + j * 0.052, -0.132), (0.096, 0.105, 0.19), 104, R=H)
        # Align the lenses to the curved face, keep the eyes uncovered.
        ring(m, h(0.158, -0.024, 0.465), 0.128, 0.013, 105, H @ rot(0.32 * d))
        m.rod(h(0.28, -0.03, 0.423), h(0.49, 0.01, 0.02), 0.012, 105)
        m.ball(h(0.28, -0.03, 0.423), 0.022, 48)
        m.ball(
            h(0.092, -0.169, 0.463),
            (0.124, 0.055, 0.065),
            104,
            R=H @ rot(0.20 * d) @ roll(-0.14 * d),
            n=25,
        )
        m.ball(h(0.175, -0.156, 0.44), (0.09, 0.041, 0.045), 104, R=H @ rot(0.36 * d) @ roll(0.22 * d))
    m.rod(head + H @ V(-0.036, -0.028, 0.507), head + H @ V(0.036, -0.028, 0.507), 0.011, 105)


@lru_cache(None)
def printwork(name):
    """Art for physical objects. Positions are on a 1024 x 512 texture."""
    im = Image.new("RGB", SIZE, "#007450")
    d = ImageDraw.Draw(im)
    ivory = "#fffadf"
    red = "#c32d1e"
    if name == "directions":
        d.rounded_rectangle((11, 11, 1012, 500), 35, outline=ivory, width=10)
        d.line((45, 254, 979, 254), ivory, 5)
        for y, word, eng, km in [(139, "शहर", "SHEHAR", "12 km"), (370, "गाँव", "GAON", "3 km")]:
            text(im, word, (255, y - 5), 189, 121, ivory)
            text(im, eng, (529, y), 290, 85, ivory)
            text(im, km, (849, y - 12), 223, 80, ivory)
        d.polygon([(86, 53), (140, 136), (105, 136), (105, 208), (68, 208), (68, 136), (34, 136)], ivory)
        d.polygon(
            [(38, 370), (100, 299), (100, 349), (146, 349), (146, 390), (100, 390), (100, 438)], ivory
        )
    elif name == "book":
        d.rectangle((0, 0, 1024, 512), "#157581")
        d.rectangle((16, 10, 1008, 501), outline="#ffd483", width=9)
        d.rectangle((65, 33, 964, 476), outline="#a1d7be", width=3)
        d.polygon([(418, 100), (512, 49), (606, 100)], "#ffd16a")
        for j in range(4):
            x = 446 + j * 45
            d.rectangle((x, 107, x + 13, 143), "#ffd16a")
        d.line((421, 150, 603, 150), "#ffd16a", 7)
        text(im, "पेंशन", (512, 247), 556, 142, ivory)
        text(im, "PENSION", (512, 390), 732, 89, ivory)
    elif name in ("2024", "2025"):
        d.rectangle((0, 0, 1024, 512), ivory)
        d.rectangle((0, 0, 1024, 109), red)
        text(im, "भारत", (512, 62), 255, 58, ivory)
        text(im, name, (512, 252), 864, 166, red if name == "2025" else "#303048")
        for j in range(3):
            for i in range(7):
                x, y = 155 + i * 119, 382 + 36 * j
                d.rounded_rectangle((x - 22, y, x + 22, y + 20), 6, fill=red if i == 0 else "#999392")
    elif name == "tin":
        d.rectangle((0, 0, 1024, 512), "#e84922")
        text(im, "रंग", (512, 242), 727, 351, ivory)
    elif name == "tea":
        d.rectangle((0, 0, 1024, 512), "#a12519")
        text(im, "चाय   CHAI", (512, 256), 914, 302, ivory)
    return np.array(im)


def sign(m):
    for x in (-3.36, -1.57):
        m.rod(V(x, 0, 2.45), V(x, 3.60, 2.45), 0.062, 108)
        for y in (0.02, 0.46, 0.90, 1.34):
            m.rod(V(x, y, 2.45), V(x, y + 0.23, 2.45), 0.066, 105)
    m.box((-2.46, 3.15, 2.53), (2.52, 1.30, 0.12), 105)
    panel(m, (-2.46, 3.15, 2.595), (2.48, 1.27), printwork("directions"), lettering=True)
    for x in (-3.65, -1.27):
        for y in (2.59, 3.71):
            m.ball((x, y, 2.6), 0.021, 108)
    for x, y, r in (
        (-1.04, 2.755, 0.071),
        (-0.92, 2.84, 0.024),
        (-1.17, 2.8, 0.017),
        (-1.10, 2.71, 0.026),
    ):
        m.ball((x - 0.42, y, 2.60), (r, r * 0.86, r * 0.43), 103)


def bicycle(m):
    base = V(-2.14, 0, -1.64)

    def p(x, y, z=0):
        return base + V(x, y, z)

    for cx in (-0.86, 0.86):
        center = p(cx, 0.627)
        ring(m, center, 0.586, 0.044, 105, count=61)
        ring(m, center, 0.538, 0.019, 108, count=61)
        m.rod(center - V(0, 0, 0.075), center + V(0, 0, 0.075), 0.067, 108)
        for i in range(24):
            a = i * pi / 12
            m.rod(
                center + V(0, 0, 0.032 * (-1) ** i), center + 0.54 * V(cos(a), sin(a), 0), 0.006, 108, n=5
            )
        contact_shadow(m, p(cx, 0), 0.32)
        for i in range(13):
            a = 0.39 + i * 0.19
            m.rod(
                center + 0.659 * V(cos(a), sin(a), 0),
                center + 0.659 * V(cos(a + 0.19), sin(a + 0.19), 0),
                0.027,
                109,
            )
    crank = p(-0.14, 0.57, 0.054)
    for a, b in [
        (p(-0.86, 0.627), crank),
        (crank, p(0.59, 1.412)),
        (p(0.86, 0.627), p(0.554, 1.56)),
        (crank, p(-0.35, 1.58)),
        (p(-0.86, 0.627), p(-0.32, 1.405)),
        (p(-0.32, 1.405), p(0.59, 1.412)),
    ]:
        m.rod(a, b, 0.04, 109)
    m.ball(p(-0.35, 1.61), (0.264, 0.079, 0.145), 114)
    m.rod(p(0.549, 1.52), p(0.516, 1.887), 0.032, 108)
    m.rod(p(0.516, 1.887, -0.37), p(0.516, 1.887, 0.37), 0.032, 108)
    for z in (-0.37, 0.37):
        m.rod(p(0.52, 1.887, z), p(0.296, 1.853, z), 0.046, 114)
    m.ball(p(0.496, 1.973, 0.19), (0.096, 0.086, 0.096), 48)
    ring(m, crank, 0.164, 0.021, 108)
    m.rod(crank, p(-0.24, 0.297, 0.10), 0.019, 108)
    m.box(p(-0.24, 0.297, 0.13), (0.15, 0.045, 0.18), 105)
    for y in (0.46, 0.72):
        m.rod(p(-0.85, 0.63 + (y - 0.59) * 0.4, 0.08), p(-0.14, y, 0.08), 0.012, 105)
    # Hook the calendar over the crossbar. A lemon and a fan of chillies hang off the grip.
    for x in (-0.263, 0.263):
        m.rod(p(x, 1.42), p(x, 1.757, 0.38), 0.015, 105)
        ring(m, p(x, 1.743, 0.404), 0.053, 0.013, 48, rot(pi / 2))
    m.box(p(0, 1.391, 0.341), (0.851, 0.798, 0.064), 114)
    panel(m, p(0, 1.391, 0.38), (0.818, 0.757), printwork("2025"), lettering=True)
    m.rod(p(0.544, 1.88, 0.37), p(0.619, 1.55, 0.433), 0.009, 105)
    m.ball(p(0.619, 1.568, 0.433), (0.082, 0.08, 0.076), 103)
    for j in range(-2, 3):
        m.ball(p(0.622 + 0.037 * j, 1.439, 0.43 + 0.01 * j), (0.023, 0.10, 0.023), 111, R=roll(j * 0.231))


def calendar(m, t):
    # The top page rotates around the wire binding to expose the second year.
    progress = ease(1.494, 1.761, t)
    if progress >= 1:
        return
    R = tilt(-2 * pi * progress)
    pivot = V(-2.14, 1.77, -1.245 - 0.118 * ease(0.46, 0.78, progress))
    page = pivot - 0.379 * R[:, 1]
    if R[2, 2] < 0:
        m.box(page, (0.82, 0.758, 0.006), 112, R=R)
    else:
        panel(m, page, (0.82, 0.758), printwork("2024"), R, lettering=True)


PAIL = V(-0.19, 0, 1.41)
TINS = [V(-1.54, 0, 1.3), V(-1.28, 0, 0.757), V(-0.768, 0, 0.724)]


def supplies(m):
    for i, base in enumerate(TINS + [PAIL]):
        r, h = (0.323, 0.712) if i == 3 else (0.212, 0.439)
        m.shape(base, [r * 0.84, r * 0.87, r, r - 0.01, 0.001], [0, 0.02, h - 0.023, h, h], 108)
        m.shape(base, [r * 0.90, r * 0.998], [h * 0.131, h * 0.84], (110, 109, 114, 109)[i])
        for y in (0.037, h - 0.037):
            ring(m, base + y * up, r * (0.895 if y < 0.1 else 1), 0.019, 108, tilt(pi / 2))
        m.ball(base + h * up, (r * 0.895, 0.013, r * 0.895), (106, 109, 112, 103)[i])
        if i == 3:
            for j in range(18):

                def handle(a):
                    return base + V(0.33 * cos(a), 0.614 + 0.297 * sin(a), -0.131 * sin(a))

                m.rod(handle(j * pi / 18), handle((j + 1) * pi / 18), 0.013, 105, n=7)
            for x, drop in ((-0.139, 0.17), (0.02, 0.063), (0.12, 0.102)):
                z = (r * r - x * x) ** 0.5
                m.ball(base + V(x, h - drop, z - 0.009), (0.042, drop + 0.026, 0.037), 103)
                m.ball(base + V(x, h + 0.002, z - 0.043), (0.053, 0.025, 0.068), 103)
        else:
            panel(m, base + V(0, 0.222, 0.209), (0.264, 0.183), printwork("tin"), lettering=True)
        contact_shadow(m, base, r * 1.48)
    # Paper block, spine, gold trim and cloth covers.
    middle = V(-0.923, 0.30, 1.407)
    R = tilt(-0.775) @ roll(-0.11)
    for z, w, h, k in ((-0.036, 0.648, 0.759, 109), (0, 0.627, 0.733, 112), (0.037, 0.648, 0.759, 109)):
        m.box(middle + R @ V(0, 0, z), (w, h, 0.05 if z == 0 else 0.019), k, R=R)
    m.box(middle + R @ V(-0.314, 0, 0), (0.036, 0.763, 0.099), 105, R=R)
    panel(m, middle + R @ V(0.008, 0, 0.048), (0.614, 0.75), printwork("book"), R, lettering=True)
    contact_shadow(m, (-0.92, 0, 1.666), 0.39)


def drops(m, t):
    bead_y = 0.09 * ease(0, 0.41, t)
    m.ball((-1.458, 2.711 - bead_y, 2.612), (0.033, 0.043 + bead_y, 0.027), 103)
    m.ball((-1.458, 2.684 - 2 * bead_y, 2.622), (0.039, 0.046, 0.031), 103)
    phase = (t * 1.84 + 0.27) % 1
    m.ball(PAIL + V(-0.139, 0.38 - 0.36 * phase**2, 0.293), (0.029, 0.038 + 0.032 * phase, 0.03), 103)
    m.ball(PAIL + V(-0.146, 0.008, 0.336), (0.12, 0.014, 0.065), 103)


@lru_cache(None)
def pavement(roadway):
    rng = np.random.default_rng(283)
    wear = weathered_texture("plaster", 9)[:, :, 0].astype(float) - 215.0
    grit = rng.normal(0, 1, wear.shape)
    color = V(90, 91, 102) if roadway else V(207, 160, 103)
    result = color + (0.35 * wear + 17 * grit)[:, :, None]
    im = Image.fromarray(np.clip(result, 0, 255).astype("u1"))
    d = ImageDraw.Draw(im)
    if roadway:
        for _ in range(10):
            x, y = rng.integers(0, 500, 2)
            for j in range(38):
                xn, yn = x + rng.integers(-6, 19), y + rng.integers(-7, 9)
                d.line((x, y, xn, yn), fill="#3e3c43", width=1)
                x, y = xn, yn
    return np.array(im)


def village(m):
    panel(m, (0, -0.006, 0), (120, 120), pavement(False), tilt(-pi / 2), (13, 26))
    panel(m, (-7.2, 0.002, 0), (8, 118), pavement(True), tilt(-pi / 2), (1, 29))
    for x in (-10.93, -3.47):
        m.box((x, 0.004, 0), (0.109, 0.009, 114), 112)
    for z in range(-55, 55, 4):
        m.box((-7.2, 0.004, z), (0.125, 0.01, 2), 112)
    rng = np.random.default_rng(32)
    for i in range(200):
        x, z = rng.uniform(-4.1, 4.2), rng.uniform(-8, 4.6)
        r = rng.uniform(0.012, 0.067)
        m.ball((x, 0.001, z), (r, r * 0.38, r * 0.83), 114 if i % 3 else 112, n=6, m=4)
    # Tiled houses with limewashed reveals, wooden doors and shaded verandas.
    for j, (x, z, h) in enumerate(
        [
            (-1.42, -8.7, 3.26),
            (3.62, -9, 3.82),
            (8.5, -7, 3.17),
            (-14, -5, 3.46),
            (-13, -11, 4.1),
            (-1.12, -17, 3.45),
        ]
    ):
        m.box((x, h / 2, z - 1.56), (4.53, h, 3.1), 110)
        panel(m, (x, h / 2, z), (4.5, h), weathered_texture("plaster", j % 3), repeat=(1, 1))
        m.box((x, 0.257, z + 0.01), (4.55, 0.51, 0.034), 110)
        m.box((x - 0.54, 1.18, z + 0.042), (1.19, 2.41, 0.11), 112)
        m.box((x - 0.54, 1.11, z + 0.12), (1.02, 2.23, 0.125), 109)
        for y in (0.27, 1.68):
            m.box((x - 0.54, y, z + 0.19), (0.98, 0.063, 0.057), 105)
        for wx in (x - 1.69, x + 1.13):
            m.box((wx, 1.52, z + 0.042), (0.827, 1.29, 0.07), 112)
            m.box((wx, 1.52, z + 0.11), (0.719, 1.164, 0.074), 105)
            for dx in (-0.229, 0, 0.229):
                m.box((wx + dx, 1.52, z + 0.16), (0.034, 1.164, 0.054), 109)
            m.box((wx, 0.94, z + 0.17), (0.94, 0.096, 0.3), 114)
        for d in (-1, 1):
            slope = tilt(0.36 * d)
            origin = V(x, h + 0.245, z - 1.56 + 1.096 * d)
            m.box(origin, (5.05, 0.17, 2.376), 114, R=slope)
            for k in range(31):
                a = origin + slope @ V(k * 0.163 - 2.445, 0.09, 0)
                m.rod(a - slope[:, 2] * 1.196, a + slope[:, 2] * 1.196, 0.081, 110 if k % 4 else 114, n=8)
        if j == 0:
            panel(m, (x - 0.54, 2.736, z + 0.23), (2.044, 0.51), printwork("tea"), lettering=True)
    for x in (-3.18, -11.76):
        for z in (-4, -14, -24, -34):
            m.rod(V(x, 0, z), V(x, 6, z), 0.075, 114)
            m.box((x, 5.658, z), (1.46, 0.103, 0.114), 105)
            for dx in (-0.574, 0.574):
                m.rod(V(x + dx, 5.66, z), V(x + dx, 5.91, z), 0.06, 108)
                for q in range(10):

                    def wire(i):
                        return V(x + dx, 5.91 - 0.81 * sin(i * pi / 10), z - i)

                    m.rod(wire(q), wire(q + 1), 0.019, 105, n=6)
    for x, z in [
        (-2.73, -8),
        (-0.49, -12),
        (3.84, -4.13),
        (5, 1),
        (-12, -1),
        (-12, -13),
        (-11.6, -24),
        (-11.92, -44),
        (-2.7, -22),
        (-2.62, -30),
        (-2.44, -49),
    ]:
        base = V(x, 0, z)
        m.shape(base, [0.37, 0.23, 0.135], [0, 1.2, 4.62], 114, n=11)
        for j in range(8):
            a = j * 2.4
            end = base + V(1.25 * cos(a), rng.uniform(3.31, 5.79), 1.25 * sin(a))
            m.rod(base + 2.42 * up, end, 0.097, 114, n=7)
            m.ball(end, (1.54, 1.26, 1.53), 111, n=11, m=8)
    for i in range(42):
        x, z = rng.choice([-3.0, 2.14]) + rng.uniform(-0.15, 0.18), rng.uniform(-6.5, 3.05)
        for j in range(-2, 3):
            m.ball((x + j * 0.052, 0.081, z), (0.036, 0.191, 0.049), 111, R=roll(-0.34 * j), n=7, m=5)


def world(m):
    village(m)
    sign(m)
    bicycle(m)
    supplies(m)
    milestone(m)


def animate(m, t):
    calendar(m, t)
    drops(m, t)
    dadaji(m, t)


scene = Scene(5.27, shots, world, animate, cast=(hero,), music=0, shader=shader)
