"""👍 Thumbs up — proportions of the classic thumbs-up emoji (cuff on the left, thumb leaning left,
four stacked folded fingers on the right), drawn in the reference porcelain illustration style."""
from bolt2 import BASE, DEPTH, RIM, STRIP, glow, lin_fill, lin_stroke
from lottie import OP, animation, group, kf, layer, path, rounded_poly, stroke

SOFT = (0.42, 0, 0.58, 1)
CX, CY = 250, 232          # design was laid out on a 480 grid; this is its centre


def _p(pts):
    return rounded_poly([(x - CX, y - CY, r) for x, y, r in pts])


BODY = [(36, 224, 22), (168, 204, 60), (306, 188, 20), (306, 452, 40), (190, 462, 70), (52, 446, 26)]
THUMB = [(204, 6, 46), (296, 12, 44), (304, 110, 30), (318, 196, 0), (146, 224, 0), (194, 156, 60), (212, 92, 30)]
FINGERS = [(274, 194, 458, 274), (282, 272, 462, 350), (288, 348, 452, 410), (292, 404, 424, 460)]


def _finger(x0, y0, x1, y1):
    r = (y1 - y0) / 2
    return _p([(x0, y0, r), (x1, y0, r), (x1, y1, r), (x0, y1, r)])


def parts():
    return [_p(BODY), _p(THUMB)] + [_finger(*f) for f in FINGERS]


def finger_strips():
    """Reference technique: stacked translucent finger-shaped layers (shrinking from the bottom)
    build a rounded volume on each finger without hard edges."""
    out = []
    for x0, y0, x1, y1 in FINGERS:
        h = y1 - y0
        for k in range(8):
            yb = y0 + h * (0.35 + 0.08 * k)
            r = min(h / 2, (yb - y0) / 2)
            shape = _p([(x0 + 3, y0 + 3, r), (x1 - 3, y0 + 3, r), (x1 - 3, yb, r), (x0 + 3, yb, r)])
            out.append(group([shape, lin_fill(STRIP, (x0 - CX, y0 - CY), (x0 + 8 - CX, y1 - CY), o=12)], nm="strip"))
    return out


def creases():
    return [_finger(*f) for f in FINGERS]


def hand_groups():
    u = parts
    g = lambda x, y: (x - CX, y - CY)
    return (
        [group(creases() + [stroke("#8E96B6", 3.5)], nm="creases")] +
        finger_strips() +
        [
            group(u() + [glow(g(240, 50), 42, "#FFFFFF", 90)], nm="hi_thumb_tip"),
            group(u() + [glow(g(236, 120), 50, "#FFFFFF", 60)], nm="hi_thumb"),
            group(u() + [glow(g(110, 290), 80, "#FFFFFF", 70)], nm="hi_back"),
            group(u() + [glow(g(330, 215), 50, "#7C86A9", 45)], nm="shade_thumb_joint"),
            group(u() + [glow(g(290, 110), 45, "#7C86A9", 30)], nm="shade_thumb_side"),
            group(u() + [glow(g(260, 420), 90, "#747C9E", 35)], nm="shade_bottom"),
            group(u() + [glow(g(60, 420), 60, "#747C9E", 30)], nm="shade_cuff"),
            group(u() + [glow(g(170, 300), 170, "#FFFFFF", 35)], nm="hi_wide"),
            group(u() + [lin_fill(BASE, g(90, 20), g(400, 470))], nm="base"),
            group(u() + [lin_stroke(RIM, g(60, 30), g(430, 330), 14)], nm="rim"),
        ] +
        [group(u() + [lin_stroke(DEPTH, g(30, 0), g(470, 0), 14)], nm=f"depth{n}", p=p)
         for n, p in enumerate([[1.5, 8], [3, 16]])]
    )


def like():
    T = 52
    wrist = (36 - CX, 446 - CY)
    rot = kf((0, 0, SOFT), (18, 0, SOFT), (38, -6, SOFT), (T, 3, SOFT), (64, -1, SOFT), (76, 0, SOFT), (OP, 0))
    base_p = [wrist[0] * 0.94 + 256, wrist[1] * 0.94 + 256]
    pos = kf((0, base_p, SOFT), (18, base_p, SOFT), (38, [base_p[0], base_p[1] - 12], SOFT),
             (T, [base_p[0], base_p[1] + 3], SOFT), (64, base_p, SOFT), (OP, base_p))
    scl = kf((0, [94, 94], SOFT), (38, [93, 95.5], SOFT), (T, [96, 92], SOFT), (66, [94, 94]), (OP, [94, 94]))
    hand = layer(hand_groups(), nm="Like", p=pos, a=wrist, r=rot, s=scl)
    return animation([hand], "like")
