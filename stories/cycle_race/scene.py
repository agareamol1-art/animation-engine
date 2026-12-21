"""The last bicycle. World axes: +Z down the lane, X across it."""

from math import sin, cos, pi, atan2
import numpy as np

from engine.audit import cue_sheet
from engine.animation import steps
from engine.camera import Shot, push_in, orbit, cutaway_pan, whip_pan, crane_up
from engine.characters import CharacterSpec, pose
from engine.core import V, up, eye3, tilt, rot, roll, ease, contact_shadow
from engine.effects import emotion_icon, sparkle_glint, steam_ribbon
from engine.props import hindi_signboard, signboard, stamp_slam, stopwatch_timer, sticky_note_label
from engine.scene import Scene
from engine.textures import panel, weathered_texture, signboard_texture

beats = cue_sheet(__file__)
T = [b.start for b in beats] + [47.62]
if len(beats) != 36:
    raise ValueError("Update the shot schedule when changing the cue table")
RED, BLUE, INK, WHITE, MINT, SAFFRON = range(80, 86)
PAINT = (RED, BLUE)
SIDES = (-1, 1)
LANE = 0.78
SPEED = 5.4
FINISH = 52.4


def actor(name, style, body, trim, skin, hat="#1654e4"):
    return CharacterSpec(
        name, style, skin, body, trim, hair="#211730", hat=hat, toon=True, expression="happy"
    )


big = actor("Bada", "swept", "#ff2038", "#ff9b20", "#ef985e")
little = actor("Chhota", "knit", "#084fe7", "#138aff", "#ffb976")
father = actor("Papa", "plain", "#772854", "#ffc445", "#f39f62")
elder = actor("Buzurg", "plain", "#fff2d4", "#f4bb52", "#e09865")
seller = actor("Chai", "swept", "#088453", "#facc4b", "#ed9e63")
guest = actor("Local", "knit", "#da3578", "#ef5091", "#ffc58b", "#ed3861")
cast = big, little, father, elder, seller, guest


def road(t):
    # Constant speed after a short acceleration. The replay interrupts time.
    if t < T[28]:
        dt = max(0, t - 31.28)
        return SPEED * (dt * dt / 0.6 if dt < 0.3 else dt - 0.15)
    if t < T[29]:
        return SPEED * (T[28] - 31.43)
    if t < T[30] - 1 / 60:  # first exposure of the cut is at frame 1089
        return 0
    return SPEED * (t - T[30] + 1.16)


def schedule():
    shots = []

    def opts(s, z=0):
        light = "morning" if s < 15.5 else "conflict_dark" if s < 30.5 else "golden_hour"
        return dict(light=light, shadow=((0, 1, z), 16), rim=1.18, sd=0.10)

    def move(i, name, eye, aim, value, fn=push_in, fov=48, start=None, stop=None):
        s = T[i] if start is None else start
        end = T[i + 1] if stop is None else stop
        shots.append(fn(name, s, end - s, eye, aim, value, fov, **opts(s, aim[2])))

    def whip(i, name, eye, aim, angle, duration):
        shots.append(whip_pan(name, T[i], eye, aim, angle, duration, 48, **opts(T[i])))

    def follow(i, name, p, q, p2, q2, bank=0):
        keys = []
        for u in np.linspace(-0.5, 1.5, 41):
            t = T[i] + u * (T[i + 1] - T[i])
            z = (T[i] - 31.43 if i < 28 else T[i] - T[30] + 1.16) * SPEED
            offset = V(0, 0.19 * sin(pi * u), z + (t - T[i]) * SPEED)
            keys.append(
                (
                    t,
                    offset + p + (p2 - p) * u,
                    offset + q + (q2 - q) * u,
                    73 if i in (30, 31) else 48,
                    bank * (1 - u),
                )
            )
        shots.append(Shot(name, T[i], keys, **opts(T[i], road(T[i]) + 4)))

    move(0, "fortune", (0, 1.98, 4.15), (0, 2.06, 0.35), 0.33)
    move(1, "offer", (-1, 2.4, 8.5), (0, 2, 0.08), 0.27, orbit)
    move(2, "last", (0.25, 2.5, 5.9), (0, 1.58, 0), 0.65)
    move(3, "stripe", (0.55, 3.25, 5.47), (0.17, 1.75, 0), -0.45, cutaway_pan)
    move(4, "prize", (-0.66, 2.42, 4.95), (0, 2, 0.22), 0.28, orbit)
    move(5, "laugh", (0, 2.06, 7.15), (0, 2.14, 0.05), 0.65)
    move(6, "heckle", (-1.02, 2.7, 3.63), (-0.67, 2.72, 0), 0.24, orbit)
    move(7, "theft", (0.23, 2.7, 6.36), (0, 2.06, 0.45), -1.05, cutaway_pan)
    move(8, "red", (-2.76, 1.48, 5.47), (-LANE, 1.87, 0.14), 0.72)
    whip(9, "split", (0, 1.93, 4.4), (-LANE, 1.93, 0), -2 * atan2(LANE, 4.4), 0.28)
    move(9, "blue", (2.76, 1.48, 5.47), (LANE, 1.87, 0.14), 0.6, start=T[9] + 0.28)
    move(10, "flag", (-0.44, 2.6, 5.8), (0.27, 2.47, 0.08), 0.19, orbit)
    move(11, "stalemate", (0.1, 1.26, 6.95), (0, 1.87, 0.17), 0.69)
    move(12, "heat", (2.34, 1.47, 0.61), (0, 1, 0.14), -0.31, cutaway_pan)
    move(13, "toe", (2.37, 0.91, 0.94), (0.21, 0.78, 0.14), 0.48)
    move(14, "risk", (2.18, 0.79, 0.83), (0.24, 0.89, 0.09), 0.23, orbit)
    move(15, "viewer", (0.32, 3.13, 3.82), (0, 3.08, 0.17), 0.67)
    move(16, "wait", (-1.38, 2.42, 7.08), (0, 1.76, 0.28), 0.39, orbit)
    move(17, "seal", (0, 2.36, 6.18), (0, 2.11, 0.31), 0.51)
    move(18, "withheld", (-0.53, 2.19, 5.72), (0, 2.08, 0.34), 0.20, orbit)
    move(19, "both", (0.07, 5.60, 5.47), (0, 1.72, 0.05), -0.34, cutaway_pan)
    move(20, "hours", (0, 2.12, 6.86), (0, 2.06, 0.25), 0.55)
    move(21, "arrival", (-1.24, 1.86, 5.42), (0, 1.85, 0.05), 0.31, orbit)
    move(22, "whisper", (0.08, 3.06, 6.76), (0, 2.89, 0.16), 0.46)
    move(23, "three", (0, 3.19, 7.08), (0, 3.12, 0.13), 0.61)
    whip(24, "ignition", (0, 1.46, 7.68), (-2.6, 2.22, 0.1), -0.33, 0.30)
    move(25, "exchange", (1.48, 5.94, 7.05), (0, 2.05, 0.1), 0.57, start=30.8)
    follow(26, "sprint", V(-1.37, 1.52, 7.17), V(0, 1.91, 0.17), V(0.26, 0.98, 6.8), V(0, 1.83, 0.18), -4)
    follow(27, "spokes", V(0.32, 0.52, 6.78), V(0, 1.7, 0.23), V(2.97, 0.82, 6.43), V(0, 1.65, 0.29), 3)
    z = road(T[28])
    move(28, "riddle", (1.98, 1.35, z + 7.1), (0, 2.22, z + 0.3), 1.04)
    move(29, "answer", (-1.53, 4.50, 8.77), (0, 2.66, 0.23), 0.28, orbit)
    follow(
        30, "bada", V(3.31, 1.68, 3.04), V(0.78, 1.75, 0.1), V(3.4, 1.22, 2.21), V(0.78, 1.84, 0.16), 4
    )
    follow(
        31,
        "chhota",
        V(-3.31, 1.53, 3.04),
        V(-0.78, 1.71, 0.08),
        V(-3.38, 1.45, 2.21),
        V(-0.78, 1.75, 0.16),
        -4,
    )
    follow(32, "chase", V(-1.7, 0.8, 6.65), V(0, 1.77, 0.15), V(1.06, 2.46, 7.43), V(0, 1.93, 0.1))
    follow(33, "lead", V(-1.2, 4.63, -6.65), V(0, 1.56, 0), V(0.92, 3, -6.81), V(0, 1.94, 0.35), 3)
    follow(34, "photo", V(0.57, 1.48, 10.81), V(0, 2.94, 0.1), V(-0.68, 1.69, 8.61), V(0, 2.32, 0.23))
    move(35, "wisdom", (-0.46, 1.6, 6.38), (0, 1.92, 0.44), 3.47, crane_up)
    return shots


