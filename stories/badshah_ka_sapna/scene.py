"""Badshah ka sapna. One unit is the approximate width of a head."""

from math import sin, cos, pi
import numpy as np
from engine.core import V, up, rot, roll, tilt, ease, lerp, align
from engine.characters import CharacterSpec, _material, _skull
from engine.animation import steps, gesture
from engine.camera import Shot
from engine.scene import Scene

king = CharacterSpec(
    "Badshah", skin="#e59458", cheek="#ed5140", ratio=1.1, band=(1.06, 1.14)
)
cold = CharacterSpec("Mufassir I", skin="#ba7251", ratio=0.94, band=(0.90, 0.98))
wise = CharacterSpec("Mufassir II", skin="#efa76d", ratio=1.04, band=(1.0, 1.08))
guard = CharacterSpec("Sipahi", skin="#b66842")
G, R, D, T, I, B, S, J, L = range(
    80, 89
)  # gold, wine, indigo, teal, ivory, hair, skin, emerald, lit
shader = """
#define FACE_FILL vec3(.207,.163,.088)
void deform(inout vec3 p,inout vec3 n){}
void paint(inout vec3 col,int k,vec3 p,vec3 n,float nl,float a,float grit){
    vec3 view=normalize(eye-p);
    float f=pow(1.-sat(dot(n,view)),3.);
    float h=pow(sat(dot(n,normalize(view+vec3(.4,.72,.5)))),24.);
    float v=.57+.37*dot(n,vec3(.43,.7,.55))+.12*nl;
    vec3 g=vec3(1.,.64,.18);
    float anger=smoothstep(17.2,17.8,tm)*(1.-smoothstep(21.45,21.6,tm));
    float joy=smoothstep(26.92,29.3,tm)*(1.-smoothstep(37.1,37.4,tm));
    float chill=smoothstep(10.,11.,tm)*(1.-smoothstep(16.5,16.6,tm));
    if(k==80)col=g*(v+.16*sin(12.*n.y+4.*n.x))+.32*g+1.1*h+f*g*.65;
    if(k==81)col=vec3(.72,.038,.148)*v+vec3(.48,.095,.05)*f+.14*h;
    if(k==82)col=vec3(.149,.122,.252)*v+.28*f+.05*h;
    if(k==83)col=vec3(.016,.61,.55)*v+.3*f+.12*h;
    if(k==84)col=vec3(1.27,1.18,.99)*v+.31*f;
    if(k==85)col=vec3(.16,.066,.089)*v+.075*h;
    if(k==86)col=vec3(1.17,.737,.45)*v+.28*f;
    if(k==87)col=vec3(.025,.92,.72)*(.35+v)+h+f;
    if(k==88)col=vec3(2.8,1.45,.38);
    if(k==89){
        vec2 q=p.xy-vec2(0,2.);
        float mist=noise(q*.19+tm*.017)*.56+noise(q*.06-tm*.01)*.44;
        col=vec3(.025,.063,.16)+vec3(.08,.58,.84)*mist*exp(-.36*dot(q,q));
        if(tm>37.&&tm<53.5){
            q.x=abs(q.x)-.95;
            col=mix(vec3(.93,.048,.095),vec3(1.6,.77,.11),step(0.,p.x))*(.23+1.16*exp(-.56*dot(q,q)));
            col+=g*exp(-130.*abs(p.x));
        }
        if(tm>53.5)col=vec3(.026,.039,.115)+vec3(.025,.32,.39)*exp(-.44*dot(q,q));
    }
    if(k==90)col=vec3(.83,1.29,1.65)*(.31+v*.78)+.72*f;
    if(k==91){
        vec2 q=p.xy;
        float lattice=abs(sin(9.*q.x+8.*q.y)*sin(9.*q.x-8.*q.y));
        col=mix(vec3(.056,.126,.177),vec3(.31,.17,.108),step(lattice,.12));
        col+=g*.53*exp(-.1*sq(q.x)-.25*sq(q.y-3.));
    }
    if(k==44){
        float x=abs(p.x);
        col=vec3(.35,.176,.127)+.14*a;
        if(x<1.82){
            col=vec3(.6,.035,.105)+.105*grit;
            if(abs(x-1.74)<.021||abs(x-1.48)<.015||abs(x-1.61)+abs(fract(p.z*4.)-.5)*.22<.086)col=g;
        }
        col*=.83-.36*exp(-sq(p.x)-sq(p.z));
    }
    if(k==92)col=vec3(.08,.105,.164)*v+.085*grit+.16*f;
    if(k==93)col=vec3(1.53,.16,.07);
    if(k==94)col=vec3(.055,.048,.146)+g*exp(-2.*length(p.xy-vec2(0.,2.2)));
    if(k==95){
        // Chiselled obsidian. The fracture follows the left pan.
        vec2 q=p.xy-burst.xy;
        float crack=smoothstep(60.075,60.32,tm)+.6*smoothstep(69.765,70.074,tm);
        float vein=.081*(abs(fract(q.y*4.1+.24)*2.-1.)-.5)*2.+.02*sin(q.y*23.);
        float split=abs(q.x-vein);
        float branch=abs(q.y-.65*q.x+.045+.018*sin(q.x*32.));
        if(q.x>.025&&q.x<.32)split=min(split,branch+.009);
        vec3 rock=vec3(.17,.196,.28)*(.5+v)+.15*grit+.16*h+.27*f;
        col=rock+vec3(.56,.07,.01)*f;
        if(crack>.0){
            col=mix(col,vec3(.024,.011,.025),1.-smoothstep(.021*crack,.035*crack,split));
            col+=vec3(2.3,.32,.023)*exp(-split*95./crack);
        }
    }
    if(k==96){
        float warmth=smoothstep(61.015,62.559,tm)+.32*sin(3.*tm);
        vec3 amber=mix(vec3(.91,.28,.013),vec3(1.48,.94,.21),smoothstep(-.42,.71,n.y));
        col=amber*(.88+.19*warmth)+vec3(1.3,.88,.35)*f+1.36*h;
        col+=vec3(.37,.23,.032)*pow(.5+.5*sin(n.y*9.+n.x*3.),5.);
    }
    if(k==97){
        vec2 q=p.xy-vec2(0.,1.86);
        float weave=sin(12.*q.x+11.*q.y)*sin(12.*q.x-11.*q.y);
        col=vec3(.037,.052,.128)+vec3(.078,.041,.013)*smoothstep(.68,.78,weave);
        col+=vec3(.65,.048,.024)*exp(-2.*sq(q.x+.91)-1.5*sq(q.y));
        float flare=.54+.46*smoothstep(61.015,62.559,tm)+.23*exp(-sq(3.*(tm-68.469)));
        col+=vec3(1.45,.61,.052)*flare*exp(-2.*sq(q.x-.91)-1.7*sq(q.y));
    }
    if(k==50||k==51){
        vec2 uv=(p.xy-burst.xy)/vec2(2.85,-.6)+.5;
        float s=textureLod(signs,vec2(uv.x,(uv.y+float(k-50))*.5),0.).r;
        col=mix(vec3(.053,.063,.131),k==50?vec3(1.32,.84,.245):vec3(1.),s);
    }
    if(k>=80||k==44){
        col=mix(col,col*vec3(.37,.66,1.01),chill);
        col=mix(col,col*vec3(1.28,.5,.48)+vec3(.25,.01,.0)*f,anger);
        col+=joy*g*(.38*f+.53*exp(-.52*sq(p.x)-.67*sq(p.y-2.2))*step(p.z,1.1));
    }
}
"""


