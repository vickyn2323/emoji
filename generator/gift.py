"""🎁 Gift — classic gift-box emoji (box, overhanging lid, ribbon cross, two-loop bow) drawn with the
reference thumb.tgs technique per part: 6-stop porcelain base gradient, light gradient rim under the base,
dark graphite rim shifted down for thickness, soft radial glows clipped by each part.
Violet-blue box, silver ribbon; stacked translucent pillow layers for a smooth volume. Animation: the box crouches, hops, the lid pops up a little letting a soft
purple light out of the gap, lands back, the bow wobbles, then a white shine glides over the box."""
from bolt2 import FADE, _rgb, glow, lin_fill, lin_stroke
from lottie import OP, P, animation, ellipse, fill, group, kf, layer, rounded_poly

SOFT = (0.42, 0, 0.58, 1)

# box: violet-blue enamel
BOX = dict(base=[(0, "#B6A6FF"), (0.2, "#9C8FFF"), (0.4, "#7B74F2"), (0.6, "#5D55D8"), (0.8, "#4239AE"), (1, "#2A2378")],
           rim=[(0, "#EDE9FF"), (0.33, "#B3A9FF"), (0.67, "#5B50C8"), (1, "#2B2372")],
           dark=[(0, "#2F2A6E"), (0.33, "#1C1748"), (0.67, "#120F33"), (1, "#2B2563")],
           vol="#CFC8FF", shade="#1A1550")
# ribbon: silver porcelain (reference thumb palette)
SILV = dict(base=[(0, "#BEC8E2"), (0.2, "#EDF2FF"), (0.4, "#D9DFF3"), (0.6, "#B0B8D3"), (0.8, "#818BAA"), (1, "#555F7D")],
            rim=[(0, "#FFFFFF"), (0.33, "#E3EBFF"), (0.67, "#949CB9"), (1, "#505975")],
            dark=[(0, "#707892"), (0.33, "#3E4458"), (0.67, "#252938"), (1, "#51596E")],
            vol="#FFFFFF", shade="#4A5474")
WHITE, BLUE = "#FFFFFF", "#7FB0FF"


def box(x0, y0, x1, y1, r):
    def f(d=0):
        return rounded_poly([(x0 + d, y0 + d, max(r - d * 0.5, 3)), (x1 - d, y0 + d, max(r - d * 0.5, 3)),
                             (x1 - d, y1 - d, max(r - d * 0.5, 3)), (x0 + d, y1 - d, max(r - d * 0.5, 3))])
    f.size = min(x1 - x0, y1 - y0)
    return f


def blob(pts):
    cx = sum(p[0] for p in pts) / len(pts); cy = sum(p[1] for p in pts) / len(pts)
    size = min(max(p[0] for p in pts) - min(p[0] for p in pts), max(p[1] for p in pts) - min(p[1] for p in pts))

    def f(d=0):
        k = 1 - 2 * d / size
        return rounded_poly([(cx + (x - cx) * k, cy + (y - cy) * k, max(r * k, 2)) for x, y, r in pts])
    f.size = size
    return f


def part(shape, pal, g0, g1, glows, w=(4.5, 5.5), off=(3, 4.5), nm="part", layers=22):
    """Top first: soft glows, stacked translucent pillow layers (smooth volume), base gradient,
    light rim under the base, dark graphite rim shifted for thickness."""
    out = [group([shape(), glow(c, rad, col, o)], nm=nm + "_glow") for c, rad, col, o in glows]
    step = shape.size * 0.42 / layers
    for k in range(1, layers + 1):
        out.append(group([shape(step * k), fill(pal["vol"], 90 / layers)], nm=nm + "_vol",
                               p=(-5 * k / layers, -7 * k / layers)))
    out.append(group([shape(), glow(((g0[0] + g1[0]) / 2, g1[1] + 10), (g1[0] - g0[0]) * 0.7, pal["shade"], 55)],
                     nm=nm + "_ao"))
    out.append(group([shape(), lin_fill(pal["base"], g0, g1)], nm=nm + "_base"))
    out.append(group([shape(), lin_stroke(pal["rim"], g0, g1, w[0])], nm=nm + "_rim", p=(0, 0.8)))
    out.append(group([shape(), lin_stroke(pal["dark"], (g0[0], g1[1]), g1, w[1])], nm=nm + "_dark", p=off))
    return out


# --- geometry (absolute 512 coords) ---
BODY = box(116, 262, 396, 446, 30)
LID = box(96, 200, 416, 274, 24)
RIB_BODY = box(228, 274, 284, 446, 6)
RIB_LID = box(224, 200, 288, 274, 6)
_L = [(252, 194, 6), (206, 104, 40), (122, 114, 46), (146, 198, 30)]
LOOP_L = blob(_L)
LOOP_R = blob([(512 - x, y, r) for x, y, r in reversed(_L)])
KNOT = box(230, 168, 282, 210, 18)