shader = """
void deform(inout vec3 p,inout vec3 n){}
void paint(inout vec3 col,int k,vec3 p,vec3 n,float nl,float a,float grit){
    if(k==20){
        vec2 uv=p.xz;
        float dust=texture(field,uv*.073).y;
        float track=smoothstep(.05,.16,abs(abs(p.x)-.78));
        col=vec3(.99,.695,.424)*(.54+.46*col)+.16*(dust-.5)+.09*grit-.07*(1.-track);
        col-=.10*smoothstep(.82,.87,texture(field,uv*.32).x);
    }
    if(k>=80 && k<=89){
        vec3 c=k==80?vec3(1.36,.025,.08):k==81?vec3(.035,.47,1.56):
            k==82?vec3(.093,.061,.144):k==83?vec3(1.16,1.11,.97):
            k==84?vec3(.12,.72,.55):k==85?vec3(1.26,.54,.035):
            k==86?vec3(.30,.67,.212):k==87?vec3(.93,.38,.21):
            k==88?vec3(.14,.659,.768):vec3(1.14,.83,.405);
        float facing=max(dot(normalize(eye-p),n),0.);
        col=c*(.57+.5*smoothstep(-.48,.42,nl))+.06*grit;
        if(k<84)col+=.43*pow(max(0.,dot(n,normalize(light+normalize(eye-p)))),28.);
        if(facing<.14)col*=.36;
        if(k==80||k==85)col.r*=1.+2.2*storm;
    }
}
"""


def building(m, x, z, j):
    A = rot(-np.sign(x) * pi / 2)
    o = V(x, 0, z)
    h = 3.2 + 0.47 * (j % 4)

    def block(a, b, c, size, k):
        m.box(o + A @ V(a, b, c), size, k, R=A)

    block(0, h / 2, -1.58, (5.96, h, 3.12), [87, 88, 89, 84][j % 4])
    block(0, 0.19, 0, (6, 0.38, 0.12), 38)
    block(0, h, -0.4, (6.15, 0.21, 1.65), 44)
    block(0, h + 0.16, 0, (6, 0.12, 0.86), 87)
    block(0, 1.25, 0.06, (1.33, 2.5, 0.14), 44)
    for d in SIDES:
        block(d * 1.89, 1.99, 0.03, (1.25, 1.52, 0.15), 31)
        block(d * 1.89, 1.99, 0.14, (1.07, 1.37, 0.12), 35)
        for r in [-0.27, 0, 0.27]:
            block(d * 1.89 + r, 1.99, 0.21, (0.034, 1.39, 0.05), 48)
    for i in range(9):
        block((i - 4) * 0.37, 2.72, 0.37, (0.37, 0.22, 0.79), 83 if i % 2 else 80)
    signboard(
        m,
        o + A @ V(0, 3.07, 0.13),
        ["चाय • पान", "साइकिल • CYCLE", "ढाबा • DHABA"][j % 3],
        (2.86, 0.62),
        A,
    )


