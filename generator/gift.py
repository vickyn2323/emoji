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


# ---------- geometry (drawn on a 480 grid, like the Apple reference) ----------
L, F, R = (8, 93), (140, 168), (470, 105)
B = (262, 12)                                         # back corner of the top face (perspective)
H = 122                                               # lid height
Lb, Fb, Rb = (L[0] + 2, L[1] + H), (F[0] + 2, F[1] + H), (R[0] - 2, R[1] + H)
Bb = (B[0], B[1] + H)
BL, BF, BR = (32, 214), (152, 286), (446, 222)         # body top corners (tucked under the lid)
BLb, BFb, BRb = (35, 362), (155, 442), (441, 362)
TL, TU = (0.42, 0.78), (0.40, 0.62)                    # ribbon bands on the left / right faces


def band(p0, p1, p3, p2, t):
    return [lerp(p0, p1, t[0]), lerp(p0, p1, t[1]), lerp(p3, p2, t[1]), lerp(p3, p2, t[0])]


def body_parts():
    left, right = shape([BL, BF, BFb, BLb], 12), shape([BF, BR, BRb, BFb], 12)
    rl, rr = shape(band(BL, BF, BLb, BFb, TL), 4), shape(band(BF, BR, BFb, BRb, TU), 4)
    return (
        part(rl, SILV, (60, 230), (140, 440), [((95, 270), 40, WHITE, 60), ((120, 300), 70, SILV["shade"], 50)],
             w=2.5, layers=14, nm="rib_bl") +
        part(rr, SILV_R, (270, 250), (350, 440), [((300, 300), 60, SILV["shade"], 60)], w=2.5, layers=14,
             nm="rib_br") +
        part(right, RIGHT, (160, 240), (440, 440),
             [((300, 290), 150, RIGHT["shade"], 70), ((420, 360), 90, BLUE, 25)], dark=DARK, nm="body_r") +
        part(left, LEFT, (40, 220), (150, 440),
             [((90, 260), 110, LEFT["shade"], 60), ((70, 380), 70, BLUE, 40)], dark=DARK, nm="body_l")
    )


def lid_parts():
    top, left, right = shape([L, F, R, B], 14), shape([L, F, Fb, Lb], 12), shape([F, R, Rb, Fb], 12)
    t1 = shape([lerp(L, F, TL[0]), lerp(L, F, TL[1]), lerp(B, R, TL[1]), lerp(B, R, TL[0])], 3)
    t2 = shape([lerp(F, R, TU[0]), lerp(F, R, TU[1]), lerp(L, B, TU[1]), lerp(L, B, TU[0])], 3)
    sl, sr = shape(band(L, F, Lb, Fb, TL), 4), shape(band(F, R, Fb, Rb, TU), 4)

    # bow: two plump loops and a knot
    loop_l = shape([(226, 74, 8), (192, 26, 26), (132, 4, 30), (92, 30, 26), (96, 92, 30), (150, 128, 26), (222, 112, 12)])
    loop_r = shape([(262, 74, 8), (296, 24, 26), (356, 6, 30), (390, 34, 26), (384, 98, 30), (326, 128, 26), (266, 112, 12)])
    knot = shape([(208, 58, 22), (272, 56, 22), (278, 114, 22), (212, 118, 22)])
    bow = (
        part(knot, SILV, (205, 50), (285, 122), [((228, 66), 26, WHITE, 90), ((270, 118), 34, SILV["shade"], 55)],
             w=2.5, dark=SILV_DARK, layers=16, depth=0.45, nm="knot") +
        part(loop_r, SILV, (270, 10), (375, 130),
             [((350, 30), 34, WHITE, 70), ((302, 76), 44, SILV["shade"], 55),
              ((370, 110), 40, SILV["shade"], 50)],
             w=3, dark=SILV_DARK, layers=22, depth=0.3, nm="loop_r") +
        part(loop_l, SILV, (100, 5), (230, 130),
             [((128, 30), 38, WHITE, 85), ((190, 74), 46, SILV["shade"], 50),
              ((150, 120), 40, SILV["shade"], 45)],
             w=3, dark=SILV_DARK, layers=22, depth=0.3, nm="loop_l")
    )
    wob = kf((0, 0, "hold"), (48, 0, SOFT), (58, 6, SOFT), (70, -4.5, SOFT), (82, 2.5, SOFT), (94, -1, SOFT),
             (106, 0, SOFT), (OP, 0))
    bow_g = group(bow, nm="bow", a=(244, 118), p=(244, 118), r=wob)

    return (
        [bow_g] +
        part(t2, SILV, (210, 30), (330, 170), [((250, 150), 60, WHITE, 50)], w=2.5, layers=14, nm="rib_t2") +
        part(t1, SILV, (100, 60), (330, 200), [((110, 130), 50, WHITE, 60)], w=2.5, layers=14, nm="rib_t1") +
        part(sl, SILV, (60, 110), (140, 290), [((96, 140), 34, WHITE, 70)], w=2.5, layers=14, nm="rib_sl") +
        part(sr, SILV_R, (260, 140), (350, 290), [((290, 160), 40, WHITE, 40)], w=2.5, layers=14, nm="rib_sr") +
        part(top, TOP, (60, 30), (400, 170),
             [((140, 120), 90, WHITE, 55), ((420, 110), 70, WHITE, 30), ((250, 160), 140, TOP["shade"], 25)],
             layers=16, nm="lid_top") +
        part(right, RIGHT, (160, 120), (460, 290),
             [((190, 180), 80, "#9E96FF", 45), ((430, 280), 110, RIGHT["shade"], 55)], dark=DARK, nm="lid_r") +
        part(left, LEFT, (20, 100), (150, 290),
             [((40, 120), 70, WHITE, 45), ((120, 280), 70, LEFT["shade"], 45)], dark=DARK, nm="lid_l")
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

    anchor, base, k = [240, 442], [256, 486], 98
    pos = kf((0, base, "hold"), (4, base, SOFT), (14, base, SOFT), (30, [base[0], base[1] - 22], SOFT),
             (44, base, SOFT), (OP, base))
    scl = kf((0, [k, k], "hold"), (4, [k, k], SOFT), (14, [k * 1.05, k * 0.93], SOFT),
             (30, [k * 0.97, k * 1.04], SOFT), (44, [k * 1.04, k * 0.95], SOFT), (58, [k * 0.99, k * 1.01], SOFT),
             (70, [k, k], SOFT), (OP, [k, k]))
    return animation([layer(shapes, nm="Gift", p=pos, a=anchor, s=scl)], "gift")
