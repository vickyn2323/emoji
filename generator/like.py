"""👍 Thumbs up in the reference porcelain illustration style. Soft press motion."""
import math

from bolt2 import BASE, DEPTH, FADE, RIM, STRIP, _rgb, glow, lin_fill, lin_stroke
from lottie import OP, P, animation, group, kf, layer, path, rounded_poly, stroke

SOFT = (0.42, 0, 0.58, 1)


def _rot(pts, ang, c=(0, 0)):
    a = math.radians(ang)
    return [(c[0] + x * math.cos(a) - y * math.sin(a), c[1] + x * math.sin(a) + y * math.cos(a), r)
            for x, y, r in pts]


# ---- thumbs-up silhouette (union of parts, local coords)
FIST = [(-118, -46, 60), (40, -46, 30), (40, 168, 60), (-118, 168, 92)]
THUMB = _rot([(-42, -186, 42), (46, -186, 44), (50, 0, 20), (-46, 0, 20)], 14, (-58, -22))
FINGERS = [(-6, -54, 150, 50), (-6, -2, 146, 50), (-6, 50, 136, 50), (-6, 102, 118, 48)]  # x0, y, length, h


def _finger(x0, y, length, h):
    r = h / 2
    return [(x0, y, 8), (x0 + length, y, r), (x0 + length, y + h, r), (x0, y + h, 8)]


def parts():
    return ([rounded_poly(FIST), rounded_poly(THUMB)] +
            [rounded_poly(_finger(*f)) for f in FINGERS])


def creases():
    out = []
    for x0, y, length, h in FINGERS[1:]:
        out.append(path([[x0 + 22, y], [x0 + length - 18, y]], closed=False))
    return out


def _quad_group(q, s, e):
    return group([path([list(p) for p in q]), lin_fill(STRIP, s, e, o=14)], nm="strip")


def finger_strips():
    """Reference technique: stacked translucent quads give each folded finger a rounded volume."""
    out = []
    for x0, y, length, h in FINGERS:
        xl, xr = x0 + 14, x0 + length - h / 2
        for k in range(9):
            yb = y + 10 + k * (h - 14) / 8
            out.append(_quad_group([(xl, y + 4), (xr, y + 4), (xr, yb), (xl, yb)], (xl, y + 4), (xl + 6, y + h)))
    return out


def thumb_strips():
    out = []
    a = math.radians(14)
    tf = lambda x, y: (-58 + x * math.cos(a) - (y + 22) * math.sin(a), -22 + x * math.sin(a) + (y + 22) * math.cos(a))
    for k in range(10):
        xr = -30 + k * 7.5
        q = [tf(-36, -140), tf(xr, -140), tf(xr, -36), tf(-36, -36)]
        out.append(_quad_group(q, tf(-40, -100), tf(44, -100)))
    return out


def hand_groups():
    u = parts
    return (
        [group(creases() + [stroke("#7F87A8", 5)], nm="creases")] +
        finger_strips() + thumb_strips() +
        [
            group(u() + [glow((-58, -150), 46, "#FFFFFF", 85)], nm="hi_tip"),
            group(u() + [glow((-70, -90), 60, "#FFFFFF", 55)], nm="hi_thumb"),
            group(u() + [glow((-10, -110), 55, "#7C86A9", 30)], nm="thumb_shade"),
            group(u() + [glow((-110, 40), 70, "#FFFFFF", 65)], nm="hi_fist"),
            group(u() + [glow((60, -30), 60, "#FAFCFF", 60)], nm="hi_fingers"),
            group(u() + [glow((70, 120), 110, "#747C9E", 30)], nm="shade"),
            group(u() + [glow((-20, -40), 60, "#7C86A9", 40)], nm="shade_thumb_base"),
            group(u() + [glow((-100, 150), 70, "#747C9E", 35)], nm="shade_fist"),
            group(u() + [glow((120, 0), 80, "#7C86A9", 25)], nm="shade_tips"),
            group(u() + [glow((-40, -20), 160, "#FFFFFF", 30)], nm="hi_wide"),
            group(u() + [lin_fill(BASE, (-150, -220), (140, 200))], nm="base"),
            group(u() + [lin_stroke(RIM, (-170, -200), (150, 80), 14)], nm="rim"),
        ] +
        [group(u() + [lin_stroke(DEPTH, (-180, 0), (180, 0), 14)], nm=f"depth{n}", p=p)
         for n, p in enumerate([[1.5, 8], [3, 16]])]
    )


# ---- green 'order filled' badge
GREEN = [(0, "#7FF2C0"), (0.35, "#2FDC93"), (0.7, "#16A86C"), (1, "#0D7A4E")]
GREEN_RIM = [(0, "#E9FFF5"), (0.4, "#8BEBC3"), (1, "#0C5E3D")]
GREEN_DEPTH = [(0, "#0B4F34"), (0.5, "#13794F"), (1, "#083A26")]
BR = 64


def circle():
    k = 0.5523 * BR
    return path([[0, -BR], [BR, 0], [0, BR], [-BR, 0]],
                [[-k, 0], [0, -k], [k, 0], [0, k]], [[k, 0], [0, k], [-k, 0], [0, -k]])


def badge_groups(t_check):
    s_keys = kf((0, 0), (OP - 20, 0, SOFT), (OP - 6, 100, "hold"), (OP, 0))
    e_keys = kf((0, 0, "hold"), (t_check, 0, SOFT), (t_check + 16, 100), (OP, 100))
    check = path([[-30, 2], [-8, 24], [32, -20]], closed=False)
    return [
        group([check, {"ty": "tm", "s": s_keys, "e": e_keys, "o": P(0), "m": 1},
               stroke("#FFFFFF", 17)], nm="check"),
        group([circle(), glow((-22, -30), 30, "#FFFFFF", 70)], nm="hi"),
        group([circle(), lin_fill(GREEN, (-40, -60), (40, 60))], nm="base"),
        group([circle(), lin_stroke(GREEN_RIM, (-60, -60), (60, 60), 10)], nm="rim"),
        group([circle(), lin_stroke(GREEN_DEPTH, (-64, 0), (64, 0), 10)], nm="depth", p=[1, 6]),
        group([circle(), lin_stroke(GREEN_DEPTH, (-64, 0), (64, 0), 10)], nm="depth2", p=[2, 11]),
    ]


def like():
    T_PRESS = 52
    rot = kf((0, -10, SOFT), (18, -10, SOFT), (38, -17, SOFT), (T_PRESS, -7, SOFT), (64, -11, SOFT),
             (76, -10, SOFT), (OP, -10))
    pos = kf((0, [262, 448], SOFT), (18, [262, 448], SOFT), (38, [262, 432], SOFT), (T_PRESS, [262, 452], SOFT),
             (64, [262, 446], SOFT), (76, [262, 448]), (OP, [262, 448]))
    scl = kf((0, [100, 100], SOFT), (38, [99, 101.5], SOFT), (T_PRESS, [102, 98], SOFT), (66, [100, 100]), (OP, [100, 100]))
    hand = layer(hand_groups(), nm="Like", p=pos, a=(0, 168), r=rot, s=scl)
    return animation([hand], "like")