def world(m):
    m.box(V(0, -0.06, 24), (98, 0.12, 162), 20)
    for d in SIDES:
        for j in range(-3, 14):
            z = j * 6
            if j % 4 == 2:
                p = V(d * 5.1, 0, z)
                m.rod(p, p + 4 * up, 0.19, 44)
                for k in range(6):
                    m.ball(
                        p + V(0.65 * cos(k * 2), 3.84 + 0.49 * sin(k * 2), 0.83 * sin(k * 2)),
                        1.28,
                        86,
                        n=10,
                        m=7,
                    )
            else:
                building(m, d * 5.42, z, j + (d == 1))
            a = V(d * 4.18, 5.72, z)
            m.rod(a - 5.72 * up, a, 0.059, 44)
            for k in range(6):
                p = a + V(0, -0.028 * k * (6 - k), k)
                q = a + V(0, -0.028 * (k + 1) * (5 - k), k + 1)
                m.rod(p, q, 0.015, INK, n=5)
                m.box(a + V(-d * 0.54, -5.28, k), (0.09, 0.85, 0.11), 44)
            m.rod(a + V(-d * 0.54, -5.05, 0), a + V(-d * 0.54, -5.05, 6), 0.05, 44)
            m.rod(a + V(-d * 0.54, -4.92, 0), a + V(-d * 0.54, -4.92, 6), 0.044, 83)
    for j in range(-2, 10):
        z = j * 8 - 3
        if z in (5, 53):
            continue
        for k in range(20):
            x = (k - 10) * 0.42
            h = 5.01 + 0.04 * x * x
            a = V(x, h, z)
            b = V(x + 0.42, 5.01 + 0.04 * (x + 0.42) ** 2, z)
            m.rod(a, b, 0.014, INK, n=5)
            m.add(
                np.array([[a, b], [(a + b) / 2 - 0.44 * up, (a + b) / 2 - 0.44 * up + V(0.002, 0, 0)]]),
                [80, 85, 84, 83, 81][(j + k) % 5],
                closed=False,
            )
    for z in [0, FINISH]:
        m.box(V(0, 0.007, z + 1.11), (7, 0.014, 0.16), 83)
    gate(m, FINISH, 4.65, 5.2)
    # At the far end of the street the original lane recedes into a plaster facade.
    panel(m, (0, 3, -19), (16, 6), weathered_texture("plaster", seed=2))
    signboard(m, V(0, 3.6, -18.9), "गाँव रेस • RACE", (5, 1.1))


def checks(m, c, w, h, cols=12, rows=2, A=eye3):
    for j in range(rows):
        for i in range(cols):
            p = c + A @ V(w * ((i + 0.5) / cols - 0.5), h * ((j + 0.5) / rows - 0.5), 0)
            m.box(p, (w / cols, h / rows, 0.029), INK if (i + j) % 2 else WHITE, R=A)


def gate(m, z, h, w):
    for d in SIDES:
        p = V(d * (w / 2 + 0.05), 0, z)
        m.rod(p, p + up * (h + 0.53), 0.066, 44)
        m.ball(p + up * (h + 0.56), 0.114, 48)
    for y in SIDES:
        checks(m, V(0, h + y * 0.415, z), w, 0.174, 24, 1)
    for A in [eye3, rot(pi)]:
        signboard(m, V(0, h, z) + A[:, 2] * 0.036, "गाँव रेस • FINISH", (w, 0.68), A, "#92212a")


def ring(m, c, r, tube, k, A=eye3, n=42):
    a = np.linspace(0, 2 * pi, n)[None, :]
    b = np.linspace(0, 2 * pi, 9)[:, None]
    rad = r + tube * np.cos(b)
    xyz = np.stack([rad * np.cos(a), rad * np.sin(a), tube * np.sin(b) + 0 * a], 2)
    m.add(xyz @ A.T + c, k)


def cycle(m, o, k, turn=0, A=eye3, s=1, plate=None):
    def p(x, y, z):
        return o + A @ V(x, y, z) * s

    def tube(a, b, r, mat=k):
        m.rod(p(*a), p(*b), s * r, mat, n=10)

    for d in SIDES:
        c = p(0, 0.56, 0.91 * d)
        B = A @ rot(pi / 2)
        ring(m, c, 0.504 * s, 0.056 * s, INK, B)
        ring(m, c, 0.45 * s, 0.022 * s, WHITE, B)
        ring(m, c, 0.423 * s, 0.022 * s, k, B)
        for a in np.arange(10) * pi / 5 - turn:
            m.rod(c, c + B @ V(0.435 * cos(a), 0.435 * sin(a), 0) * s, 0.0075 * s, 35, n=5)
        m.rod(c - A[:, 0] * 0.12 * s, c + A[:, 0] * 0.12 * s, 0.054 * s, 48)
        contact_shadow(m, c - 0.56 * s * up, 0.34 * s)
        for side in SIDES:
            tube((side * 0.083, 0.56, 0.91 * d), (side * 0.072, 1.42, 0.74 if d > 0 else -0.21), 0.044)
    for a, b in [
        ((0, 0.56, -0.91), (0, 0.53, 0.025)),
        ((0, 0.53, 0.025), (0, 1.48, -0.22)),
        ((0, 0.53, 0.025), (0, 1.47, 0.74)),
        ((0, 1.35, -0.2), (0, 1.46, 0.74)),
        ((0, 1.31, 0.75), (0, 1.92, 0.64)),
    ]:
        tube(a, b, 0.062)
    m.ball(p(0, 1.49, -0.24), s * V(0.21, 0.082, 0.31), INK, R=A)
    tube((-0.55, 1.92, 0.63), (0.55, 1.92, 0.63), 0.037, 83)
    for d in SIDES:
        tube((d * 0.36, 1.92, 0.63), (d * 0.56, 1.92, 0.63), 0.051, INK)
        m.ball(p(d * 0.295, 1.925, 0.63), 0.071 * s, 48)
    ring(m, p(-0.09, 0.53, 0.025), 0.156 * s, 0.032 * s, 48, A @ rot(pi / 2), 22)
    for h in [-0.14, 0.14]:
        tube((-0.09, 0.53 + h, 0.025), (-0.09, 0.56 + h * 0.46, -0.91), 0.014, INK)
    if plate:
        signboard(m, p(0, 1.73, 0.83), plate, (1.13, 0.38), A, "#b71227" if k == RED else "#1045a2")
    else:
        m.ball(p(0, 1.67, 0.77), s * V(0.16, 0.157, 0.109), 48, R=A)
        m.ball(p(0, 1.67, 0.82), s * V(0.13, 0.127, 0.101), 83, R=A)
    return [p(d * 0.46, 1.92, 0.63) for d in SIDES]


