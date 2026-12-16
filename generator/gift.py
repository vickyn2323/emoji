"""🎁 Gift — shapes of the Apple gift emoji (cube box in 3/4 view: lid with top face and two side faces,
body below, ribbon wrapping each face and crossing on top, big two-loop bow with a knot), in our colours:
violet-blue enamel box, silver porcelain ribbon. Built with the reference thumb.tgs layering per part:
soft glows, stacked translucent pillow layers for smooth volume, base gradient, light rim, dark rim.
Animation: crouch, hop, the lid pops letting a soft light out, lands, the bow wobbles, a shine glides."""
from bolt2 import FADE, _rgb, glow, lin_fill, lin_stroke
from lottie import OP, P, animation, fill, group, kf, layer, rounded_poly

SOFT = (0.42, 0, 0.58, 1)

# box: violet-blue enamel — one palette per face orientation
TOP = dict(base=[(0, "#E6E0FF"), (0.25, "#D4CCFF"), (0.5, "#C0B6FF"), (0.75, "#C6BDFF"), (1, "#B2A8FF")],
           rim=[(0, "#FFFFFF"), (0.4, "#E1DCFF"), (1, "#8A80E8")], vol="#E4DFFF", shade="#3B3496")
LEFT = dict(base=[(0, "#A497FF"), (0.3, "#8F86FF"), (0.6, "#6F69EE"), (1, "#4A44C4")],
            rim=[(0, "#F2EFFF"), (0.4, "#BDB4FF"), (1, "#5149C0")], vol="#CFC8FF", shade="#221C6A")
RIGHT = dict(base=[(0, "#5E56D8"), (0.3, "#4C44C0"), (0.6, "#3A33A0"), (1, "#241F6E")],
             rim=[(0, "#C8C0FF"), (0.5, "#7068DC"), (1, "#2B2470")], vol="#A69CFF", shade="#140F45")
DARK = [(0, "#2F2A6E"), (0.33, "#1C1748"), (0.67, "#120F33"), (1, "#2B2563")]
# ribbon: silver porcelain (reference thumb palette)
SILV = dict(base=[(0, "#BEC8E2"), (0.2, "#EDF2FF"), (0.4, "#D9DFF3"), (0.6, "#B0B8D3"), (0.8, "#818BAA"), (1, "#555F7D")],
            rim=[(0, "#FFFFFF"), (0.33, "#E3EBFF"), (0.67, "#949CB9"), (1, "#505975")], vol="#FFFFFF", shade="#4A5474")
SILV_R = dict(SILV, base=[(0, "#AEB7D2"), (0.3, "#C9D0E8"), (0.6, "#98A0BE"), (1, "#5C6584")], vol="#F2F5FF")
UNDER = dict(base=[(0, "#8C94B2"), (0.5, "#636B8C"), (1, "#3E4562")],
             rim=[(0, "#C5CCE4"), (0.5, "#7C84A2"), (1, "#3A4058")], vol="#A9B0CC", shade="#2A3048")
SILV_DARK = [(0, "#707892"), (0.33, "#3E4458"), (0.67, "#252938"), (1, "#51596E")]
WHITE, BLUE = "#FFFFFF", "#7FB0FF"


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def add(a, b, c=(0, 0), s=1):
    return (a[0] + (b[0] - c[0]) * s, a[1] + (b[1] - c[1]) * s)


def shape(pts, r=8):
    """Rounded polygon factory; shape(d) shrinks it toward its centre (for the pillow layers)."""
    pts = [p if len(p) == 3 else (p[0], p[1], r) for p in pts]
    cx = sum(p[0] for p in pts) / len(pts); cy = sum(p[1] for p in pts) / len(pts)
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    size = min(max(xs) - min(xs), max(ys) - min(ys))

    def f(d=0):
        k = 1 - 2 * d / size
        return rounded_poly([(cx + (x - cx) * k, cy + (y - cy) * k, max(rr * k, 1.5)) for x, y, rr in pts])
    f.size, f.c = size, (cx, cy)
    return f


def part(sh, pal, g0, g1, glows=(), w=3.5, dark=None, off=(2, 3), nm="part", layers=14, depth=0.4):
    out = [group([sh(), glow(c, rad, col, o)], nm=nm + "_glow") for c, rad, col, o in glows]
    step = sh.size * depth / layers
    for k in range(1, layers + 1):
        out.append(group([sh(step * k), fill(pal["vol"], 80 / layers)], nm=nm + "_vol",
                         p=(-3 * k / layers, -4 * k / layers)))
    out.append(group([sh(), lin_fill(pal["base"], g0, g1)], nm=nm + "_base"))
    out.append(group([sh(), lin_stroke(pal["rim"], g0, g1, w)], nm=nm + "_rim", p=(0, 0.6)))
    if dark:
        out.append(group([sh(), lin_stroke(dark, (g0[0], g1[1]), g1, w + 1.5)], nm=nm + "_dark", p=off))
    return out


