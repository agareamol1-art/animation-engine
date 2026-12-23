"""Meel patthar. Scene units are head widths. +Y is up, road runs along Z."""

from math import cos, pi, sin
from functools import lru_cache

import numpy as np

from engine.audit import cue_sheet
from engine.camera import Shot, crane_up, cutaway_pan, orbit, push_in
from engine.characters import CharacterSpec, head_form, _material
from engine.core import (
    V,
    align,
    contact_shadow,
    ease,
    eye3,
    lathe,
    lerp,
    normals,
    roll,
    rot,
    roundmesh,
    tilt,
    unit,
    up,
)
from engine.effects import sparkle_glint
from engine.props import flip_calendar, hindi_signboard
from engine.scene import Scene
from engine.textures import panel, signboard_texture, weathered_texture

intro, who, inspect, year, cost, road, stone, hat = cue_sheet(__file__)
END = 158 / 30
SAAL, PENSION, KINARE, RANGTA, RAHA = 1.616, 2.441, 3.286, 4.515, 4.774
CAL = V(-2.27, 1.36, -1.26)
BOOK = V(-0.41, 0.039, 1.06)
PAIL = V(0.105, 0, 1.03)
SIGN = V(-1.89, 2.45, 1.48)
SPLAT = SIGN + V(0.946, -0.272, 0.067)
SHADOW = ((0, 1, 0), 10)
warm = dict(light="golden_hour", shadow=SHADOW, rim=0.85)
day = dict(light="morning", shadow=SHADOW, rim=0.82)
shots = [
    Shot(
        "splash",
        intro.start,
        [
            (-0.14, SPLAT + V(-0.054, 0.024, 0.54), SPLAT, 40),
            (who.start, SPLAT + V(0.016, 0, 0.32), SPLAT, 40),
            (0.31, (-0.53, 2.19, 1.82), (-0.32, 1.95, 0.34), 46),
            (0.54, (0.21, 2.02, 1.56), (-0.13, 1.69, 0.28), 53),
        ],
        sd=0.101,
        fast=((0.1, 0.43),),
        **day,
    ),
    push_in(
        "inspection",
        inspect.start,
        year.start - inspect.start,
        (1.32, 1.94, 2.64),
        (-0.19, 1.59, 0.34),
        0.5,
        51,
        **day,
    ),
    orbit(
        "year",
        year.start,
        cost.start - year.start,
        CAL + V(-0.33, 0.16, 1.23),
        CAL - V(0, 0.065, 0),
        0.44,
        49,
        **day,
    ),
    cutaway_pan(
        "pension",
        cost.start,
        road.start - cost.start,
        (-0.35, 1.62, 1.67),
        (-0.19, 0.39, 1.01),
        -0.33,
        66,
        light="conflict_dark",
        shadow=SHADOW,
    ),
    Shot(
        "verge",
        road.start,
        [
            (2.62, (-3.1, 1.62, 7.65), (-0.64, 1.49, 0), 65),
            (KINARE, (-1.93, 1.35, 6.85), (-1.06, 1.56, 0), 64),
            (3.98, (-0.1, 1.08, 5.57), (-0.19, 1.51, 0.12), 56),
        ],
        sd=0.15,
        **warm,
    ),
    crane_up(
        "stone",
        stone.start,
        hat.start - stone.start,
        (0.77, 0.91, 2.61),
        (0.515, 0.666, 0.56),
        0.94,
        52,
        **warm,
    ),
    Shot(
        "crown",
        hat.start,
        [
            (4.05, (0.38, 1.66, 4.16), (0.086, 1.41, 0.34), 51),
            (RANGTA, (1.08, 1.84, 3.92), (0.088, 1.45, 0.37), 50),
            (RAHA, (1.47, 1.99, 3.70), (0.081, 1.5, 0.38), 49),
            (5.51, (2.05, 2.17, 3.07), (0.021, 1.63, 0.36), 46),
        ],
        sd=0.155,
        **warm,
    ),
]