def rider(m, t, i, o, paint, dist=0, jump=None, expression="proud", plate=False, hover=0, yaw=0):
    A = rot(yaw)
    handles = cycle(m, o, paint, dist / 0.56, A, plate=("बड़ा भाई", "छोटा भाई")[i] if plate else None)
    feet = []
    lift = 0
    off = V(0, 0, 0)
    if jump is not None:
        lift = 4 * jump * (1 - jump)
        off = V(
            (1 - 2 * i) * 2 * LANE * ease(0, 1, jump), (0.83 + 0.45 * i) * lift, (-1) ** i * 0.76 * lift
        )
        handles = [
            o + off + V((0.46 + 0.21 * lift) * d, 1.92 + 0.71 * lift, 0.63 - 0.43 * lift) for d in SIDES
        ]
    for d in SIDES:
        angle = dist / 1.46 + 0.34 + i * pi / 2
        axle = o + A @ V(0.12 * d, 0.53, 0.025)
        pedal = axle + A @ V(0.11 * d, d * 0.215 * cos(angle), d * 0.215 * sin(angle))
        m.rod(axle, pedal, 0.027, 48)
        m.box(pedal, (0.19, 0.05, 0.23), INK, R=A)
        m.box(pedal + A @ V(0.096 * d, 0, 0), (0.01, 0.025, 0.154), 85, R=A)
        foot = pedal + A @ V(-0.043 * d, 0.032 + (hover if d > 0 else 0) + 0.19 * lift, -0.102) + off
        feet.append((foot, None))
        m.ball(foot + A @ V(0.04 * d, 0.072, 0.106), (0.103, 0.069, 0.187), PAINT[i], R=A)
        m.ball(foot + A @ V(0.04 * d, 0.024, 0.106), (0.104, 0.03, 0.19), 83, R=A)
    fast = dist > 0
    bank = 0.051 * sin(dist * 1.4 + i) if fast else 0.09 * lift * (1 - 2 * i)
    return pose(
        m,
        t,
        (big, little)[i],
        o + A @ V(0, 0.2, -0.23) + off,
        yaw=yaw,
        turn=-yaw * 0.62 + {"bada": 0.42, "chhota": -0.42}.get(m.shot, 0),
        lean=0.45 if fast else 0.18,
        bank=bank,
        feet=feet,
        hands=handles,
        nod=0.06 if fast else 0,
        expression=expression,
    )


def dust(m, o, t, i):
    for j in range(19):
        u = (j * 0.618 + t * 1.83 + i * 0.36) % 1
        d = 1 - 2 * (j % 2)
        p = o + V(d * (0.14 + 0.85 * u), 0.08 + (0.5 + 0.4 * sin(j * 5)) * u, -0.9 - 3.6 * u)
        m.air.emit(p, 0.11 + 0.52 * u, 0.74 * (1 - u), 1, j * 0.52)
        m.ball(
            p + V(0.09, 1.31 * u * (1 - u), 0.12), 0.051 * (1 - u) + 0.008, 85 if j % 3 else 44, n=6, m=4
        )
        if j % 3 == 0 and m.shot not in ("bada", "chhota"):
            h = o + V(d * (0.62 + 0.58 * u), 0.31 + 0.37 * (j % 7), 1.6 - u * 4.8)
            m.rod(h, h - V(0, 0, 0.7 + u), 0.012, 83, n=5)


def race(m, t):
    name = m.shot
    frozen = name == "riddle"
    time = T[28] if frozen else t
    z = road(time)
    replay = name == "answer"
    swapping = name in ("ignition", "exchange", "answer")
    start, end = (35.25, 36.13) if replay else (30.61, 31.28)
    u = min(1, max(0, (t - start) / (end - start)))
    if swapping:
        z = 0
    for i, d in enumerate(SIDES):
        jump = u if swapping and 0 < u < 1 else None
        switched = not swapping or u == 1
        side = -d if switched else d
        lead = 0.29 * d * sin(time * 3.35) * ease(0, 2, z)
        o = V(side * LANE, 0, z + lead)
        if jump is None:
            rider(
                m,
                time,
                i,
                o,
                PAINT[1 - i if switched else i],
                z + lead,
                expression="angry" if z else "eyes_wide",
            )
        else:
            rider(m, time, i, o, PAINT[i], jump=jump, expression="shocked")
        if z > 0:
            dust(m, o, time, i)
    if name == "ignition":
        m.uniforms.update(flash=0.34 * sin(pi * ease(30.49, 30.82, t)), burst=(0, 1, 0))
    if frozen:
        question(m, V(0.1, 3.91, z + 0.47), 1 + 0.08 * sin(9 * t))
    if replay:
        h = 5.31 + 0.16 * (1 - ease(35.01, 35.18, t))
        signboard(m, V(0, h, 0.64), "साइकिल बदल लो!", (3.41, 0.78), roll(0.045), "#97132a", "#fff3a4")
        for d in SIDES:
            m.rod(V(d * 1.45, h + 0.28, 0.62), V(d * 1.45, 7, 0.62), 0.021, 44)
        sparkle_glint(m, V(1.43, h + 0.16, 0.44), t - 35.356)