# ---------- geometry (measured on the Apple reference, 480 grid) ----------
L, F, R, B = (5, 95), (212, 197), (472, 108), (282, 10)   # lid top face: left, front, right, back
H = 93                                                      # lid height (~half of the body)
Lb, Fb, Rb = (L[0] + 3, L[1] + H), (F[0] + 2, F[1] + H), (R[0] - 2, R[1] + H)
Bb = (B[0], B[1] + H)
BL, BF, BR = (22, 192), (215, 290), (466, 202)             # body top corners (tucked under the lid)
BLb, BFb, BRb = (35, 352), (220, 468), (462, 360)
TL, TU = (0.35, 0.63), (0.40, 0.67)                         # ribbon bands on the left / right faces


def band(p0, p1, p3, p2, t):
    return [lerp(p0, p1, t[0]), lerp(p0, p1, t[1]), lerp(p3, p2, t[1]), lerp(p3, p2, t[0])]


def bbox(pts):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return (min(xs), min(ys)), (max(xs), max(ys))


def face(pts, pal, glows, r=12, **kw):
    g0, g1 = bbox(pts)
    return part(shape(pts, r), pal, g0, g1, glows, **kw)


def body_parts():
    rl, rr = band(BL, BF, BLb, BFb, TL), band(BF, BR, BFb, BRb, TU)
    return (
        face(rl, SILV, [((80, 230), 40, WHITE, 55), ((110, 230), 70, SILV["shade"], 55)], r=4, w=2.5, layers=14,
             nm="rib_bl") +
        face(rr, SILV_R, [((340, 270), 70, SILV["shade"], 60)], r=4, w=2.5, layers=14, nm="rib_br") +
        face([BF, BR, BRb, BFb], RIGHT, [((330, 260), 160, RIGHT["shade"], 70), ((440, 360), 90, BLUE, 25)],
             dark=DARK, nm="body_r") +
        face([BL, BF, BFb, BLb], LEFT, [((120, 240), 120, LEFT["shade"], 65), ((60, 360), 80, BLUE, 40)],
             dark=DARK, nm="body_l")
    )


def lid_parts():
    t1 = [lerp(L, F, TL[0]), lerp(L, F, TL[1]), lerp(B, R, TL[1]), lerp(B, R, TL[0])]
    t2 = [lerp(F, R, TU[0]), lerp(F, R, TU[1]), lerp(L, B, TU[1]), lerp(L, B, TU[0])]
    sl, sr = band(L, F, Lb, Fb, TL), band(F, R, Fb, Rb, TU)

    # bow (Apple shape): two flared wings pinched at the knot, the dark inside of each loop showing
    # under the wing, and a rounded knot on top
    wing_l = shape([(204, 50, 6), (150, 8, 22), (110, 8, 18), (98, 66, 26), (104, 120, 22), (150, 116, 30),
                    (200, 102, 8)])
    wing_r = shape([(256, 52, 6), (300, 8, 22), (346, 6, 20), (362, 64, 26), (354, 124, 22), (300, 112, 30),
                    (256, 100, 8)])
    under_l = shape([(104, 112, 6), (150, 112, 20), (202, 98, 6), (204, 112, 6), (150, 132, 18), (108, 130, 8)])
    under_r = shape([(254, 96, 6), (300, 108, 20), (352, 116, 8), (350, 136, 8), (296, 134, 18), (252, 112, 6)])
    knot = shape([(198, 48, 28), (262, 46, 28), (266, 118, 30), (200, 120, 30)])
    bow = (
        part(knot, SILV, (198, 46), (266, 120), [((216, 62), 26, WHITE, 90), ((258, 114), 32, SILV["shade"], 55)],
             w=2.5, dark=SILV_DARK, layers=16, depth=0.4, nm="knot") +
        part(wing_r, SILV, (256, 7), (356, 122),
             [((326, 26), 40, WHITE, 70), ((262, 76), 46, SILV["shade"], 60), ((340, 112), 34, SILV["shade"], 40)],
             w=3, dark=SILV_DARK, layers=14, depth=0.18, nm="wing_r") +
        part(wing_l, SILV, (103, 4), (204, 118),
             [((132, 26), 44, WHITE, 85), ((200, 76), 44, SILV["shade"], 55), ((118, 108), 30, SILV["shade"], 35)],
             w=3, dark=SILV_DARK, layers=14, depth=0.18, nm="wing_l") +
        part(under_r, UNDER, (252, 96), (352, 136), [((270, 104), 40, "#2A3048", 50)], w=2,
             dark=SILV_DARK, layers=6, depth=0.2, nm="under_r") +
        part(under_l, UNDER, (104, 98), (204, 132), [((196, 106), 40, "#2A3048", 50)], w=2,
             dark=SILV_DARK, layers=6, depth=0.2, nm="under_l")
    )
    wob = kf((0, 0, "hold"), (48, 0, SOFT), (58, 6, SOFT), (70, -4.5, SOFT), (82, 2.5, SOFT), (94, -1, SOFT),
             (106, 0, SOFT), (OP, 0))
    bow_g = group(bow, nm="bow", a=(230, 116), p=(230, 120), s=(110, 110), r=wob)

    return (
        [bow_g] +
        face(t2, SILV, [((250, 170), 60, WHITE, 45)], r=3, w=2.5, layers=14, nm="rib_t2") +
        face(t1, SILV, [((80, 120), 50, WHITE, 60)], r=3, w=2.5, layers=14, nm="rib_t1") +
        face(sl, SILV, [((80, 130), 34, WHITE, 70)], r=4, w=2.5, layers=14, nm="rib_sl") +
        face(sr, SILV_R, [((320, 170), 40, WHITE, 35)], r=4, w=2.5, layers=14, nm="rib_sr") +
        face([L, F, R, B], TOP, [((110, 100), 90, WHITE, 55), ((420, 110), 70, WHITE, 30),
                                 ((260, 150), 140, TOP["shade"], 20)], r=14, layers=16, nm="lid_top") +
        face([F, R, Rb, Fb], RIGHT, [((230, 210), 70, "#9E96FF", 45), ((450, 200), 90, RIGHT["shade"], 50)],
             dark=DARK, nm="lid_r") +
        face([L, F, Fb, Lb], LEFT, [((30, 110), 70, WHITE, 45), ((200, 270), 70, LEFT["shade"], 45)],
             dark=DARK, nm="lid_l")
    )