def sphere(m, p, r, k, R=None):
    m.ball(
        p,
        (r, r, r) if np.isscalar(r) else r,
        k,
        R=np.eye(3) if R is None else R,
        n=18,
        m=12,
    )


def arc(m, c, r, k, width, start=0, end=2 * pi, count=36):
    last = None
    for a in np.linspace(start, end, count + 1):
        q = c + V(r * cos(a), r * sin(a), 0)
        if last is not None:
            m.rod(last, q, width, k, n=8)
        last = q


def world(m):
    m.box(V(0, -0.1, 2), (26, 0.2, 23), 44)
    m.box(V(0, 5, -4), (24, 12, 0.3), 91)
    for i in range(3):
        for d in [-1, 1]:
            x = d * (2.48 + 0.24 * i)
            p = V(x, 0, -2.6 + i * 3.8)
            m.shape(
                p,
                [0.44, 0.44, 0.34, 0.32, 0.24, 0.2, 0.28, 0.44, 0.47],
                [0, 0.34, 0.42, 0.61, 1, 4.74, 4.86, 5, 9],
                83,
                n=16,
            )
            for y, r in [
                (0.32, 0.46),
                (0.55, 0.37),
                (0.71, 0.32),
                (1, 0.28),
                (4.42, 0.25),
                (4.68, 0.29),
                (4.86, 0.39),
            ]:
                m.shape(
                    p,
                    [r * 0.84, r, r, r * 0.83],
                    [y - 0.09, y - 0.04, y + 0.05, y + 0.1],
                    G,
                    n=20,
                )
            for j in range(9):
                a = j * pi / 8
                m.rod(
                    p + V(0.23 * cos(a), 1, 0.23 * sin(a)),
                    p + V(0.2 * cos(a), 4.45, 0.2 * sin(a)),
                    0.013,
                    G,
                )
            if i == 0:
                for j in range(8):
                    sphere(m, V(d * (1.92 + 0.114 * j), 4, -2.95), (0.135, 5, 0.25), R)
        c = V(0, 3.54, p[2])
        arc(m, c, abs(x), G, 0.11, 0, pi)
        for a in np.linspace(0, pi, 13):
            q = c + V(cos(a), sin(a), 0) * abs(x)
            sphere(m, q, (0.49, 0.37, 0.11), G)
            sphere(m, q + V(0, 0, 0.08), (0.45, 0.33, 0.09), R)
    for i in range(3):
        m.box(V(0, 0.075 + 0.15 * i, 0), (3.65 - 0.3 * i, 0.15, 2.46 - 0.34 * i), R)
        m.box(V(0, 0.14 + 0.15 * i, 0), (3.69 - 0.3 * i, 0.035, 2.5 - 0.34 * i), G)
    # Sunburst throne and inset tufted velvet.
    c = V(0, 2.02, -0.48)
    for a in np.linspace(0, 2 * pi, 36, endpoint=False):
        sphere(
            m, c + V(cos(a), sin(a), 0) * 1.03, (0.096, 0.34, 0.09), G, roll(a - pi / 2)
        )
    sphere(m, c, (1.07, 1.16, 0.17), G)
    sphere(m, c + V(0, 0, 0.07), (0.91, 1.02, 0.17), R)
    for a in np.linspace(0, 2 * pi, 32, endpoint=False):
        sphere(m, c + V(0.975 * cos(a), 1.07 * sin(a), 0.112), 0.041, I)
    m.box(V(0, 0.69, -0.13), (1.51, 0.49, 0.53), G)
    sphere(m, V(0, 0.92, -0.1), (0.83, 0.14, 0.32), R)
    for d in [-1, 1]:
        m.rod(V(d * 0.71, 0.46, 0.29), V(d * 0.71, 1.32, 0.29), 0.084, G)
        sphere(m, V(d * 0.71, 1.34, 0.29), 0.148, G)
        m.rod(V(d * 0.71, 1.28, -0.42), V(d * 0.71, 1.28, 0.3), 0.11, G)
        for z in [-0.85, 3.5]:
            p = V(d * (1.65 if z < 0 else 2.33), 0, z)
            m.shape(
                p,
                [0.31, 0.29, 0.11, 0.055, 0.19, 0.34, 0.34, 0.001],
                [0, 0.14, 0.26, 1.48, 1.62, 1.75, 1.82, 1.82],
                G,
            )
            sphere(m, p + 1.88 * up, (0.22, 0.17, 0.22), L)
        for j in range(3):
            y = 4.4 + 0.35 * j
            p = V(d * (1.3 + 0.4 * j), y, -1.4)
            m.rod(p, p + up * 4, 0.013, G)
            sphere(m, p, (0.14, 0.27, 0.14), L)
            for h in [-0.2, 0.2]:
                sphere(m, p + h * up, (0.16, 0.08, 0.16), G)