DADA = CharacterSpec(
    "Dadaji",
    skin="#CE8053",
    cheek="#EC714C",
    hair="#fff9df",
    body="#fffbf2",
    clothes="#ef501d",
    expression="thinking",
    toon=True,
)
INK, SKIN, COTTON, SILVER, VERMILION, AMBER, YELLOW, CEMENT, CAP = range(101, 110)
GREEN, ROAD, DUST, TILE, CLOUD, INDIGO, BRASS, LEAF, TEETH, MOUTH = range(110, 120)
# burst.xyz stores the three wet edges in world space. Flash stays off.
# Counter the engine's sunset tint on locally lit surfaces (including the paint).
SHADER = """
#define FACE_FILL vec3(.27,.23,.16)
void deform(inout vec3 p, inout vec3 n){}
void paint(inout vec3 col,int k,vec3 p,vec3 n,float nl,float a,float grit){
    // Bounce from the road keeps the front of the marker neutral at sunset.
    if(k==1000 && abs(p.z-.625)<.001 && p.y<1.12)
        col*=vec3(1.53,1.67,1.14);
    if(k==120){
        // Distant blue upper sky grades to peach at the golden-hour horizon.
        float h=normalize(p-eye).y;
        col=mix(mix(vec3(.95,.87,.69),vec3(.27,.69,.99),smoothstep(.035,.29,h)),
                vec3(.10,.395,.834),smoothstep(.28,.75,h));
        return;
    }
    if(k==20) k=111;
    if(k<101 || k>119) return;
    vec3 view=normalize(eye-p);
    float nv=sat(dot(n,view));
    float key=dot(n,normalize(vec3(-.36,.72,.65)));
    float lightness=.74+.26*smoothstep(-.35,.35,key);
    float edge=pow(1.-nv,4.);
    float gl=pow(sat(dot(n,normalize(view+vec3(-.44,.64,.74)))),56.);
    vec3 ochre=vec3(245.,197.,24.)/255.;
    vec3 c=vec3(.105,.061,.108);
    float speck=hash(floor(175.*(p.xy+p.z*vec2(.64,.93))));
    if(k==102)c=vec3(.864,.528,.342)*lightness+.068*edge;
    if(k==103)c=mix(vec3(.63,.646,.748),vec3(1.,.967,.86),smoothstep(-.46,.47,key))+.017*grit;
    if(k==104)c=mix(vec3(.553,.55,.618),vec3(1.,.984,.899),smoothstep(-.7,.38,key))+.11*edge;
    if(k==105)c=vec3(.931,.165,.065)*lightness;
    if(k==106)c=vec3(1.,.535,.073)*lightness;
    if(k==108||k==109){
        float chip=textureLod(field,p.xy*.76+p.zz*.43,0.).g+.29*grit;
        c=mix(vec3(.925,.873,.732),vec3(.465,.371,.304),smoothstep(.76,.87,chip));
        c*=.8+.2*key+.062*grit+.07*speck;
        if(k==109)c*=.80;
        c*=.68+.32*smoothstep(0.,.21,p.y);
    }
    if(k==107||k==109){
        float x=p.x+.014*grit+.004*sin(339.*p.y);
        float h=p.y-1.12+.004*sin(55.*p.x);
        float wet=h<.128?burst.x-x:h<.245?x-burst.y:burst.z-x;
        float stroke=sin(431.*p.y+2.*sin(13.*p.x));
        float streak=p.y-1.438+1.04*sq(p.x-.54);
        float gloss=.49*exp(-sq(streak*105.))*(1.-smoothstep(.12,.46,abs(p.x-.48)));
        gloss+=.29*exp(-sq((p.x-.64-.27*(tm-4.8)+.19*h)*55.));
        vec3 enamel=ochre*(.91+.101*key+.018*stroke)+vec3(1.,.91,.61)*
                    (.48*gl+.11*edge+(k==109?gloss:.024));
        c=mix(c,enamel,k==107?1.:smoothstep(-.004,.004,wet));
    }
    if(k==110||k==117){
        float leaves=textureLod(field,p.xy*.095+p.zy*.077,0.).r;
        c=mix(vec3(.064,.232,.194),vec3(.434,.693,.204),
              smoothstep(-.65,.94,key+.68*(leaves-.5)));
        if(k==117)c*=vec3(1.31,1.12,.87);
        c+=vec3(.24,.19,.01)*smoothstep(.49,.78,nl);
    }
    if(k==111||k==112){
        float r=p.x+.095*grit+.35*(a-.5);
        float grain=hash(floor(p.xz*95.));
        vec3 dirt=mix(vec3(.67,.417,.248),vec3(.936,.736,.48),a)+.092*grit;
        vec3 tar=vec3(.305,.289,.322)+.084*grit+.091*(a-.5);
        if(abs(p.x-1.95)<.065 || (abs(p.x-4.92)<.08 && mod(p.z,4.3)<2.17))
            tar=mix(tar,vec3(.986,.89,.64),smoothstep(.16,.52,grain+.38*a));
        c=mix(dirt,tar,smoothstep(1.39,1.74,r)*(1.-smoothstep(8.,8.23,r)));
        c+=.081*(grain-.5);
        c*=.68+.32*texture(shade,.5+.5*(solar*vec4(p,1.)).xyz-vec3(0.,0.,.0007));
    }
    if(k==113)c=mix(vec3(.57,.16,.083),vec3(.921,.389,.175),a)*lightness+.07*grit;
    if(k==114)c=mix(vec3(.678,.772,.919),vec3(1.,.984,.899),smoothstep(-.6,.46,n.y));
    if(k==115)c=vec3(.061,.214,.259)*lightness+.18*gl;
    if(k==116)c=vec3(.62,.367,.16)*lightness+.46*gl;
    if(k==118)c=vec3(1.,.968,.854);
    if(k==119)c=vec3(.293,.065,.091);
    if(k>=102 && k<=106)c+=vec3(.33,.21,.07)*edge*smoothstep(-.08,.43,nl);
    vec3 grade=mix(vec3(.76,.727,.911),vec3(1.16,.914,.724),smoothstep(-.17,.48,nl));
    col=c/mix(vec3(1.),grade,dawn);
}
"""


def skin_mesh(m, grid, mat, ink=0.012, n=None, closed=True):
    """Extrude a dark, back-facing shell around each tailored surface."""
    if n is None:
        n = normals(grid, closed)
    m.add(grid, mat, n=n)
    if ink:
        m.add(grid + n * ink, 3, 1, n=n)