def question(m, p, s):
    m.ball(p, V(0.48, 0.425, 0.146) * s, INK)
    m.ball(p + V(0, 0, 0.025), V(0.456, 0.40, 0.15) * s, 13 if m.shot == "viewer" else 83)
    for i in range(2):
        m.ball(p + V(-0.27 - 0.11 * i, -0.39 - 0.16 * i, 0) * s, (0.096 - 0.03 * i) * s, 83)
    a = np.linspace(-pi / 2, pi, 17)
    dots = [p + V(0.127 * cos(x), 0.108 + 0.119 * sin(x), 0.187) * s for x in a]
    dots.insert(0, p + V(0, -0.084, 0.187) * s)
    for x, y in zip(dots, dots[1:]):
        m.rod(x, y, 0.041 * s, 80)
        m.ball(y, 0.041 * s, 80)
    m.ball(p + V(0, -0.208, 0.19) * s, 0.047 * s, 80)


def papa(m, t, o, hands=None, face="talking"):
    h, H = pose(m, t, father, o, hands=hands, expression=face, nod=0.06 * sin(9 * t))

    def at(x, y, z):
        return h + H @ V(x, y, z)

    for j in range(4):
        m.ball(
            at(0, 0.25 + 0.077 * j, -0.04),
            (0.568 - j * 0.024, 0.162, 0.503),
            85,
            R=H @ roll((1 - 2 * (j % 2)) * 0.14),
            n=28,
        )
    m.ball(at(-0.28, 0.37, 0.386), (0.112, 0.145, 0.065), 48, R=H)
    for d in SIDES:
        m.ball(at(d * 0.132, -0.14, 0.447), (0.156, 0.048, 0.044), INK, R=H @ roll(-d * 0.16))
        m.ball(at(d * 0.255, -0.132, 0.424), (0.083, 0.033, 0.041), INK, R=H @ roll(d * 0.65))
    return h, H


def cash(m, p, size=1):
    # A band, printed rosette and exposed note edges on a bundled stack.
    for j in range(9):
        a = roll(0.013 * sin(j * 3))
        q = p + V(0.014 * cos(3 * j), 0.035 * (j - 4), -0.03 * j) * size
        m.box(q, V(1.43, 0.59, 0.035) * size, 84 if j % 2 else 83, R=a)
    m.box(p + V(0, 0.012, -0.132) * size, V(0.29, 0.931, 0.305) * size, 48)
    face = p + V(0, -0.14, 0.023) * size
    for d in SIDES:
        m.ball(face + V(d * 0.57, 0, 0) * size, V(0.127, 0.228, 0.02) * size, 84)
        ring(m, face + V(d * 0.57, 0, 0.017) * size, 0.083 * size, 0.011 * size, 48)
    panel(
        m,
        face + V(0, 0, 0.016) * size,
        (1.09 * size, 0.44 * size),
        signboard_texture("₹1,00,000", "#0b5044", "#ffef99", 2.48),
        lettering=True,
    )
    return face + V(0.46, 0.19, 0.05) * size


def table(m, y=1.1):
    m.box(V(0, y - 0.105, 0), (3.65, 0.21, 1.76), 44)
    m.box(V(0, y - 0.09, 0.88), (3.68, 0.083, 0.05), 48)
    for d in SIDES:
        m.box(V(d * 1.36, y / 2 - 0.07, 0.42), (0.19, y, 0.19), 44)


def miniature(m, t):
    together = m.shot == "both"
    table(m)
    gate(m, -0.86, 2.52, 2.61)
    checks(m, V(0.42, 1.106, 0), 1.72, 0.24, 12, 2, rot(pi / 2) @ tilt(-pi / 2))
    for i, d in enumerate(SIDES):
        if together:
            progress = ease(23.50 + 0.31 * i, 25.23 + 0.31 * i, t)
        elif i == 0:
            progress = ease(2.106, 3.77, t)
        else:
            progress = ease(3.15, 4.43, t)
        x = -0.83 + 1.76 * progress
        if not together:
            x += (0.45 if i == 0 else 0) * (1 - progress) - (0.22 if i == 1 else 0) * progress
        o = V(x, 1.126, (-0.5 if together else -0.44) * d)
        cycle(m, o, PAINT[i], progress * 10.7, rot(pi / 2), 0.36)
        if not together and i == 1:
            sticky_note_label(m, o + V(0, 0.97, 0.04), "आख़िरी", t - 2.697, (0.81, 0.26))
        if together:
            sparkle_glint(m, V(0.51, 1.44, -0.41 * d), t - 24.676, 0.62)
    if together:
        cash(m, V(0, 3.24, -0.67), 0.72)