def person(
    m,
    t,
    who,
    o,
    yaw=0,
    mood="neutral",
    sit=0,
    reach=0,
    point=0,
    scroll=False,
    phase=0,
    stride=0.265,
    grip=0,
    nod=0,
    turn=0,
    talk=False,
):
    A = rot(yaw)
    travel = A

    def place(j, d):
        z = max(0, j + 0.5) * stride if phase and j > 0 else 0
        return o + travel @ V(d * 0.185, 0, z + (0.19 if royal and o[2] < 1 else 0))

    base = o + A @ V(0, 0, stride * phase)
    pos = base + up * (0.037 * sin(pi * phase) ** 2 - 0.32 * sit + 0.012 * sin(t * 4))
    # The arriving interpreter turns his shoulders to address the throne.
    if yaw < -2:
        A = A @ rot(0.91 * ease(0, 4.95, phase))

    def b(x, y, z):
        return pos + A @ V(x, y, z)

    royal = who == king
    old = who == wise
    soldier = who == guard
    coat, trim, hat = {
        king: (R, G, R),
        cold: (D, 84, D),
        wise: (I, T, I),
        guard: (R, D, G),
    }[who]
    hair = I if old else B
    for d, (heel, plant) in zip([-1, 1], steps(phase, place)):
        toe = heel + travel @ V(0, 0, 0.23)
        m.soles.append((heel, toe))
        if plant is not None:
            m.contacts.append((who.name + str(o[0]), d, plant, heel, toe))
        sphere(m, heel + travel @ V(0, 0.1, 0.09), (0.129, 0.1, 0.217), B, travel)
        sphere(m, toe + up * 0.117, (0.1, 0.062, 0.096), G, travel)
        m.rod(
            heel + 0.11 * up,
            b(d * 0.185, 0.59, 0.08 * sit + 0.09 * royal),
            0.117,
            D if royal else coat,
        )
    m.shape(
        pos,
        [0.001, 0.445, 0.443, 0.35, 0.331, 0.409, 0.342, 0.01],
        [0.31, 0.32, 0.388, 0.79, 0.86, 1.12, 1.28, 1.36],
        coat,
        R=A,
        depth=0.78,
    )
    for y, r, k, w in [
        (0.35, 0.456, trim, 0.05),
        (0.435, 0.446, G, 0.018),
        (0.81, 0.371, trim, 0.115),
        (0.88, 0.36, G, 0.021),
    ]:
        m.shape(pos, [r, r - 0.006], [y - w / 2, y + w / 2], k, R=A, depth=0.79)
    if old or royal:
        m.box(
            b(-0.14, 0.975, 0.296),
            (0.166, 0.786, 0.055),
            T if old else R,
            R=A @ roll(-0.29),
        )
        for d in [-1, 1]:
            m.box(
                b(-0.14 + d * 0.082, 0.975, 0.326),
                (0.016, 0.786, 0.021),
                G,
                R=A @ roll(-0.29),
            )
    for j in range(5):
        sphere(m, b(0.038, 0.56 + j * 0.135, 0.324), 0.029, G)
    if royal:
        for j in range(17):
            x = (j - 8) * 0.038
            sphere(m, b(x, 0.99 + 2.45 * x * x, 0.356 - x * x), 0.026, I)
        sphere(m, b(0, 0.956, 0.375), (0.076, 0.089, 0.039), G)
        sphere(m, b(0, 0.956, 0.409), (0.047, 0.068, 0.035), J)
    for d in [-1, 1]:
        hand = b(
            d * 0.51, 0.68 + 0.08 * cos(phase * pi), 0.16 + d * 0.22 * sin(phase * pi)
        )
        if reach:
            hand = lerp(hand, b(d * 0.625, 1.21 + 0.1 * sin(5 * t + d), 0.46), reach)
        if scroll and d == (1 if yaw < -2 else -1):
            hand = b(d * 0.46, 1.11, 0.42)
        if point and d == 1:
            hand = lerp(hand, b(0.59, 1.43, 0.655), point)
        if grip and (not soldier or grip == -d):
            hand = b(d * (0.59 if soldier else 0.5), 1.0, 0.25)
        elbow = lerp(hand, b(d * 0.31, 1.177, 0), 0.47) + A @ V(
            d * 0.085, -0.106, -0.08
        )
        for p, q in [(b(d * 0.31, 1.177, 0), elbow), (elbow, hand)]:
            m.rod(p, q, 0.107, coat)
        sphere(m, elbow, 0.11, coat)
        m.rod(lerp(elbow, hand, 0.57), lerp(elbow, hand, 0.81), 0.118, G)
        sphere(m, hand, (0.108, 0.113, 0.096), S)
        if point > 0.45 and d == 1:
            end = hand + A @ V(0.245, 0.022, 0.15) * point
            m.rod(hand, end, 0.041, S)
            sphere(m, end, 0.041, S)
        if reach > 0.55:
            sphere(m, hand + A @ V(-0.073 * d, 0.065, 0.046), (0.05, 0.078, 0.052), S)
        if scroll and d == (1 if yaw < -2 else -1):
            U = A @ roll(0.21)
            m.shape(
                hand, [0.001, 0.084, 0.084, 0.001], [-0.33, -0.33, 0.33, 0.33], I, R=U
            )
            for y in [-0.327, 0.327, 0]:
                sphere(
                    m,
                    hand + U @ V(0, y, 0),
                    (0.101, 0.036, 0.101),
                    R if not y else G,
                    U,
                )
    head = b(0, 1.685, 0.061)
    H = A @ rot(turn) @ tilt(nod + 0.022 * sin(4.1 * t)) @ roll(0.03 * sin(3 * t))

    def h(x, y, z):
        return head + H @ V(x, y, z)

    if mood != "surprised" and (t + 0.37 * who.ratio) % 3.31 < 0.087:
        mood = "blink"
    style, slot = _material(m, who, mood)
    _skull(m, head, H, style, who, slot)
    for d in [-1, 1]:
        sphere(m, h(d * 0.455 * who.ratio, -0.106, 0.008), (0.082, 0.119, 0.066), S, H)
        if royal:
            sphere(m, h(d * 0.483, -0.216, 0.04), (0.042, 0.078, 0.043), G, H)
        angle = (
            0.48
            if mood == "determined"
            else -0.4 if mood in ("surprised", "sad") else 0.13
        )
        sphere(
            m,
            h(0.142 * d, 0.097, 0.435),
            (0.106, 0.026, 0.029),
            hair,
            H @ roll(angle * d),
        )
        sphere(
            m,
            h(d * 0.099, -0.127, 0.455),
            (0.12, 0.037, 0.036),
            hair,
            H @ roll(-0.24 * d),
        )
        if royal or soldier:
            sphere(
                m,
                h(d * 0.205, -0.133, 0.406),
                (0.066, 0.028, 0.033),
                hair,
                H @ roll(0.48 * d),
            )
        if old:
            sphere(
                m,
                h(d * 0.23, -0.342, 0.24),
                (0.116, 0.192, 0.115),
                I,
                H @ roll(-d * 0.34),
            )
    if old or who == cold:
        for j in range(-2, 3):
            sphere(
                m,
                h(j * 0.073, -0.463 + 0.016 * j * j, 0.26),
                (0.109, 0.208 - 0.021 * j * j, 0.107),
                hair,
                H,
            )
    if old and mood == "smile" and 27.892 < t < 34.16:
        sphere(
            m, h(0, -0.213, 0.416), (0.081, 0.029 + 0.016 * sin(t * 23), 0.022), B, H
        )
    if talk or mood in ("surprised", "determined"):
        w = 0.099 if mood == "surprised" else 0.123
        y = 0.083 if mood == "surprised" else 0.042 + 0.024 * sin(t * 22)
        sphere(m, h(0, -0.219, 0.414), (w, y, 0.032), B, H)
        if mood != "surprised":
            sphere(m, h(0, -0.2, 0.441), (0.092, 0.018, 0.012), I, H)
    if who == cold:
        m.shape(head, [0.49, 0.495, 0.347, 0.01], [0.147, 0.244, 0.614, 0.618], D, R=H)
        m.shape(head, [0.494, 0.49], [0.186, 0.214], G, R=H)
        sphere(m, h(0, 0.318, 0.438), (0.057, 0.083, 0.026), G, H)
    elif soldier:
        sphere(m, h(0, 0.182, 0), (0.521, 0.33, 0.491), G, H)
        sphere(m, h(0, 0.192, 0), (0.538, 0.111, 0.514), D, H)
        sphere(m, h(0, 0.559, 0), (0.076, 0.161, 0.076), R, H)
    else:
        for j in range(4):
            sphere(
                m,
                h(0, 0.41 - 0.058 * j, 0),
                (0.529 + j * 0.019, 0.225 - j * 0.028, 0.499 + 0.013 * j),
                hat if j != 2 else trim,
                H @ roll((-0.16 if j % 2 else 0.14)),
            )
        if royal:
            sphere(m, h(0.12, 0.711, 0.241), (0.094, 0.306, 0.047), I, H @ roll(-0.39))
            sphere(m, h(0, 0.304, 0.535), (0.118, 0.162, 0.049), G, H)
            sphere(m, h(0, 0.304, 0.577), (0.077, 0.112, 0.046), J, H)
            sphere(m, h(-0.025, 0.355, 0.616), 0.02, I)