def inner_light():
    """Soft light leaking from the gap under the lid while it is up."""
    c = _rgb("#E2DDFF")
    cx, cy = (Lb[0] + Rb[0]) / 2, (Fb[1] + B[1] + H) / 2
    g = {"ty": "gf", "o": P(100), "r": 1, "t": 2, "s": P([cx, cy]), "e": P([cx + 230, cy]), "h": P(0), "a": P(0),
         "g": {"p": 2, "k": P([0] + c + [1] + c + FADE)}}
    op = kf((0, 0, "hold"), (14, 0, SOFT), (34, 85, SOFT), (50, 0, "hold"), (OP, 0))
    plane = shape([add(Lb, (-14, -6)), add(Fb, (0, 4)), add(Rb, (14, -6)), add(Bb, (0, -40))], 30)
    return group([plane(), g], nm="inner_light", o=op)


def shine(faces, t0=112, dur=54, peak=55, radius=80):
    a, b = (-40, 60), (480, 460)
    pos = kf((0, list(a), "hold"), (t0, list(a), SOFT), (t0 + dur, list(b), "hold"), (OP, list(a)))
    end = kf((0, [a[0] + radius, a[1]], "hold"), (t0, [a[0] + radius, a[1]], SOFT),
             (t0 + dur, [b[0] + radius, b[1]], "hold"), (OP, [a[0] + radius, a[1]]))
    op = kf((0, 0, "hold"), (t0, 0, SOFT), (t0 + dur * 0.4, peak, SOFT), (t0 + dur, 0, "hold"), (OP, 0))
    g = {"ty": "gf", "o": op, "r": 1, "t": 2, "s": pos, "e": end, "h": P(0), "a": P(0),
         "g": {"p": 2, "k": P([0, 1, 1, 1, 1, 1, 1, 1] + FADE)}}
    return [group([shape(f, 12)(), g], nm="shine") for f in faces]


def gift():
    pivot = list(Fb)
    lid_p = kf((0, pivot, "hold"), (14, pivot, SOFT), (34, [pivot[0] - 4, pivot[1] - 30], SOFT),
               (48, [pivot[0], pivot[1] + 2], SOFT), (58, [pivot[0], pivot[1] - 1], SOFT), (68, pivot, SOFT), (OP, pivot))
    lid_r = kf((0, 0, "hold"), (14, 0, SOFT), (34, -5, SOFT), (48, 1.2, SOFT), (60, 0, SOFT), (OP, 0))
    lid_g = group(shine([[L, F, R, B]]) + lid_parts(), nm="lid_all", a=pivot, p=lid_p, r=lid_r)

    shapes = [lid_g, inner_light()] + shine([[BL, BF, BFb, BLb], [BF, BR, BRb, BFb]]) + body_parts()

    anchor, base, k = [238, 468], [256, 496], 94
    pos = kf((0, base, "hold"), (4, base, SOFT), (14, base, SOFT), (30, [base[0], base[1] - 22], SOFT),
             (44, base, SOFT), (OP, base))
    scl = kf((0, [k, k], "hold"), (4, [k, k], SOFT), (14, [k * 1.05, k * 0.93], SOFT),
             (30, [k * 0.97, k * 1.04], SOFT), (44, [k * 1.04, k * 0.95], SOFT), (58, [k * 0.99, k * 1.01], SOFT),
             (70, [k, k], SOFT), (OP, [k, k]))
    return animation([layer(shapes, nm="Gift", p=pos, a=anchor, s=scl)], "gift")