def prize_scene(m, t):
    name = m.shot
    if name in ("last", "stripe", "both"):
        miniature(m, t)
    elif name == "offer":
        gate(m, -1.86, 4.19, 4.01)
        spread = ease(0.55, 1.32, t)
        papa(
            m,
            t,
            V(0, 0, -0.62),
            [V((0.48 + 0.4 * spread) * d, 1.87 + 0.49 * spread, -0.21) for d in SIDES],
        )
        for i, d in enumerate(SIDES):
            pose(
                m,
                t,
                cast[i],
                V(1.14 * d, 0, -0.22),
                yaw=-d * 0.69,
                turn=-d * 0.34,
                expression="eyes_wide",
            )
        m.box(V(0, 0.42, 0.56), (1.56, 0.84, 0.67), 44)
        cash(m, V(0, 1.18, 0.62), 0.74)
    elif name in ("fortune", "prize"):
        hook = name == "fortune"
        table(m, 1.15)
        gate(m, -1.72, 4.13 if hook else 4.19, 2.68)
        y = 1.98 if hook else 1.58 + 0.56 * ease(4.47, 5.16, t)
        p = V(0, y, 0.48)
        papa(m, t, V(0, 0, -0.94), [p + V(d * 0.765, -0.16, -0.06) for d in SIDES], "proud")
        tip = cash(m, p)
        sparkle_glint(m, tip, t - (0.04 if hook else 4.765))
        sparkle_glint(m, tip - V(0.89, 0.33, 0), t - 5.356)
    elif name == "flag":
        a = 1.86 * ease(13.10, 13.62, t)
        A = roll(-a)
        pivot = V(0.19, 2.29, 0.42)
        h, H = papa(m, t, V(-0.23, 0, 0), [V(-0.37, 2.61, 0.53), pivot], "eyes_wide")
        whistle = h + H @ V(0, -0.228, 0.54)
        m.ball(whistle, (0.074, 0.077, 0.143), 48)
        m.rod(whistle, whistle + V(-0.22, 0, 0.04), 0.042, 48)
        m.rod(pivot - 0.24 * A[:, 1], pivot + 1.24 * A[:, 1], 0.039, 44)
        checks(m, pivot + A @ V(0.38, 0.87, 0), 0.78, 0.67, 5, 4, A)
        for i in range(3):
            q = whistle + V(-0.27, 0.09 * (i - 1), 0)
            m.rod(q, q + V(-0.24 * ease(13.09, 13.24, t), 0.09 * (i - 1), 0.01), 0.022, 83)
    else:
        y = 1.73 - 0.52 * (1 - ease(21.11, 21.65, t))
        held = name == "withheld"
        p = V(0, y, 0.59)
        papa(m, t, V(0, 0, -0.34), [p + V(d * 1.039, 0, 0.01) for d in SIDES], "thinking")
        m.box(p, (2.16, 0.89, 0.12), 44)
        m.box(p + V(0, 0, 0.06), (2.069, 0.811, 0.012), 83)
        stamp_slam(m, p + V(0, 0, 0.068), "शर्त: दोनों साइकिल पार करें", t - 21.883, (2.03, 0.68))
        if held:
            cash(m, V(0, 2.36, 0.68 - 0.27 * ease(22.65, 23.49, t)), 0.62)


def stall(m):
    panel(m, V(0, 2.41, -1.12), (8, 4.82), weathered_texture("plaster", 7))
    panel(m, V(0, 0.46, -1.08), (8, 0.92), weathered_texture("tile"), repeat=(4, 1))
    m.box(V(0, 1.94, -0.99), (4.49, 2.75, 0.11), 44)
    m.box(V(0, 1.97, -0.91), (4.23, 2.51, 0.09), 35)
    for d in SIDES:
        for j in range(4):
            p = V(d * (1.1 + 0.22 * j), 2.13, -0.73)
            m.rod(p, p + V(0, 0.35, 0), 0.085, 84 if j % 2 else 85)
            m.ball(p + 0.36 * up, (0.091, 0.046, 0.091), 48)
    hindi_signboard(m, V(0, 3.89, -0.82), "चाय • पान", "CHAI", (3.13, 0.93), background="#095147")
    for j in range(17):
        p = V((j - 8) * 0.38, 4.62, -0.26)
        m.box(p, (0.38, 0.17, 1.76), 83 if j % 2 else 80, R=tilt(0.16))
        m.ball(p + V(0, -0.17, 0.83), (0.193, 0.174, 0.07), 83 if j % 2 else 80)
    for d in SIDES:
        m.rod(V(d * 1.92, 0, 0.44), V(d * 1.92, 4.49, 0.44), 0.071, 44)


def animals(m, t):
    # Short-legged pup. The biscuit moves with the crow once it snatches it.
    grab = ease(9.34, 9.63, t)
    fly = ease(9.61, 10.59, t)
    p = V(-0.61 + 0.18 * ease(6.91, 7.32, t), 0.39 + 0.072 * sin(13 * t), 1.32)
    m.ball(p, (0.38, 0.211, 0.21), 85)
    for d in SIDES:
        for j in SIDES:
            q = p + V(0.2 * d, 0, 0.114 * j)
            m.rod(q, q * V(1, 0, 1) + 0.06 * up, 0.062, 85)
            m.ball(q * V(1, 0, 1) + 0.06 * up, (0.097, 0.06, 0.064), 83)
    h = p + V(0.21, 0.26, 0)
    m.ball(h, (0.263, 0.247, 0.236), 85)
    for d in SIDES:
        m.ball(h + V(d * 0.202, 0.015, 0.028), (0.091, 0.198, 0.106), 44, R=roll(0.44 * d))
        m.ball(h + V(0.09 * d, 0.044, 0.209), 0.039, INK)
    m.ball(h + V(0.02, -0.081, 0.224), (0.13, 0.112, 0.09), 83)
    m.ball(h + V(0.04, -0.04, 0.3), 0.056, INK)
    m.ball(h + V(0.025, -0.183, 0.23), (0.051, 0.09, 0.028), 30)
    m.rod(p - V(0.28, 0, 0), p + V(-0.53, 0.28, 0.16 * sin(t * 24)), 0.043, 85)
    q = V(0.66 - 0.28 * grab + 0.38 * fly, 0.55 - 0.28 * grab + 0.78 * fly, 1.46)
    m.ball(q, (0.203, 0.177, 0.13), INK)
    m.ball(q + V(-0.121, 0.147, 0), 0.139, INK)
    m.ball(q + V(-0.165, 0.173, 0.116), 0.032, 83)
    m.ball(q + V(-0.176, 0.173, 0.135), 0.019, INK)
    beak = q + V(-0.269, 0.103, 0.077)
    m.ball(beak, (0.106, 0.037, 0.05), 85)
    m.ball(q + V(0.08, 0.01, 0.123), (0.179, 0.08, 0.043), 35, R=roll(0.34 + fly * sin(t * 32)))
    biscuit = V(0.02, 0.117, 1.61) * (1 - grab) + (beak + V(-0.048, -0.085, 0.04)) * grab
    m.ball(biscuit, (0.11, 0.112, 0.031), 48)
    if t > 9.5:
        emotion_icon(m, h + V(0.05, 0.41, 0.17), "!", 0.83)