def torches(m, t):
    for d in [-1, 1]:
        for z in [-0.85, 3.5]:
            p = V(d * (1.65 if z < 0 else 2.33), 1.93, z)
            for j in [-1, 0, 1]:
                sphere(
                    m,
                    p + V(0.085 * j, 0.09, 0),
                    (0.094, 0.281 + 0.066 * sin(12 * t + j) + 0.09 * (j == 0), 0.102),
                    L,
                    roll(0.22 * sin(j + 10 * t)),
                )


def fury(m, t):
    rise = ease(17.25, 17.83, t)
    person(
        m,
        t,
        king,
        V(0, 0.45, 0),
        mood="determined" if rise > 0.25 else "surprised",
        sit=1 - rise,
        point=ease(17.774, 18.34, t),
        talk=rise > 0.28,
        nod=0.09 * rise,
    )
    phase = max(0, t - 19.72) * 2.85
    if t > 18.36:
        person(
            m,
            t,
            cold,
            V(0, 0, 4.38),
            mood="surprised",
            phase=phase,
            grip=1,
            nod=0.09,
            turn=0.25 * sin(t * 6),
        )
        for d in [-1, 1]:
            person(
                m,
                t,
                guard,
                V(1.105 * d, 0, 4.3),
                mood="determined",
                phase=phase,
                grip=d,
                turn=-0.12 * d,
            )


