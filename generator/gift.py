"""🎁 Gift — classic gift-box emoji (box, overhanging lid, ribbon cross, two-loop bow) drawn with the
reference thumb.tgs technique per part: 6-stop porcelain base gradient, light gradient rim under the base,
dark graphite rim shifted down for thickness, soft radial glows clipped by each part.
Ribbon in the brand purple. Animation: the box crouches, hops, the lid pops up a little letting a soft
purple light out of the gap, lands back, the bow wobbles, then a white shine glides over the box."""
from bolt2 import FADE, _rgb, glow, lin_fill, lin_stroke
from lottie import OP, P, animation, ellipse, group, kf, layer, rounded_poly

SOFT = (0.42, 0, 0.58, 1)

PORC = [(0, "#BEC8E2"), (0.2, "#EDF2FF"), (0.4, "#D9DFF3"), (0.6, "#B0B8D3"), (0.8, "#818BAA"), (1, "#555F7D")]
PORC_RIM = [(0, "#FFFFFF"), (0.33, "#E3EBFF"), (0.67, "#949CB9"), (1, "#505975")]
PORC_DARK = [(0, "#707892"), (0.33, "#3E4458"), (0.67, "#252938"), (1, "#51596E")]
RIB = [(0, "#C9B0FF"), (0.2, "#E6DAFF"), (0.4, "#BFA0FF"), (0.6, "#9A6CF2"), (0.8, "#7444CC"), (1, "#4B2A8A")]
RIB_RIM = [(0, "#FFFFFF"), (0.33, "#EADFFF"), (0.67, "#9F7FDB"), (1, "#4F3388")]
RIB_DARK = [(0, "#4A2F7E"), (0.33, "#2E1B52"), (0.67, "#1E1238"), (1, "#46306F")]

WHITE, SHADE, RSHADE = "#FFFFFF", "#505C7B", "#3A1F72"


def box(x0, y0, x1, y1, r):
    return rounded_poly([(x0, y0, r), (x1, y0, r), (x1, y1, r), (x0, y1, r)])


def part(shape, base, rim, dark, g0, g1, glows, w=(4.5, 5.5), off=(3, 4.5), nm="part"):
    """Reference layering, top first: glows, base fill, light rim (under base), dark rim shifted."""
    out = [group([shape(), glow(c, rad, col, o)], nm=nm + "_glow") for c, rad, col, o in glows]
    out.append(group([shape(), lin_fill(base, g0, g1)], nm=nm + "_base"))
    out.append(group([shape(), lin_stroke(rim, g0, (g1[0], g1[1]), w[0])], nm=nm + "_rim", p=(0, 0.8)))
    out.append(group([shape(), lin_stroke(dark, (g0[0], g1[1]), (g1[0], g1[1]), w[1])], nm=nm + "_dark", p=off))
    return out


# --- geometry (absolute 512 coords) ---
BODY = lambda: box(116, 262, 396, 446, 30)
LID = lambda: box(96, 200, 416, 274, 24)
RIB_BODY = lambda: box(228, 274, 284, 446, 6)
RIB_LID = lambda: box(224, 200, 288, 274, 6)
LOOP_L = lambda: rounded_poly([(252, 194, 6), (206, 104, 40), (122, 114, 46), (146, 198, 30)])
LOOP_R = lambda: rounded_poly([(512 - x, y, r) for x, y, r in
                               reversed([(252, 194, 6), (206, 104, 40), (122, 114, 46), (146, 198, 30)])])
KNOT = lambda: box(230, 168, 282, 210, 18)


def body_parts():
    rib = part(RIB_BODY, RIB, RIB_RIM, RIB_DARK, (228, 274), (288, 446),
               [((240, 300), 40, WHITE, 70), ((280, 430), 50, RSHADE, 55)],
               w=(2.5, 3.5), off=(2, 3), nm="rib_body")
    body = part(BODY, PORC, PORC_RIM, PORC_DARK, (140, 262), (380, 446),
                [((160, 300), 90, WHITE, 80), ((370, 420), 110, SHADE, 60),
                 ((256, 276), 150, SHADE, 45), ((140, 440), 70, SHADE, 40)], nm="body")
    return rib + body


def lid_parts():
    bow = (part(KNOT, RIB, RIB_RIM, RIB_DARK, (230, 168), (282, 210),
                [((246, 178), 24, WHITE, 85), ((274, 206), 30, RSHADE, 55)], w=(2.5, 3.5), off=(2, 3), nm="knot") +
           part(LOOP_L, RIB, RIB_RIM, RIB_DARK, (150, 100), (240, 200),
                [((170, 128), 40, WHITE, 80), ((205, 170), 46, RSHADE, 60)], nm="loop_l") +
           part(LOOP_R, RIB, RIB_RIM, RIB_DARK, (290, 100), (380, 200),
                [((330, 124), 36, WHITE, 70), ((310, 172), 46, RSHADE, 65), ((380, 180), 40, RSHADE, 45)],
                nm="loop_r"))
    wob = kf((0, 0, "hold"), (48, 0, SOFT), (58, 7, SOFT), (70, -5, SOFT), (82, 3, SOFT), (94, -1.2, SOFT),
             (106, 0, SOFT), (OP, 0))
    bow_g = group(bow, nm="bow", a=(256, 206), p=(256, 206), r=wob)
    rib = part(RIB_LID, RIB, RIB_RIM, RIB_DARK, (224, 200), (288, 274),
               [((238, 214), 30, WHITE, 75), ((280, 268), 36, RSHADE, 50)],
               w=(2.5, 3.5), off=(2, 3), nm="rib_lid")
    lid = part(LID, PORC, PORC_RIM, PORC_DARK, (120, 200), (392, 274),
               [((150, 214), 70, WHITE, 85), ((390, 268), 80, SHADE, 55), ((330, 210), 60, WHITE, 40)], nm="lid")
    return [bow_g] + rib + lid


def inner_light():
    """Soft purple light that leaks out of the gap while the lid is up."""
    c = _rgb("#B48CFF")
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
