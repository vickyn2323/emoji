"""👋 Waving hand — the classic waving-hand emoji form, drawn as one metallic 3D silhouette
in the Secret Terminal palette. Waves from the wrist, then rests. Nothing disappears."""
import math

from lottie import OP, animation, gfill, group, gstroke, kf, layer, path, rounded_poly, stroke

FACE = [(0, "#E3E5F3"), (0.55, "#B4B8CF"), (1, "#7F849F")]
CREASE = "#7C8099"


def _rotate(pth, base, angle):
    a = math.radians(angle)
    ca, sa = math.cos(a), math.sin(a)
    rot = lambda x, y: [x * ca - y * sa, x * sa + y * ca]
    k = pth["ks"]["k"]
    v = [[p[0] + base[0], p[1] + base[1]] for p in (rot(*q) for q in k["v"])]
    return path(v, [rot(*q) for q in k["i"]], [rot(*q) for q in k["o"]])


def capsule(base, angle, w, length):
    """Finger: rounded bar from base point going 'up' by length, tilted by angle (deg, clockwise)."""
    r = w / 2
    pts = [(-r, -length, r), (r, -length, r), (r, 0, r * 0.6), (-r, 0, r * 0.6)]
    return _rotate(rounded_poly(pts), base, angle)


FINGERS = [  # base, angle, width, length
    ((178, 282), -10, 56, 212),   # index
    ((236, 276), -2, 58, 234),    # middle
    ((294, 280), 6, 56, 218),     # ring
    ((347, 296), 16, 50, 176),    # pinky
]
THUMB = ((180, 392), -46, 62, 150)


def palm():
    return rounded_poly([(150, 250, 40), (372, 250, 40), (372, 452, 96), (150, 452, 96)])


def parts():
    return [palm()] + [capsule(*f) for f in FINGERS] + [capsule(*THUMB)]


def _hex(c):
    return "#%02X%02X%02X" % tuple(c)


def hand_groups():
    depth, step = 6, 3
    out = []
    # top: palm face again, hiding the finger creases where fingers join the palm
    out.append(group([palm(), gfill(FACE, (0, 40), (0, 460))], nm="palm_cover"))
    out.append(group([capsule(*f) for f in FINGERS] + [capsule(*THUMB), stroke(CREASE, 4)], nm="creases"))
    out.append(group(parts() + [gfill([(0, "#FFFFFF"), (1, "#B4B8CF")], (120, 60), (300, 320), o=28)], nm="gloss"))
    out.append(group(parts() + [gfill(FACE, (0, 40), (0, 460))], nm="face"))
    out.append(group(parts() + [stroke("#FFFFFF", 7, o=75)], nm="rim", p=[-3, -3]))
    for i in range(depth, 0, -1):  # metallic extrusion
        k = (i - 1) / (depth - 1)
        c0 = [int(0x6A + (0x2E - 0x6A) * k), int(0x6E + (0x30 - 0x6E) * k), int(0x84 + (0x3A - 0x84) * k)]
        c1 = [max(0, v - 0x22) for v in c0]
        out.append(group(parts() + [gfill([(0, _hex(c0)), (1, _hex(c1))], (60, 40), (420, 460))],
                         nm=f"side{i}", p=[i * step, i * step]))
    out.append(group(parts() + [stroke("#0E0F13", 4, o=70)], nm="edge", p=[depth * step, depth * step]))
    return out


def motion_lines():
    arcs = []
    for n, r in enumerate([292, 334]):
        a0, a1 = math.radians(214), math.radians(236)
        pts = [[r * math.cos(t), r * math.sin(t)] for t in (a0, (a0 + a1) / 2, a1)]
        arcs.append(group([path(pts, closed=False),
                           gstroke([(0, "#E3E5F3"), (1, "#8A8EAB")], (-200, -100), (-100, -200), 16)],
                          nm=f"arc{n}"))
    return arcs


def wave():
    keys = [(0, 0), (14, -14), (30, 10), (46, -14), (62, 10), (80, 0, "hold"), (OP, 0)]
    tilt = -14  # resting tilt, like the classic emoji
    hand = layer(hand_groups(), nm="hand", p=(290, 470), a=(262, 452), s=(82, 82),
                 r=kf(*[(k[0], k[1] + tilt) + k[2:] for k in keys]))
    lines = layer(motion_lines(), nm="lines", p=(300, 330),
                  r=kf(*[(k[0], k[1] * 0.6) + k[2:] for k in keys]))
    return animation([lines, hand], "wave")