def shot(name, start, end, y, z, dist, enddist, x=0, light="noon", bank=0):
    return Shot(
        name,
        start,
        [
            (start - 0.35, (x, y, z + dist), (0, y, z), 49, bank),
            (end + 0.35, (-x * 0.55, y, z + enddist), (0, y, z), 49, 0),
        ],
        light=light,
        rim=1.34,
        sd=0.26,
    )


punishment = Shot(
    "punishment",
    16.6,
    [
        (16.25, (-0.21, 1.66, 3.92), (0, 1.68, 0), 47),
        (17.32, (-0.14, 1.67, 3.53), (0, 1.7, 0), 47),
        (17.97, (0, 1.83, 3.77), (0, 1.99, 0), 49),
        (18.65, (0.12, 4.45, 6.46), (0, 2.0, 0.5), 51),
        (19.64, (0.22, 4.69, 11.67), (0, 1.5, 2.8), 52),
        (21.98, (-0.12, 4.26, 12.76), (0, 1.38, 4.22), 52),
    ],
    rim=1.47,
    sd=0.19,
)


shots = [
    shot("dream", 0, 4.4, 1.61, 20, 4.5, 3.65, 0.2, bank=-6),
    shot("darbar", 4.4, 8.6, 1.84, 0.87, 11.63, 8.67, 1.3),
    shot("memory", 8.6, 10, 1.58, 0, 4.6, 3.87, -0.6),
    shot("verdict", 10, 16.6, 1.52, 2.38, 5.24, 2.94, -0.64, bank=4),
    punishment,
    shot("arrival", 21.6, 23.772, 1.6, 2, 7.65, 6.27, -1),
    shot("retelling", 23.772, 25.7, 1.66, 0, 4.7, 3.79, 0.48),
    shot("blessing", 25.7, 29.845, 1.52, 2.38, 5.3, 3.93, 0.6),
    shot("longlife", 29.845, 34.2, 1.44, 2.38, 4.04, 5.59, -0.71),
    shot("reward", 34.2, 37.4, 1.55, 1.18, 7.68, 6.28, 0.55),
    shot("mirror", 37.4, 41.018, 1.36, 20, 6.69, 5.61),
    shot("harsh", 41.018, 42.973, 1.55, 2.38, 4.32, 3.66, 0.31, bank=-4),
    shot("gentle", 42.973, 46.3, 1.55, 2.38, 4.52, 3.84, -0.32),
    shot("lamps", 46.3, 53.5, 1.49, 20, 6.32, 5.56),
    shot("balance", 53.5, 58.8, 1.52, 20, 7.27, 6.1),
    shot("heart", 58.8, 63.9, 1.67, 20, 6.42, 5.61, 0.35),
    shot("weigh", 63.9, 67.851, 1.52, 20, 6.37, 6.84),
    shot("remedy", 67.851, 71, 1.67, 20, 6.08, 5.65, -0.29),
    shot("phone", 71, 80.5, 1.12, 20, 6.71, 6.71),
]


def sparks(m, t, c, amount=42, blue=False):
    for i in range(amount):
        x = sin(i * 31.8) * 1.82 + 0.1 * sin(t + i)
        y = (i * 1.379 + 0.24 * t) % 4.4 - 2.2
        z = -0.45 + cos(i * 4.77) * 0.46
        sphere(
            m,
            c + V(x, y, z),
            0.003 + 0.013 * (0.5 + 0.5 * sin(i + t * 3)) ** 2,
            90 if blue else L,
        )