def body_parts():
    rib = part(RIB_BODY, SILV, (228, 274), (288, 446),
               [((244, 300), 36, WHITE, 75), ((240, 380), 30, WHITE, 35)],
               w=(2.5, 3.5), off=(2, 3), nm="rib_body", layers=12)
    body = part(BODY, BOX, (140, 262), (380, 446),
                [((170, 312), 80, WHITE, 45), ((150, 300), 40, WHITE, 55),
                 ((256, 268), 190, BOX["shade"], 70),          # lid's shadow on the box
                 ((380, 430), 110, BOX["shade"], 55),
                 ((180, 452), 110, BLUE, 40)], nm="body")      # blue bounce light at the bottom
    return rib + body


def lid_parts():
    bow = (part(KNOT, SILV, (230, 168), (282, 210),
                [((246, 178), 20, WHITE, 90)], w=(2.5, 3.5), off=(2, 3), nm="knot", layers=12) +
           part(LOOP_L, SILV, (150, 100), (240, 200),
                [((168, 124), 34, WHITE, 85), ((214, 176), 40, SILV["shade"], 60)], nm="loop_l") +
           part(LOOP_R, SILV, (290, 100), (380, 200),
                [((334, 122), 30, WHITE, 75), ((300, 176), 44, SILV["shade"], 65)], nm="loop_r"))
    wob = kf((0, 0, "hold"), (48, 0, SOFT), (58, 7, SOFT), (70, -5, SOFT), (82, 3, SOFT), (94, -1.2, SOFT),
             (106, 0, SOFT), (OP, 0))
    bow_g = group(bow, nm="bow", a=(256, 206), p=(256, 206), r=wob)
    rib = part(RIB_LID, SILV, (224, 200), (288, 274),
               [((240, 212), 28, WHITE, 80)], w=(2.5, 3.5), off=(2, 3), nm="rib_lid", layers=12)
    lid = part(LID, BOX, (120, 200), (392, 274),
               [((150, 212), 60, WHITE, 60), ((256, 206), 150, WHITE, 22),
                ((380, 210), 50, WHITE, 30), ((400, 270), 70, BOX["shade"], 50)], nm="lid")
    return [bow_g] + rib + lid


def inner_light():
    """Soft purple light that leaks out of the gap while the lid is up."""
    c = _rgb("#DCD6FF")
    g = {"ty": "gf", "o": P(100), "r": 1, "t": 2, "s": P([0, 0]), "e": P([150, 0]), "h": P(0), "a": P(0),
         "g": {"p": 2, "k": P([0] + c + [1] + c + FADE)}}
    op = kf((0, 0, "hold"), (14, 0, SOFT), (34, 80, SOFT), (50, 0, "hold"), (OP, 0))
    return group([ellipse(300, 90), g], nm="inner_light", p=(256, 266), s=(100, 100), o=op)


def shine(t0=112, dur=50, peak=60, radius=70):
    a, b = (60, 200), (430, 470)
    pos = kf((0, list(a), "hold"), (t0, list(a), SOFT), (t0 + dur, list(b), "hold"), (OP, list(a)))
    end = kf((0, [a[0] + radius, a[1]], "hold"), (t0, [a[0] + radius, a[1]], SOFT),
             (t0 + dur, [b[0] + radius, b[1]], "hold"), (OP, [a[0] + radius, a[1]]))
    op = kf((0, 0, "hold"), (t0, 0, SOFT), (t0 + dur * 0.4, peak, SOFT), (t0 + dur, 0, "hold"), (OP, 0))
    g = {"ty": "gf", "o": op, "r": 1, "t": 2, "s": pos, "e": end, "h": P(0), "a": P(0),
         "g": {"p": 2, "k": P([0, 1, 1, 1, 1, 1, 1, 1] + FADE)}}
    return [group([BODY(), g], nm="shine_body"), group([LID(), g], nm="shine_lid")]


def gift():
    # lid pops relative to the box
    lid_p = kf((0, [256, 274], "hold"), (14, [256, 274], SOFT), (34, [252, 244], SOFT),
               (48, [256, 276], SOFT), (58, [256, 273], SOFT), (68, [256, 274], SOFT), (OP, [256, 274]))
    lid_r = kf((0, 0, "hold"), (14, 0, SOFT), (34, -6, SOFT), (48, 1.5, SOFT), (60, 0, SOFT), (OP, 0))
    lid_g = group(shine()[1:] + lid_parts(), nm="lid_all", a=(256, 274), p=lid_p, r=lid_r)

    shapes = [lid_g, inner_light(), shine()[0]] + body_parts()

    base = [256, 474]                    # whole gift squashes/hops from the bottom centre
    k = 112
    pos = kf((0, base, "hold"), (4, base, SOFT), (14, base, SOFT), (30, [base[0], base[1] - 22], SOFT),
             (44, base, SOFT), (OP, base))
    scl = kf((0, [k, k], "hold"), (4, [k, k], SOFT), (14, [k * 1.05, k * 0.93], SOFT),
             (30, [k * 0.97, k * 1.04], SOFT), (44, [k * 1.04, k * 0.95], SOFT), (58, [k * 0.99, k * 1.01], SOFT),
             (70, [k, k], SOFT), (OP, [k, k]))
    return animation([layer(shapes, nm="Gift", p=pos, a=[256, 446], s=scl)], "gift")