def tea(m, t):
    stall(m)
    timer = m.shot == "hours"
    one = m.shot == "heckle"
    late = m.shot == "theft"
    table(m, 0.98)
    for i, d in enumerate(SIDES):
        x = d * 0.67
        p = V(x, 0, 0)
        laugh = sin(17 * t + d) * 0.105 if 6.981 <= t < 7.72 else 0
        hands = [p + V(0.44 * j, 1.88 + abs(laugh), 0.32) for j in SIDES]
        if i == 0:
            if one:
                hands[0] = p + V(-0.33, 2.59 + 0.05 * sin(12 * t), 0.46)
            if late:
                hands[1] = p + V(0.78, 2.31 - 0.67 * ease(8.87, 9.71, t), 0.56)
        if timer:
            hands[1] = p + V(0.13, 2.47, 0.52)
        mood = (
            ("shocked" if t < 26.46 + i * 0.25 else "proud")
            if timer
            else ("talking" if i == 0 and (one or late) else "happy" if t >= 6.981 else "eyes_wide")
        )
        h, H = pose(
            m,
            t,
            cast[4 + i],
            p,
            turn=-d * 0.19,
            nod=0.22 if timer and mood == "proud" else laugh,
            bob=laugh,
            hands=hands,
            expression=mood,
        )
        if timer:
            emotion_icon(m, h + V(0.33 * d, 0.56 + 0.09 * sin(t * 6), 0.25), "zzz", 1.39)
        cup = V(x, 0.99, 0.64)
        m.shape(cup, [0.1, 0.111, 0.145, 0.132, 0.001], [0, 0.024, 0.301, 0.31, 0.279], 44)
        steam_ribbon(m, cup + 0.3 * up, t + i, 0.82)
    if not timer:
        animals(m, t)
        if late:
            checks(m, V(0, 0.02, 1.88), 2.29, 0.21, 14, 2, tilt(-pi / 2))
    else:
        # Mask the seconds readout with a clock face calibrated to story hours.
        elapsed = max(0, t - 25.76)
        size = 1.36 * (0.68 + 0.42 * ease(0, 0.08, elapsed) - 0.10 * ease(0.08, 0.16, elapsed))
        p = V(0, 1.83, 0.95)
        stopwatch_timer(m, p, elapsed, 1.36)
        m.ball(p + V(0, 0, 0.152) * size, V(0.349, 0.349, 0.017) * size, 35)
        a = 4 * pi * ease(25.76, 27.14, t)
        hub = p + V(0, 0.047, 0.176) * size
        m.rod(hub, hub + V(sin(a), cos(a), 0) * 0.258 * size, 0.021, 85)
        m.ball(hub, 0.042, 83)
        label = "2 घंटे" if t >= 26.46 - 1 / 60 else "समय"
        panel(
            m,
            p + V(0, -0.1, 0.21) * size,
            (0.56 * size, 0.214 * size),
            signboard_texture(label, "#9e1726", "#fff2cd", 2.62),
            lettering=True,
        )


def standoff(m, t):
    if m.shot in ("heat", "toe", "risk"):
        # The foot withdraws while the crank stays fixed.
        hover = 0.26 - 0.19 * ease(16.02, 17.14, t) + 0.21 * ease(17.153, 17.88, t)
        rider(m, 14.2, 0, V(0, 0, 0), RED, hover=hover, expression="sweat")
        if m.shot == "risk":
            scale = 0.46 + 0.34 * ease(17.153, 17.801, t) + 0.05 * sin(13 * t)
            c = V(0.43, 1.32, -0.12)
            m.ball(c, V(0.046, 0.234, 0.234) * scale, 13)
            emotion_icon(m, c + V(0.098, 0, 0.019), "!", scale * 0.91)
        return
    if m.shot == "viewer":
        h, H = rider(m, t, 1, V(0, 0, 0), BLUE, expression="thinking")
        question(m, h + V(0.29, 0.73 + 0.063 * sin(9 * t), 0.12), 0.675)
        return
    for i, d in enumerate(SIDES):
        if m.shot in ("red", "blue") and i != (m.shot == "blue"):
            continue
        introducing = m.shot in ("red", "blue", "split")
        expression = ("proud", "happy")[i] if introducing else ("worried", "smirk")[i]
        h, H = rider(
            m,
            t if introducing else 13.94,
            i,
            V(d * LANE, 0, 0),
            PAINT[i],
            expression=expression,
            plate=introducing,
            yaw=-0.26 * d if introducing else 0,
        )
        if introducing:
            sparkle_glint(m, V(d * 0.88, 1.46, 0.96), t - (11.453 if i == 0 else 12.476), 0.84)
        else:
            emotion_icon(m, h + V(0.4 * d, 0.24 - 0.55 * ((t + 0.3 * i) % 1), 0.38), "sweat", 0.76)
    if m.shot in ("stalemate", "wait"):
        checks(m, V(0, 0.023, 1.12), 3.28, 0.238, 22, 2, tilt(-pi / 2))