def dream(m, t):
    wake = ease(0.23, 0.73, t)
    person(
        m,
        t,
        king,
        V(0, 0.12, 20),
        mood="surprised" if wake > 0.48 else "blink",
        sit=1 - wake,
        reach=wake,
        nod=0.44 - 0.57 * wake,
        turn=0.166 * sin(t * 3),
    )
    sparks(m, t, V(0, 1.6, 20), 64, True)
    for j in range(8):
        d = 1 if j % 2 else -1
        i = j // 2
        y = (0.55 + 0.14 * (j % 2) + 1.16 * i - 0.34 * t) % 4.64 - 0.53
        age = max(0, t - 3.368 - 0.045 * i)
        x = d * (0.45 + 0.13 * sin(2 * t + j))
        if 1.1 < y < 2.6:
            x += d * 0.19 * sin((y - 1.1) * pi / 1.5)
        p = V(x, y - 3.4 * age**2, 20.86 + 0.15 * cos(j))
        U = roll(d * (0.48 + 0.48 * sin(t * 1.6 + i) + age * 5)) @ rot(
            0.46 * sin(t + j)
        )
        size = 0.84 + 0.25 * sin(j * 7.4)
        if age <= 0:
            m.shape(
                p,
                V(0.085, 0.149, 0.164, 0.159, 0.127, 0.001) * size,
                V(-0.052, -0.03, 0.051, 0.143, 0.186, 0.201) * size,
                90,
                R=U,
                depth=0.8,
            )
        else:
            for k in range(8):
                u = V(cos(k * 2.4), sin(k * 2.4), sin(k)) * (0.066 + 0.68 * age)
                m.box(
                    p + U @ u * size, (0.087, 0.081, 0.067), 90, R=U @ tilt(k + age * 5)
                )
        for side in [-1, 1]:
            q = p + U @ V(side * (0.068 + age * 0.55), 0, 0) * size
            m.shape(
                q,
                V(0.001, 0.029, 0.062, 0.084, 0.074) * size,
                V(-0.235, -0.204, -0.104, -0.026, 0.018) * size,
                90,
                R=U @ roll(side * (0.188 + age * 2)),
            )
    if t > 3.368:
        m.uniforms.update(flash=0.12 * (1 - ease(3.368, 3.57, t)), burst=(0, 2, 21))


def purse(m, p, t):
    m.shape(
        p,
        [0.001, 0.138, 0.181, 0.156, 0.078, 0.123, 0.001],
        [-0.17, -0.152, -0.051, 0.038, 0.118, 0.182, 0.188],
        G,
    )
    sphere(m, p + up * 0.106, (0.112, 0.032, 0.105), R)
    sphere(m, p + V(0, -0.02, 0.174), (0.071, 0.071, 0.022), J)
    for i in range(8):
        a = (t - 36.16 - i * 0.054) * 1.63
        if 0 < a < 1:
            sphere(
                m,
                p + V(0.29 * cos(i * 4) * a, 0.15 + 1.83 * a * (1 - a), 0.12 * sin(i)),
                (0.06, 0.012, 0.061),
                G,
                roll(i + 7 * a),
            )


def court(m, t):
    name = m.shot
    torches(m, t)
    if name == "punishment":
        fury(m, t)
    elif name in ["darbar", "arrival", "memory", "retelling"]:
        arriving = name == "arrival"
        person(
            m,
            t,
            king,
            V(0, 0.45, 0),
            sit=1,
            mood="sad",
            reach=(
                0.82 * gesture(t, 4.91, 6.5)
                if name == "darbar"
                else 0.64 + 0.18 * sin(t * 5)
            ),
            turn=0.38 if name in ["darbar", "arrival"] else 0.16,
            talk=name in ["memory", "retelling"],
        )
        if name in ["darbar", "arrival"]:
            phase = 5 * ease(21.6 if arriving else 4.4, 23.56 if arriving else 6.45, t)
            person(
                m,
                t,
                wise if arriving else cold,
                V(1.74, 0, 3.64),
                yaw=-2.76,
                phase=phase,
                turn=0.87,
                scroll=not arriving,
                mood="smile" if arriving else "determined",
                nod=0.21 * gesture(t, 6.54, 7.6),
            )
    elif name in ["verdict", "harsh"]:
        person(
            m,
            t,
            cold,
            V(0, 0, 2.38),
            mood="determined",
            scroll=True,
            turn=-0.08,
            nod=0.11 * sin(t * 3),
            talk=t > 11.444,
            reach=0.83 * gesture(t, 13.3, 16.72),
        )
    elif name in ["blessing", "longlife", "gentle"]:
        person(
            m,
            t,
            wise,
            V(0, 0, 2.38),
            mood="smile" if t >= 26.916 else "neutral",
            turn=0.12 * cos(t * 2),
            nod=0.14 * gesture(t, 27.61, 28.869),
            reach=0.28
            + 0.71
            * max(
                gesture(t, 27.6, 30.6),
                gesture(t, 31.31, 34.43),
                gesture(t, 43.16, 46.1),
            ),
        )
        sparks(m, t, V(0, 1.6, 2.38), round(54 * ease(26.916, 29.218, t)))
    elif name == "reward":
        u = ease(35.92, 36.76, t)
        person(
            m,
            t,
            king,
            V(-0.685, 0.45, 0.37),
            yaw=0.57,
            mood="smile" if t > 35.1 else "neutral",
            reach=0.86,
            nod=-0.12 * gesture(t, 35, 36),
        )
        person(
            m,
            t,
            wise,
            V(0.76, 0, 1.52),
            yaw=-0.86,
            mood="smile",
            reach=0.88,
            nod=0.23 * u,
        )
        purse(
            m,
            lerp(V(0.02, 1.72, 0.52), V(0.09, 1.33, 1.56), u) + up * 0.25 * sin(pi * u),
            t,
        )
        sparks(m, t, V(0, 1.62, 1.4))


def contrast(m, t):
    for d in [-1, 1]:
        person(
            m,
            t,
            cold if d < 0 else wise,
            V(0.65 * d, 0, 20),
            yaw=-0.18 * d,
            mood="determined" if d < 0 else "smile",
            scroll=d < 0,
            reach=0.63 if d > 0 else 0,
            nod=0.065 * sin(t * 4 + d),
            talk=d < 0,
        )
        arc(m, V(0.82 * d, 1.73, 19.54), 0.691, 93 if d < 0 else L, 0.012)
    sparks(m, t, V(0, 1.7, 20))
    label(m, V(0, 2.84, 20), 51)


