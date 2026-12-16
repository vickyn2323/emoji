"""👍 Like that 'confirms an order': porcelain thumbs-up (reference illustration style)
+ glossy green 'filled' badge whose check mark draws on. Soft motion."""
import math

from bolt2 import BASE, DEPTH, FADE, RIM, STRIP, _rgb, glow, lin_fill, lin_stroke
from lottie import OP, P, animation, group, kf, layer, path, rounded_poly, stroke

SOFT = (0.42, 0, 0.58, 1)


def _rot(pts, ang, c=(0, 0)):
    a = math.radians(ang)
    return [(c[0] + x * math.cos(a) - y * math.sin(a), c[1] + x * math.sin(a) + y * math.cos(a), r)
            for x, y, r in pts]


# ---- thumbs-up silhouette (union of parts, local coords)
FIST = [(-118, -46, 46), (40, -46, 30), (40, 168, 40), (-118, 168, 56)]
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


def thumb_strips():
    """Reference-style stacked translucent strips on the thumb (volume)."""
    out = []
    a = math.radians(8)
    for k in range(10):
        h = 40 + k * 14
        q = [(-36, -184), (36, -184), (36, -184 + h), (-36, -184 + h)]
        q = [[-62 + x * math.cos(a) - (y + 20) * math.sin(a) + 0, -20 + x * math.sin(a) + (y + 20) * math.cos(a)]
             for x, y in q]
        out.append(group([path(q), lin_fill(STRIP, q[0], q[1], o=14)], nm="strip"))
    return out


def hand_groups():
    u = parts
    return (
        [group(creases() + [stroke("#8C93B3", 5)], nm="creases")] +
        [
            group(u() + [glow((-58, -150), 46, "#FFFFFF", 85)], nm="hi_tip"),
            group(u() + [glow((-70, -90), 60, "#FFFFFF", 55)], nm="hi_thumb"),
            group(u() + [glow((-10, -110), 55, "#7C86A9", 30)], nm="thumb_shade"),
            group(u() + [glow((-110, 40), 70, "#FFFFFF", 65)], nm="hi_fist"),
            group(u() + [glow((60, -30), 60, "#FAFCFF", 60)], nm="hi_fingers"),
            group(u() + [glow((70, 120), 110, "#747C9E", 26)], nm="shade"),
            group(u() + [glow((-30, 0), 190, "#FFFFFF", 40)], nm="hi_wide"),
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
    pos = kf((0, [236, 452], SOFT), (18, [236, 452], SOFT), (38, [236, 438], SOFT), (T_PRESS, [236, 456], SOFT),
             (64, [236, 450], SOFT), (76, [236, 452]), (OP, [236, 452]))
    scl = kf((0, [88, 88], SOFT), (38, [87, 89.5], SOFT), (T_PRESS, [90, 86], SOFT), (66, [88, 88]), (OP, [88, 88]))
    hand = layer(hand_groups(), nm="Like", p=pos, a=(0, 168), r=rot, s=scl)
    pop = kf((0, [100, 100], SOFT), (T_PRESS, [100, 100], SOFT), (T_PRESS + 9, [114, 114], SOFT),
             (T_PRESS + 20, [97, 97], SOFT), (T_PRESS + 30, [100, 100]), (OP, [100, 100]))
    badge = layer(badge_groups(T_PRESS + 4), nm="Filled", p=(392, 132), s=pop)
    return animation([hand, badge], "like")