def oval(m, p, r, mat, axis=eye3, ink=0.01, res=23):
    q = roundmesh(res, res // 2 + 3)
    skin_mesh(m, (q * r) @ axis.T + p, mat, ink, unit(q / r) @ axis.T)


def tube(m, path, radius, mat, sides=9):
    path = np.asarray(path)
    tangent = unit(np.gradient(path, axis=0))
    ref = np.eye(3)[np.argmin(np.max(abs(tangent), axis=0))]
    u = unit(np.cross(tangent, ref))
    v = np.cross(u, tangent)
    theta = np.linspace(0, 2 * pi, sides)[None, :, None]
    n = u[:, None] * np.sin(theta) + v[:, None] * np.cos(theta)
    grid = path[:, None] + np.broadcast_to(radius, len(path))[:, None, None] * n
    m.add(grid, mat, n=n)


def ring(m, p, r, width, mat, axis=eye3, samples=49):
    a = np.linspace(0, 2 * pi, samples)
    tube(m, np.column_stack((r * np.cos(a), r * np.sin(a), a * 0)) @ axis.T + p, width, mat)


def link(m, a, b, radius, mat, ink=0.012):
    oval(
        m,
        (a + b) / 2,
        (radius, np.linalg.norm(a - b) * 0.5 + radius * 0.45, radius),
        mat,
        align(b - a),
        ink,
    )


def stroke(t):
    # Each edge comes from the same trajectory as the bristle tips. The first
    # two passes alternate direction. The last is shorter to fit the arch.
    a = ease(2.89, 3.83, t)
    b = ease(3.84, hat.start, t)
    c = ease(hat.start, RAHA, t)
    x = 0.132 + 0.812 * (a - b) + 0.125 * ease(4.18, 4.315, t) + 0.575 * c
    y = 1.185 + 0.115 * ease(3.73, 3.94, t) + 0.105 * ease(4.20, 4.405, t)
    y -= 0.043 * (2 * c - 1) ** 2 * ease(4.24, 4.32, t)
    inspect_roll = ease(0.46, 1.04, t) - ease(1.11, 1.54, t)
    landing = ease(2.58, 2.95, t)
    rest = V(0.22 + 0.10 * sin(t * 5), 1.43 + 0.10 * inspect_roll + 0.032 * sin(6 * t), 0.78)
    tip = lerp(rest, V(x, y, 0.619), landing)
    lift = ease(RAHA, 5.22, t)
    tip += V(-0.48 * lift, 0.167 * sin(pi * lift) - 0.048 * lift, 0.231 * lift)
    edges = (
        0.132 + 0.812 * a + 0.114 * ease(2.89, 3.08, t) - 0.2 * (1 - ease(2.88, 2.95, t)),
        1.04 - 0.986 * b,
        0.18 + 0.79 * c,
    )
    return tip, edges, lift, inspect_roll


def brush(m, tip, lift, twist, t):
    along = unit(V(0.82, -0.01 + 0.15 * sin(5.7 * t) - 0.26 * lift, -0.58))
    across = unit(np.cross(along, up))
    axis = np.column_stack((along, np.cross(across, along), across)) @ tilt(
        0.56 * twist + 0.12 * sin(t * 6)
    )

    def at(x, y=0, z=0):
        return tip + axis @ V(x, y, z)

    # The wooden handle passes through the grip and into a folded metal ferrule.
    oval(m, at(-0.495), (0.323, 0.043, 0.037), VERMILION, axis, 0.009)
    oval(m, at(-0.756), (0.031, 0.035, 0.035), BRASS, axis, 0.005)
    m.box(at(-0.207), (0.144, 0.168, 0.064), INK, R=axis)
    m.box(at(-0.207), (0.121, 0.157, 0.068), BRASS, R=axis)
    for d in [-1, 1]:
        m.ball(at(-0.215, d * 0.048, 0.037), 0.011, TEETH)
    for j in range(15):
        s = (j - 7) / 7
        root = at(-0.14, s * 0.071)
        end = at(-0.005 * abs(s) + 0.004 * cos(j * 14), s * (0.086 - 0.013 * lift), 0.006 * sin(j))
        m.rod(root, end, 0.011, AMBER, n=8)
        m.rod(lerp(root, end, 0.34 + 0.11 * sin(j * 7)), end, 0.012, YELLOW, n=8)
        m.ball(end, 0.012, YELLOW, n=8, m=6)
    hand = at(-0.456)
    oval(m, hand, (0.128, 0.114, 0.102), SKIN, axis, 0.014)
    for j in range(4):
        oval(
            m,
            at(-0.526 + 0.047 * j, -0.012, 0.072),
            (0.033, 0.073, 0.047),
            SKIN,
            axis @ roll(0.18),
            0.004,
            15,
        )
    oval(m, at(-0.396, 0.067, 0.063), (0.087, 0.046, 0.041), SKIN, axis @ roll(-0.31), 0.007)
    return hand


def face(m, t, head, H, tip, pride):
    def local(x, y, z):
        return head + H @ V(x, y, z)

    _, slot = _material(m, DADA, "proud" if pride > 0.55 else "thinking")
    q, uv, _ = head_form()
    # Use the V2 sculpt, cheek falloff and rim. Custom physical features occupy
    # the front, so suppress the stock face decal by using back-side UV depth.
    m.add((q * V(0.962, 0.935, 0.962)) @ H.T + head, 4, slot, uv=uv * V(1, 1, 0))
    blink = max(ease(-0.063, 0, t - b) - ease(0, 0.088, t - b) for b in (0.78, 2.18, 3.38, 4.84))
    slip = 0.028 * ease(0.52, 1.11, t)
    for d in (-1, 1):
        oval(m, local(d * 0.487, -0.069, -0.005), (0.102, 0.128, 0.073), SKIN, H, 0.012)
        oval(m, local(d * 0.519, -0.069, 0.056), (0.036, 0.066, 0.019), MOUTH, H, 0.002)
        # A silver horseshoe of hair, with swept wisps over the ears.
        for j in range(8):
            a = 1.25 + j * 0.26
            oval(
                m,
                local(d * 0.413 * sin(a), 0.112 + 0.035 * cos(2 * a), 0.41 * cos(a)),
                (0.104, 0.166 + 0.025 * cos(j * 4), 0.105),
                SILVER,
                H @ tilt(-0.3),
                0.006,
                17,
            )
        oval(m, local(0.426 * d, 0.066, 0.172), (0.046, 0.123, 0.058), SILVER, H @ roll(d * 0.32), 0.007)
        socket = local(d * 0.174, -0.028, 0.439)
        A = H @ rot(d * 0.315)
        gaze = A.T @ unit(tip - socket)
        lid = 1 - 0.97 * blink - 0.2 * pride
        oval(m, socket, (0.098, 0.096 * lid, 0.043), TEETH, A, 0.007)
        pupil = socket + A @ V(0.051 * gaze[0], 0.055 * lid * gaze[1], 0.038)
        if lid > 0.14:
            oval(m, pupil, (0.049, 0.055 * lid, 0.016), INK, A, 0)
            m.ball(pupil + A @ V(-0.016, 0.019 * lid, 0.016), 0.011 * lid, TEETH)
        # Separate brow controls, laugh lines and a wire rim sitting on the nose.
        brow = [
            local(
                d * (0.077 + 0.207 * s),
                0.116 + 0.044 * sin(s * pi) + 0.025 * pride + d * 0.022 * sin(4 * t) - 0.018 * s,
                0.454 - 0.107 * s,
            )
            for s in np.linspace(0, 1, 13)
        ]
        tube(m, brow, 0.023, SILVER)
        centre = local(0.185 * d, -0.033 - slip, 0.514)
        ring(m, centre, 0.142, 0.014, INK, A)
        ring(m, centre + A[:, 2] * 0.007, 0.139, 0.005, BRASS, A)
        tube(
            m,
            [
                centre + A @ V(0.14 * d, 0, 0),
                local(0.485 * d, 0.008, 0.092),
                local(0.499 * d, -0.025, 0),
            ],
            0.012,
            INK,
        )
        tube(
            m,
            [centre + A @ V(0.131 * cos(a), 0.131 * sin(a), 0.015) for a in np.linspace(1.92, 2.48, 12)],
            0.006,
            TEETH,
        )
        for j in range(2):
            tube(
                m,
                [
                    local(d * (0.299 + 0.05 * s), -0.158 - 0.033 * j + 0.025 * s, 0.367 - 0.049 * s)
                    for s in np.linspace(0, 1, 6)
                ],
                0.004,
                BRASS,
            )
    tube(
        m,
        [local(0.056 * s, -0.026 - slip + 0.019 * (1 - s * s), 0.561) for s in np.linspace(-1, 1, 11)],
        0.012,
        INK,
    )
    for h, w in ((0.264, 0.143), (0.30, 0.103)):
        tube(
            m,
            [
                local(w * s, h + 0.01 * s * s, 0.382 - (h - 0.264) * 0.85 - 0.035 * s * s)
                for s in np.linspace(-1, 1, 15)
            ],
            0.004,
            BRASS,
        )
    # Curved smile opens below the moustache as cheeks lift.
    u = np.linspace(-1, 1, 29)

    def lip(v):
        s = (0.099 + 0.066 * pride) * u
        y = -0.279 + 0.056 * pride * u * u - (0.015 + 0.069 * pride) * (1 - u * u) * v
        return np.column_stack((s, y, 0.403 + 0.76 * (y + 0.28) - 0.026 * u * u)) @ H.T + head

    m.add(np.array([lip(1), lip(0)]), MOUTH, closed=False)
    if pride > 0.12:
        m.add(np.array([lip(0.42 * pride), lip(0.04)]) + H[:, 2] * 0.005, TEETH, closed=False)
    tube(m, lip(0), 0.009, INK)
    for d in (-1, 1):
        f = np.linspace(0, 1, 20)
        path = [
            local(0.25 * d * s, -0.184 - 0.045 * sin(pi * s) + 0.058 * pride * s, 0.477 - 0.075 * s * s)
            for s in f
        ]
        width = 0.059 * (1 - f**2) + 0.009
        tube(m, path, width + 0.007, INK, 17)
        tube(m, np.array(path) + H[:, 2] * 0.012, width, SILVER, 17)
    oval(m, local(0, -0.126, 0.504), (0.086, 0.078, 0.092), SKIN, H, 0.009)
    m.ball(local(-0.025, -0.098, 0.587), (0.023, 0.009, 0.008), TEETH, R=H)


def grandfather(m, t):
    tip, edges, lift, twist = stroke(t)
    m.uniforms["burst"] = edges
    pride = ease(4.37, 5.174, t)
    breathe = sin(4.6 * t)
    lean = 0.078 * sin(t * 4.6) + 0.095 * ease(2.65, 3.76, t) - 0.107 * pride
    hip = V(-0.736, 0.485, -0.276)
    B = rot(0.73) @ tilt(0.246 + lean) @ roll(-0.094 - 0.047 * sin(5 * t))
    shoulder = hip + B @ V(0, 0.843, 0) + up * 0.18
    head = hip + B @ V(0.021, 1.375 + 0.016 * breathe, 0.079) + up * 0.282
    H = (
        rot(0.79 + 0.092 * sin(4 * t) - 0.226 * pride)
        @ tilt(0.243 + 0.043 * sin(6 * t) - 0.189 * pride)
        @ roll(-0.073 + 0.05 * breathe)
    )
    # Tucked far shin and upright supporting shin. The heel and toes used for
    # shadowing and the contact check are the same anchors used to model the feet.
    for d, heel, knee, yaw in [
        (-1, V(-0.873, 0.0, 0.313), V(-0.823, 0.62, 0.314), 0.53),
        (1, V(-1.046, 0, -0.594), V(-0.157, 0.169, -0.319), -1.99),
    ]:
        R = rot(yaw)
        toe = heel + R @ V(0, 0, 0.27)
        ankle = heel + up * 0.13
        oval(m, heel + R @ V(0, 0.068, 0.104), (0.112, 0.068, 0.204), SKIN, R, 0.009)
        for j in range(5):
            oval(
                m,
                toe + R @ V((j - 2) * 0.042, 0.037, 0.028 - 0.009 * j),
                (0.029 - 0.002 * j, 0.037 - 0.002 * j, 0.058 - 0.004 * j),
                SKIN,
                R,
                0.003,
                13,
            )
        m.soles.append((heel, toe))
        m.contacts.append((DADA.name, d, 0, heel, toe))
        contact_shadow(m, (heel + toe) * 0.5, 0.218)
        link(m, ankle, knee, 0.109, SKIN)
        link(m, lerp(ankle, knee, 0.22), knee, 0.153, COTTON)
        link(m, hip + B[:, 0] * 0.151 * d, knee, 0.191, COTTON)
        oval(m, knee, (0.163, 0.159, 0.172), COTTON, ink=0.009)
        oval(m, lerp(ankle, knee, 0.27), (0.143, 0.037, 0.143), AMBER, align(knee - ankle), 0.004)
    contact_shadow(m, V(-0.48, 0, -0.22), 0.47)
    # Fluted kurta hem, narrow collar, placket and brass buttons.
    r = [0.01, 0.389, 0.41, 0.402, 0.35, 0.365, 0.364, 0.303, 0.17, 0.013]
    y = [-0.035, -0.034, 0.012, 0.129, 0.50, 0.702, 0.81, 0.898, 0.936, 0.94]
    robe = lathe(r, y, 65)
    robe += (B.T @ up)[None, None, :] * np.array(y)[:, None, None] * 0.213
    robe[:, :, 2] *= 0.79
    folds = np.cos(np.linspace(0, 32 * pi, 65))
    robe[:, :, :3:2] *= (1 + 0.033 * (1 - np.array(y)[:, None]) * folds)[:, :, None]
    skin_mesh(m, robe @ B.T + hip, COTTON, 0.019)
    oval(m, shoulder + B[:, 1] * 0.105, (0.18, 0.216, 0.173), SKIN, B)
    for j in range(4):
        m.ball(hip + B @ V(0.013, 0.82 - 0.103 * j, 0.292) + up * (0.173 - 0.021 * j), 0.019, BRASS)
    # A woven scarf. Each strip follows the same billowing cloth surface.
    oval(m, shoulder + B @ V(0, 0.021, 0), (0.341, 0.133, 0.318), VERMILION, B, 0.015)
    for d in (-1, 1):

        def scarf(u, v):
            return shoulder + B @ V(
                d * (0.206 + 0.047 * sin(5 * u) + 0.042 * u * sin(7 * t + 4 * u)) + v,
                0.098 - u * (0.745 if d < 0 else 0.49),
                0.216
                + 0.135 * sin(1.46 * u + 0.27)
                + 0.028 * cos(23 * v)
                + 0.046 * u * sin(6 * t + 4 * u),
            )

        for l, r, mat in [
            (-0.096, -0.083, INK),
            (-0.083, -0.063, AMBER),
            (-0.063, -0.049, TEETH),
            (-0.049, 0.048, VERMILION),
            (0.048, 0.062, TEETH),
            (0.062, 0.082, AMBER),
            (0.082, 0.091, INK),
        ]:
            grid = np.array([[scarf(u, v) for v in [l, r]] for u in np.linspace(1, 0, 27)])
            m.add(grid, mat, closed=False)
        for v in np.linspace(-0.078, 0.078, 10):
            m.rod(scarf(1, v), scarf(1.083 + 0.022 * sin(64 * v), v), 0.006, AMBER)
    hand = brush(m, tip, lift, twist, t)
    for d, wrist in [(-1, hand), (1, V(0.136, 1.026, 0.258))]:
        start = shoulder + B[:, 0] * d * 0.303
        elbow = lerp(start, wrist, 0.48) + V(-0.092, -0.278, 0.16 if d < 0 else -0.187)
        link(m, start, elbow, 0.136, COTTON, 0.016)
        oval(m, start, 0.144, COTTON, ink=0.01)
        link(m, elbow, wrist, 0.087, SKIN)
        link(m, elbow, lerp(elbow, wrist, 0.33), 0.123, COTTON)
        oval(m, lerp(elbow, wrist, 0.32), (0.13, 0.047, 0.13), COTTON, align(wrist - elbow))
        if d > 0:
            oval(m, wrist, 0.109, SKIN)
        else:
            ring(m, lerp(elbow, wrist, 0.79), 0.084, 0.012, BRASS, align(wrist - elbow) @ tilt(pi / 2))
    face(m, t, head, H, tip, pride)
    sparkle_glint(m, V(0.737, 1.405, 0.64), t - RAHA, 0.54)


@lru_cache(None)
def stone_print():
    # The three labels share one continuous, speckled limewash surface.
    rng = np.random.default_rng(34)
    tex = np.full((512, 1024, 3), [235, 223, 197], dtype=float)
    for word, y, h in [("नगर", 171, 94), ("12", 267, 138), ("कि.मी.", 408, 84)]:
        art = signboard_texture(word, "#ebdfc5", "#201728", 0.83 / (0.99 * h / 512), False)
        tex[y : y + h] = art[np.arange(h) * 512 // h]
    # Keep the name below the caption band in the three-quarter shot.
    # Two small circular road reflectors occupy the top of the slab.
    yy, xx = np.indices((512, 1024))
    for cx in (121, 903):
        dist = np.hypot((xx - cx) * 0.423, yy - 66)
        tex[dist < 26] = (64, 49, 43)
        tex[dist < 20] = (235, 117, 39)
        tex[(dist < 16) & (yy < 62)] = (255, 198, 85)
    tex += rng.normal(0, 6, (512, 1024, 1))
    edge = np.minimum(np.minimum(xx, 1023 - xx) / 2, np.minimum(yy, 511 - yy))
    tex -= np.maximum(0, 30 - edge)[:, :, None] * rng.random((512, 1024, 1)) * 2
    for _ in range(310):
        x, y = rng.integers([0, 0], [1024, 512])
        w = rng.integers(2, 9)
        tex[y : y + w // 2, x : x + w] *= rng.uniform(0.55, 0.94)
    return np.uint8(tex.clip(0, 255))


def milestone(m):
    o = V(0.54, 0, 0.398)
    m.box(o + up * 0.55, (0.89, 1.14, 0.443), INK)
    m.box(o + up * 0.57, (0.855, 1.10, 0.452), CEMENT)
    m.box(o + up * 0.543, (0.902, 1.085, 0.39), CEMENT)
    m.box(o + up * 0.069, (0.942, 0.138, 0.485), INK)
    panel(m, V(0.54, 0.622, 0.625), (0.829, 0.974), stone_print(), lettering=True)
    # Rounded extruded cap with a rolled front lip, continuous normals and an
    # explicit ink seam at the boundary between the cap and the white body.
    a = np.linspace(0, pi, 81)
    outline = np.column_stack((0.445 * np.cos(a), 0.372 * np.sin(a), np.zeros(len(a))))
    profile = [
        (0.001, -0.222),
        (0.94, -0.222),
        (1, -0.196),
        (1, 0.188),
        (0.985, 0.211),
        (0.947, 0.222),
        (0.83, 0.222),
        (0.64, 0.222),
        (0.38, 0.222),
        (0.001, 0.222),
    ]
    arch = np.array([outline * r + V(0.54, 1.12, 0.398 + z) for r, z in profile])
    # Tangent around the arch crossed with the inward radial tangent faces +Z.
    skin_mesh(m, arch, CAP, 0.015, closed=False)

    m.box(V(0.54, 1.119, 0.404), (0.911, 0.023, 0.456), INK)
    for x in (0.225, 0.54, 0.855):
        contact_shadow(m, V(x, 0, 0.416), 0.39)


def tins(m):
    for p, r, h, color in [
        (PAIL, 0.205, 0.364, INDIGO),
        (V(0.84, 0, 0.97), 0.148, 0.28, VERMILION),
        (V(1.166, 0, 0.603), 0.115, 0.203, INDIGO),
    ]:
        contact_shadow(m, p, r * 1.51)
        m.shape(p, [0, 0.88 * r, r, r, 0.97 * r, 0], [0.002, 0.002, 0.019, h, h, h - 0.036], color, n=49)
        for y in (0.024, h - 0.023, h):
            ring(m, p + up * y, r, 0.012, BRASS, tilt(pi / 2))
        oval(m, p + up * h, (r * 0.95, 0.008, r * 0.95), YELLOW if p is PAIL else SILVER, ink=0.003)
        tube(
            m,
            [
                p + V(r * cos(a), h * 0.841 + r * 0.68 * sin(a), r * 0.806 * sin(a))
                for a in np.linspace(0, pi, 32)
            ],
            0.009,
            INK,
        )
        if p is PAIL:
            for x, depth in [(-0.088, 0.108), (-0.023, 0.209), (0.044, 0.079), (0.093, 0.143)]:
                at = p + V(x, h, (r * r - x * x) ** 0.5)
                tube(
                    m,
                    [at + V(0, 0, -0.044), at + V(0, 0.006, 0.012), at + V(0, -depth, 0.011)],
                    [0.029, 0.03, 0.013],
                    YELLOW,
                )
                m.ball(at + V(0, -depth, 0.011), (0.021, 0.032, 0.017), YELLOW)
    # Bound passbook lying at an angle beside the working tin.
    R = tilt(-pi / 2) @ roll(0.162)
    m.box(BOOK, (0.506, 0.344, 0.058), INK, R=R)
    m.box(BOOK, (0.5, 0.338, 0.043), TEETH, R=R)
    panel(
        m,
        BOOK + up * 0.031,
        (0.501, 0.342),
        signboard_texture("पेंशन\nPENSION", "#74322c", "#ffeabb", 1.46),
        R,
        lettering=True,
    )
    m.box(BOOK + R @ V(-0.233, 0, 0.029), (0.022, 0.344, 0.013), BRASS, R=R)
    for x, z in [(0.10, 1.306), (0.19, 1.261), (0.01, 1.319)]:
        m.ball(V(x, 0.009, z), (0.033, 0.008, 0.025), YELLOW)


def cycle(m):
    base = V(-1.61, 0, -1.59)

    def pt(x, y, z=0):
        return base + V(x, y, z)

    for d in [-1, 1]:
        hub = pt(0.878 * d, 0.556)
        ring(m, hub, 0.519, 0.038, INK, samples=73)
        ring(m, hub, 0.477, 0.016, SILVER, samples=73)
        for a in np.arange(24) * pi / 12:
            m.rod(hub, hub + V(0.48 * cos(a), 0.48 * sin(a), 0), 0.005, BRASS, n=5)
        tube(
            m,
            [hub + V(0.604 * cos(a), 0.604 * sin(a), 0) for a in np.linspace(0.12, 2.94, 33)],
            0.026,
            INDIGO,
        )
        m.ball(hub, 0.066, BRASS)
        contact_shadow(m, hub - up * 0.556, 0.237)
    rear, front, saddle, stem, hub = (
        pt(-0.878, 0.556),
        pt(0.878, 0.556),
        pt(-0.294, 1.269),
        pt(0.532, 1.282),
        pt(-0.038, 0.47),
    )
    for a, b in [
        (rear, saddle),
        (saddle, hub),
        (rear, hub),
        (saddle, stem),
        (hub, stem),
        (front, stem),
        (stem, pt(0.494, 1.537)),
        (rear, pt(-0.818, 1.21)),
    ]:
        m.rod(a, b, 0.031, INK)
        m.rod(lerp(a, b, 0.09), lerp(a, b, 0.127), 0.033, BRASS)
    ring(m, hub + V(0, 0, 0.073), 0.152, 0.022, BRASS)
    for d in [-1, 1]:
        m.rod(hub + V(0, d * 0.152, 0.067), rear + V(0, d * 0.053, 0.067), 0.011, INK)
        m.rod(hub, hub + V(0.177 * d, 0.085 * d, 0.128 * d), 0.021, BRASS)
        m.box(hub + V(0.177 * d, 0.085 * d, 0.13 * d), (0.115, 0.049, 0.118), INK)
    oval(m, pt(-0.32, 1.329), (0.216, 0.064, 0.142), BRASS)
    m.box(pt(-0.921, 1.224), (0.73, 0.045, 0.426), INK)
    tube(
        m,
        [pt(0.275, 1.49, -0.39), pt(0.493, 1.54, -0.212), pt(0.493, 1.54, 0.24), pt(0.275, 1.49, 0.379)],
        0.024,
        BRASS,
    )
    m.ball(pt(0.411, 1.566, 0.288), 0.069, BRASS)
    m.rod(rear, pt(-0.58, 0, 0.254), 0.022, INK)
    m.box(CAL - V(0, 0.1, 0.085), (0.502, 0.38, 0.126), BRASS)
    m.box(pt(-1.054, 1.093, 0.054), (0.161, 0.106, 0.084), VERMILION)


def direction_board(m):
    for x in (-0.665, 0.665):
        pole = SIGN + V(x, 0, -0.089)
        m.rod(pole - up * 2.45, pole + 0.39 * up, 0.051, INDIGO)
        for j in range(4):
            m.rod(pole + up * (-2.45 + 0.4 * j), pole + up * (-2.25 + 0.4 * j), 0.052, COTTON)
    for d, hindi, english in [(1, "शहर", "SHEHAR 12 km"), (-1, "गाँव", "GAON 3 km")]:
        p = SIGN + V(0, d * 0.265, 0)
        hindi_signboard(
            m, p, hindi, english, size=(1.99, 0.522), background="#075342", foreground="#fff8da"
        )
        for x in (-0.91, 0.91):
            m.ball(p + V(x, 0.144, 0.05), 0.022, BRASS)
    for dx, dy, r in [
        (0, 0, 0.047),
        (-0.043, 0.015, 0.027),
        (-0.061, -0.026, 0.012),
        (0.033, 0.051, 0.011),
    ]:
        m.ball(SPLAT + V(dx, dy, 0), (r, r, 0.016), YELLOW)
    oval(m, SPLAT - V(0, 0.054, 0), (0.021, 0.061, 0.018), YELLOW, ink=0.003)


def house(m, x, z, shade):
    p = V(x, 0, z)
    m.box(p + up * 1.24, (4.18, 2.48, 3.25), 44)
    face = p + V(0, 0, 1.63)
    panel(m, face + up * 1.36, (4.185, 2.22), weathered_texture("plaster", shade))
    panel(m, face + up * 0.246, (4.185, 0.485), weathered_texture("brick", shade), repeat=(3, 1))
    for d in [-1, 1]:
        panel(
            m,
            p + V(d * 2.095, 1.24, 0),
            (3.25, 2.48),
            weathered_texture("plaster", shade),
            rot(d * pi / 2),
        )
        window = face + V(d * 1.301, 1.413, 0.025)
        m.box(window, (0.902, 1.06, 0.068), INDIGO)
        for i in range(6):
            m.box(window + V((i - 2.5) * 0.14, 0, 0.055), (0.132, 0.954, 0.058), 44, 0.26 * (i % 3))
        for h in [-0.332, 0.334]:
            m.box(window + V(0, h, 0.105), (0.87, 0.052, 0.049), 44)
        m.box(window + V(0, -0.562, 0.053), (1.033, 0.084, 0.221), 44)
        # Sloping runs of half-round terracotta tiles and overlapping courses.
        R = tilt(d * 0.354)
        side = p + V(0, 2.796, d * 0.991)
        m.box(side, (4.87, 0.165, 2.19), TILE, R=R)
        for i in range(33):
            offset = side + V((i - 16) * 0.15, 0.082, 0)
            m.rod(offset - R[:, 2] * 1.112, offset + R[:, 2] * 1.112, 0.076, TILE, n=9)
            m.ball(offset + R[:, 2] * 1.116, 0.073, TILE, n=8, m=6)
        for j in range(7):
            m.box(side + R @ V(0, 0.132, (j - 3) * 0.313), (4.936, 0.047, 0.034), TILE, R=R)
    m.rod(p + V(-2.49, 3.236, 0), p + V(2.49, 3.236, 0), 0.137, TILE)
    m.box(face + V(0, 1.025, 0.058), (0.955, 2.05, 0.151), 44)
    m.box(face + V(0, 0.999, 0.138), (0.818, 1.913, 0.056), INDIGO)
    for h in [0.39, 0.95, 1.54]:
        m.box(face + V(0, h, 0.181), (0.712, 0.422, 0.04), 44)
    m.box(face + V(0, 0.094, 0.31), (1.324, 0.188, 0.616), CEMENT)
    panel(m, face + V(0, 0.11, 0.625), (1.256, 0.16), weathered_texture("tile"), repeat=(3, 1))


def foliage(m, rng, x, z, h):
    p = V(x, 0, z)
    m.shape(p, [0.287, 0.177, 0.117, 0.052], [0, 0.343, h * 0.465, h * 0.77], 22, n=13)
    for j in range(6):
        a = j * 2.4
        branch = p + h * V(0.259 * cos(a), 0.731 + 0.163 * sin(3.7 * j), 0.259 * sin(a))
        m.rod(p + up * h * 0.393, branch, h * 0.027, 22, n=9)
        for i in range(6):
            offset = rng.uniform(-0.143, 0.143, 3) * h
            r = rng.uniform(0.108, 0.224) * h
            m.ball(branch + offset, (r, r * 0.823, r), GREEN if i % 3 else LEAF, n=11, m=8)


def world(m):
    rng = np.random.default_rng(136)
    m.box(V(0, -0.065, -6), (72, 0.13, 96), 20)
    m.box(V(0, 20, -47), (176, 42, 0.1), 120)
    milestone(m)
    tins(m)
    direction_board(m)
    cycle(m)
    for j, (x, z) in enumerate([(-2.54, -8.7), (-8.12, -6.7), (-0.98, -15.3), (11.43, -7.54)]):
        house(m, x, z, j + 2)
    for x, z, h in [
        (-5.85, -4.47, 4.96),
        (0.377, -5.3, 4.19),
        (-3.9, -12.42, 6.63),
        (-8.6, -2, 6.7),
        (9.78, -3.3, 4.84),
        (-0.65, -21, 6.8),
        (9.85, -17, 5.92),
    ]:
        foliage(m, rng, x, z, h)
    for d in (-1, 1):
        x = 1.012 if d < 0 else 8.84
        for z in [-4, -13, -22, -31]:
            pole = V(x, 0, z)
            m.rod(pole, pole + up * 4.75, 0.073, 44)
            m.box(pole + up * 4.45, (1.063, 0.087, 0.107), 44)
            for side in [-1, 1]:
                peg = pole + V(0.434 * side, 4.566, 0)
                m.ball(peg, (0.055, 0.113, 0.055), TEETH)
                tube(
                    m,
                    [peg + V(0, -0.58 * sin(pi * u), -9 * u) for u in np.linspace(0, 1, 29)],
                    0.014,
                    INK,
                )
    for i in range(280):
        x, z = rng.uniform([-4.35, -5.2], [1.61, 3.28])
        if -0.99 < x < 1.18 and -0.63 < z < 1.46:
            continue
        r = rng.uniform(0.009, 0.049)
        m.ball(V(x, 0, z), (r, 0.38 * r, r * 0.81), CEMENT if i % 3 else BRASS, n=6, m=4)
        if i % 5 == 0 and (x < -0.96 or z < -0.96):
            for _ in range(7):
                end = V(
                    x + rng.uniform(-0.14, 0.14),
                    rng.uniform(0.046, 0.264),
                    z + rng.uniform(-0.134, 0.134),
                )
                m.rod(V(x, 0, z), end, 0.011, LEAF, n=5)
    for x, z in [(-15, -23), (-6, -27), (6, -36), (17, -29)]:
        for j in range(8):
            m.ball(
                V(x + rng.uniform(-4, 4), rng.uniform(5.8, 7.5), z + rng.uniform(-1, 1)),
                (rng.uniform(1.7, 3.2), rng.uniform(0.7, 1.67), 1.51),
                CLOUD,
            )


def animate(m, t):
    grandfather(m, t)
    flip_calendar(m, CAL, 2024, 2025, ease(SAAL - 0.096, SAAL + 0.278, t), scale=0.428)
    # A bead stretches, drops and flattens on the shoulder.
    drop = ease(PENSION, 2.78, t)
    m.ball(
        PAIL + V(-0.023, 0.157 - 0.15 * drop, 0.215),
        (0.019 + 0.019 * drop, 0.029 - 0.021 * drop, 0.021),
        YELLOW,
    )
    sparkle_glint(m, SPLAT + V(-0.012, 0.016, 0.021), t, 0.116)


scene = Scene(
    length=END, fps=30, shots=shots, world=world, animate=animate, cast=(DADA,), music=0, shader=SHADER
)