def lamps(m, t):
    person(
        m,
        t,
        king,
        V(0, 0.27, 20),
        mood="smile" if t < 50.675 else "sad",
        turn=0.19 * sin(t * 2),
    )
    for j in range(5):
        p = V((j - 2) * 0.55, 0.47 + 0.14 * (j == 2), 20.62)
        sphere(m, p, (0.23, 0.092, 0.142), G)
        a = 1 if j == 2 else 1 - ease(50.675 + j * 0.43, 51.144 + j * 0.43, t)
        if a > 0:
            sphere(
                m,
                p + up * 0.175,
                (0.061 * a, 0.155 * a, 0.065 * a),
                L,
                roll(0.156 * sin(6 * t)),
            )
        else:
            m.air.smoke(p + up * 0.11, t, 0.18)
    sparks(m, t, V(0, 1.73, 20))


def label(m, p, k):
    m.uniforms.update(burst=p)
    w = 2.85 if k == 50 else 1.54
    m.box(p - V(0, 0, 0.01), (w, 0.6, 0.02), k)
    for d in [-1, 1]:
        m.box(p + V(0, d * 0.303, 0), (w, 0.015, 0.016), G)
        if k == 51:
            m.box(p + V(0.79 * d, 0, 0), (0.109, 0.109, 0.039), G, R=roll(pi / 4))


def jewel_heart(m, p, material, yaw):
    # Closed heart with a cleft, a tapered point and a domed front and back.
    a = np.linspace(0, 2 * pi, 97)
    x = np.sin(a) ** 3
    y = (
        13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a) + 2.5
    ) / 16
    b = np.linspace(0.001, pi - 0.001, 39)[:, None]
    r = np.sin(b)
    surface = np.stack(
        (0.454 * r * x, 0.46 * r * y, 0.239 * np.cos(b) + 0 * x), axis=-1
    )
    m.add(surface @ rot(yaw).T + p, material)


def scales(m, t):
    # The two pans react to 'tod', 'muskaan', 'tolein', 'marham' and 'zakhm'.
    tilt_angle = 0.104 * sin(2.75 * (t - 53.5)) * (1 - ease(59.4, 60.075, t))
    tilt_angle += 0.224 * gesture(t, 59.74, 61.1) - 0.144 * gesture(t, 61.16, 63.8)
    tilt_angle += 0.105 * sin(4 * t) * gesture(t, 63.9, 66.184)
    tilt_angle += -0.158 * gesture(t, 67.88, 69.33) + 0.22 * ease(69.76, 70.22, t)
    pivot = V(0, 2.59, 20)
    # Recessed royal arch with beaded trim, garnet drapes and pendant lights.
    arch = V(0, 2.21, 18.93)
    for radius, width, k in [(1.64, 0.074, D), (1.56, 0.018, G), (1.49, 0.013, G)]:
        arc(m, arch, radius, k, width, 0, pi, 64)
    for a in np.linspace(0, pi, 37):
        sphere(m, arch + V(1.525 * cos(a), 1.525 * sin(a), 0), 0.023, G)
    for d in [-1, 1]:
        for i in range(4):
            sphere(
                m,
                V(d * (1.78 + 0.118 * i), 2, 18.86),
                (0.129, 3.72, 0.146),
                R if i % 2 else D,
            )
        for i in range(2):
            lamp = V(d * (1.19 + 0.245 * i), 3.48 - 0.42 * i, 19.21)
            m.rod(lamp, lamp + up * 2, 0.008, G)
            sphere(m, lamp, (0.062, 0.147, 0.06), L)
            for side in (-1, 1):
                sphere(m, lamp + 0.106 * side * up, (0.085, 0.044, 0.084), G)
    # Turned pedestal, jeweled fulcrum and gilt beam.
    m.shape(
        pivot,
        [
            0.001,
            0.7,
            0.7,
            0.59,
            0.58,
            0.36,
            0.26,
            0.13,
            0.081,
            0.069,
            0.128,
            0.083,
            0.12,
            0.001,
        ],
        [
            -2.37,
            -2.37,
            -2.29,
            -2.26,
            -2.18,
            -2.12,
            -2.04,
            -1.91,
            -1.71,
            -0.43,
            -0.31,
            -0.24,
            0.18,
            0.5,
        ],
        G,
    )
    for y, r, k in [
        (-2.23, 0.617, R),
        (-2.12, 0.406, G),
        (-1.92, 0.185, G),
        (-1.78, 0.126, J),
        (-0.38, 0.142, G),
        (0.197, 0.13, G),
        (0.32, 0.087, J),
    ]:
        sphere(m, pivot + up * y, (r, 0.046, r), k)
    sphere(m, pivot + V(0, 0, 0.064), (0.208, 0.208, 0.094), G)
    sphere(m, pivot + V(0, 0, 0.133), (0.136, 0.136, 0.052), T)
    m.box(pivot + V(0, 0, 0.188), (0.137, 0.137, 0.028), J, R=roll(pi / 4))
    beam = roll(tilt_angle)
    for d in (-1, 1):
        end = pivot + beam @ V(0.735 * d, 0, 0)
        m.rod(pivot, end, 0.058, G)
        arc(m, end, 0.066, G, 0.021)
        for i in range(1, 10):
            u = i / 10
            sphere(m, lerp(pivot, end, u) + V(0, 0.134 * sin(pi * u), 0), 0.026, G)
        pan = end - 1.293 * up
        for side in (-1, 1):
            hook = pan + V(0.521 * side, 0, 0)
            m.rod(end, hook, 0.012, G)
            for u in np.linspace(0.07, 0.96, 10):
                sphere(m, lerp(end, hook, u), 0.022, G)
        m.shape(
            pan,
            [0.001, 0.17, 0.36, 0.502, 0.537, 0.54, 0.001],
            [-0.215, -0.171, -0.124, -0.056, -0.013, 0.021, 0.023],
            G,
            depth=0.78,
        )
        sphere(m, pan + up * 0.022, (0.472, 0.031, 0.37), R)
        sphere(m, pan - 0.205 * up, (0.064, 0.095, 0.064), J)
        c = pan + V(0, 0.475, 0.055)
        if t < 58.8:
            sphere(m, c, (0.347, 0.232, 0.14), R if d < 0 else T)
            m.box(
                c + V(0.166 * d, -0.187, 0),
                (0.14, 0.14, 0.058),
                R if d < 0 else T,
                R=roll(0.43),
            )
            for i in [-1, 0, 1]:
                sphere(m, c + V(0.093 * i, 0, 0.14), 0.025, I)
        else:
            if d < 0:
                m.uniforms.update(burst=c)
            else:
                for a in np.linspace(0, 2 * pi, 28, endpoint=False):
                    ray = V(cos(a), sin(a), 0)
                    origin = c - V(0, 0, 0.33)
                    m.rod(
                        origin + 0.36 * ray,
                        origin
                        + (0.51 + 0.051 * cos(14 * a) + 0.018 * sin(4 * t)) * ray,
                        0.006,
                        L,
                    )
            jewel_heart(m, c, 95 if d < 0 else 96, d * 0.102 * sin(2 * t))
    if t < 58.8:
        label(m, V(0, 3.44, 20), 51)
    sparks(m, t, V(0, 1.9, 19.5), 58)