def beard(m, h, H):
    def local(x, y, z):
        return h + H @ V(x, y, z)

    for d in SIDES:
        ring(m, local(0.154 * d, -0.044, 0.467), 0.128, 0.016, INK, H, 28)
        m.rod(local(0.28 * d, -0.044, 0.47), local(0.501 * d, -0.023, 0), 0.012, 48)
        m.ball(local(0.405 * d, 0.158, -0.07), (0.13, 0.26, 0.33), 13, R=H)
        m.ball(local(0.146 * d, -0.163, 0.457), (0.157, 0.043, 0.033), 13, R=H @ roll(-d * 0.18))
    m.rod(local(-0.042, -0.044, 0.471), local(0.042, -0.044, 0.471), 0.018, 48)
    for j in range(-4, 5):
        x = j * 0.082
        m.ball(
            local(x, -0.49 + 2.42 * x * x, 0.283 - 0.45 * x * x),
            (0.128, 0.214 - 0.08 * abs(x), 0.129),
            13,
            R=H @ roll(x),
            n=17,
        )
    m.ball(local(0, 0.392, -0.16), (0.25, 0.122, 0.25), 13, R=H)


def old_man(m, t):
    whisper = m.shot in ("whisper", "three")
    final = m.shot == "wisdom"
    if whisper:
        lean = ease(28.567, 29.12, t)
        for i, d in enumerate(SIDES):
            h, H = pose(
                m,
                t,
                cast[i],
                V(1.014 * d, 0, 0.42),
                yaw=-d * 0.69,
                bank=0.08 * d,
                expression="eyes_wide" if t >= 29.588 else "thinking",
            )
            ear = h + H @ V(-0.433 * d, -0.054, 0.255)
            m.ball(ear, (0.091, 0.125, 0.083), 85)
            if t >= 29.004:
                for j in range(3):
                    u = (t * 2.1 + j / 3) % 1
                    p = V(0.26 * d, 2.98, 0.51) * (1 - u) + ear * u
                    m.ball(p + V(0, 0.11 * sin(pi * u), 0.37), 0.031, 46)
        o = V(0, 0, -0.69)
        hands = [V(-0.51, 1.78, -0.01), V(0.28, 2.16 + 0.62 * lean, 0.65)]
        h, H = pose(
            m,
            t,
            elder,
            o,
            lean=0.39 * lean,
            bob=0.25,
            nod=0.14 * lean,
            turn=0.35 * cos(5.3 * (t - 29)),
            hands=hands,
            expression="talking",
        )
        stick = hands[0]
        foot = V(-0.54, 0, 0)
        if m.shot == "three" and t >= 29.57:
            sticky_note_label(m, V(0, 3.99, 0.23), "3 शब्द", max(0, t - 29.588), (0.99, 0.39))
    else:
        dt = t - (45.224 if final else 27.74)
        phase = dt * 1.81
        yaw = -0.15 if final else 0.64
        R = rot(yaw)
        start = V(0.18, 0, -0.54) if final else V(-0.55, 0, -0.64)

        def at(step, side):
            return start + R @ V(0.182 * side, 0, 0.45 * (step + 0.5))

        feet = steps(phase, at)
        o = start + R @ V(0, 0, 0.45 * phase)
        foot = feet[0][0] + R @ V(-0.376, 0, 0.28)
        stick = foot + V(0, 1.67, 0)
        hands = [stick, o + R @ V(0.521, 1.56, 0.06 + 0.36 * cos(phase * pi))]
        h, H = pose(
            m,
            t,
            elder,
            o,
            yaw=yaw,
            turn=-0.81 * yaw,
            lean=0.08,
            feet=feet,
            hands=hands,
            bob=0.053 * sin(phase * pi) ** 2,
            expression="happy" if final else "smirk",
        )
        m.shape(o, [0.379, 0.397, 0.342, 0.345], [0.99, 1.044, 1.45, 1.58], 13, depth=0.79)
        if final:
            gate(m, -3.86, 4.12, 4.23)
            pole = V(0.972, 0, 0.53)
            m.rod(pole, pole + 1.36 * up, 0.042, 44)
            R = rot(pi * ease(46.86, 47.26, t))
            for d in SIDES:
                B = R @ rot(0 if d == 1 else pi)
                p = pole + up * 1.31
                signboard(
                    m,
                    p + B[:, 2] * 0.05,
                    "कौन जीता?" if d == -1 else "लाल या नीली?",
                    (1.11, 0.39),
                    B,
                    "#1a3546",
                )
                for i in range(2):
                    m.ball(p + B @ V(0.199 * (2 * i - 1), -0.276, 0.03), 0.086, PAINT[i])
    beard(m, h, H)
    m.rod(foot, stick + up * 0.14, 0.037, 44)
    m.ball(stick + up * 0.14, (0.126, 0.07, 0.062), 48)
    contact_shadow(m, foot, 0.116)


def animate(m, t):
    name = m.shot
    if name in ("fortune", "offer", "last", "stripe", "prize", "flag", "seal", "withheld", "both"):
        prize_scene(m, t)
    elif name in ("laugh", "heckle", "theft", "hours"):
        tea(m, t)
    elif name in ("arrival", "whisper", "three", "wisdom"):
        old_man(m, t)
    elif name in ("red", "split", "blue", "stalemate", "heat", "toe", "risk", "viewer", "wait"):
        standoff(m, t)
    else:
        race(m, t)


scene = Scene(
    T[-1],
    schedule(),
    world,
    animate,
    cast=cast,
    shader=shader,
    music=0.36,
    cues=[
        (11.85, "pass"),
        (13.09, "chime"),
        (17.80, "click"),
        (21.883, "thump"),
        (26.46, "click"),
        (29.588, "chime"),
        (30.5, "pass"),
        (31.32, "thump"),
        (31.6, "wind"),
        (33.59, "click"),
        (35.01, "chime"),
        (36.28, "pass"),
        (39.35, "wind"),
        (43.88, "pass"),
        (47.024, "chime"),
    ],
)