def phone(m, t):
    # A miniature live 3D set behind a rounded glass bezel.
    c = V(0, 1.745, 20.77)
    for w, h, k, z, thick in [
        (0.824, 1.466, J, 0, 0.045),
        (0.774, 1.418, 92, 0.025, 0.077),
        (0.711, 1.356, G, 0.05, 0.011),
    ]:
        for d in [-1, 1]:
            m.box(c + V(d * w, 0, z), (2 * thick, 2 * (h - 0.145), 0.016), k)
            m.box(c + V(0, h * d, z), (2 * (w - 0.145), 2 * thick, 0.016), k)
            for side in [-1, 1]:
                start = (
                    (0 if side > 0 else pi / 2)
                    if d > 0
                    else (1.5 * pi if side > 0 else pi)
                )
                corner = c + V(side * (w - 0.145), d * (h - 0.145), z)
                a = np.linspace(start, start + pi / 2, 24)
                axes = np.stack([np.cos(a), np.sin(a), 0 * a], axis=1)
                surface = np.stack(
                    [corner + axes * (0.145 + i * thick) for i in (-1, 1)]
                )
                m.add(
                    surface,
                    k,
                    n=np.broadcast_to(V(0, 0, 1), surface.shape),
                    closed=False,
                )
    m.box(c + V(0, 0.108, -1.16), (1.875, 3.452, 0.03), 94)
    for y in (1.86, 2.2):
        m.box(V(-0.88, y, 20.77), (0.041, 0.236, 0.06), J)
    m.box(c + V(0, 1.312, 0.054), (0.365, 0.084, 0.046), 92)
    m.box(c + V(0, -1.29, 0.051), (0.364, 0.021, 0.041), I)
    for j in range(2):
        arc(m, V(0, 2.08, 19.79), 0.71 + 0.073 * j, G, 0.012)
    person(
        m,
        t,
        king,
        V(0, 0.33, 20),
        mood="smile",
        turn=0.21 * sin(2 * t),
        reach=0.46 + 0.29 * sin(3 * t),
    )
    label(m, V(0, -0.52, 20.55), 50)
    sparks(m, t, V(0, 1.55, 19.91), 34)


def animate(m, t):
    name = m.shot
    if name in (
        "dream",
        "mirror",
        "lamps",
        "balance",
        "heart",
        "weigh",
        "remedy",
        "phone",
    ):
        m.box(
            V(0, 1.65, 18.56),
            (18, 18, 0.1),
            97 if name in ("balance", "weigh", "heart", "remedy") else 89,
        )
        {
            "dream": dream,
            "mirror": contrast,
            "lamps": lamps,
            "harsh": court,
            "gentle": court,
            "balance": scales,
            "weigh": scales,
            "heart": scales,
            "remedy": scales,
            "phone": phone,
        }[name](m, t)
    else:
        court(m, t)


scene = Scene(
    80.5,
    shots,
    world,
    animate,
    (king, cold, wise, guard),
    cues=[
        (3.368, "crack"),
        (13.748, "rumble"),
        (17.774, "thump"),
        (29.218, "chime"),
        (36.76, "chime"),
        (60.075, "crack"),
        (68.469, "chime"),
        (70.074, "crack"),
    ],
    music=0,
    shader=shader,
    signs=("", "DM 'COURSE'", "SACH"),
)
# The engine measures every listed face, including off-camera actors.
# Use the actual speaking and supporting cast for the isolated shot.
import os

if os.getenv("BADSHAH_SHOT") == "punishment":
    scene.cast = (king, cold, guard)
