"""⚡ Lightning custom emoji in the Secret Terminal emoji style:
flat logo gradients -> purple neon outline -> outline collapses and redraws -> fills back."""
from lottie import BACK, EASE, IN, OP, OUT, animation, gfill, group, kf, layer, path, rounded_poly, stroke
from stickers import streak

NEON = "#9A5BF0"   # sampled from the existing SecretTerminal emoji

# Bolt = two blocks split horizontally, like the logo: a slanted dark bar on top, a light wedge below.
SPLIT = 244
UPPER = [(250, 30, 20), (395, 30, 20), (298, 236, 10), (146, 236, 10)]
LOWER = [(218, 252, 10), (412, 252, 12), (190, 484, 16)]

# same gradients as the logo: dark top bar / light middle block
UPPER_GRAD = ([(0, "#8E93AD"), (1, "#30333A")], (146, 0), (395, 0))
LOWER_GRAD = ([(0, "#D0D3E7"), (1, "#8A8EAB")], (0, 252), (0, 484))


def _piece(pts, grad, shift):
    cx = sum(p[0] for p in pts) / len(pts); cy = sum(p[1] for p in pts) / len(pts)
    local = [(x - cx, y - cy, r) for x, y, r in pts]
    stops, s, e = grad
    gs, ge = (s[0] - cx, s[1] - cy), (e[0] - cx, e[1] - cy)

    fill_o = kf((0, 100), (50, 100), (62, 0, "hold"), (116, 0), (132, 100), (OP, 100))
    line_o = kf((0, 0), (48, 0), (58, 100), (122, 100), (136, 0), (OP, 0))
    trim = {"ty": "tm", "m": 1, "o": kf((0, 0), (62, 0), (84, 120, "hold"), (90, 0), (OP, 0)),
            "s": kf((0, 0), (62, 0), (84, 50, "hold"), (90, 0, "hold"), (OP, 0)),
            "e": kf((0, 100), (62, 100), (84, 50, "hold"), (90, 0), (114, 100), (OP, 100))}

    solid = group([rounded_poly(local), stroke("#E4E7F7", 4, o=22), gfill(stops, gs, ge)], nm="fill", o=fill_o)
    neon = group([rounded_poly(local), trim, stroke(NEON, 9), stroke(NEON, 24, o=28)], nm="neon", o=line_o)
    p = kf((0, [cx, cy]), (58, [cx, cy]), (76, [cx + shift[0], cy + shift[1]]),
           (110, [cx + shift[0], cy + shift[1]], BACK), (128, [cx, cy]), (OP, [cx, cy]))
    return group([neon, solid], nm="piece", p=p)


def _sparks():
    sparks = []
    for n, (pts, t0) in enumerate([([(430, 120), (480, 96)], 92), ([(440, 170), (492, 176)], 100),
                                   ([(85, 330), (32, 352)], 96), ([(98, 385), (46, 404)], 104),
                                   ([(470, 60), (500, 30)], 140), ([(60, 430), (30, 460)], 144)]):
        sparks.append(group([path([list(p) for p in pts], closed=False),
                             streak([t0], draw=10, lag=8), stroke(NEON, 10)], nm=f"spark{n}"))
    return sparks


def bolt():
    pop = kf((0, [100, 100]), (130, [100, 100], OUT), (140, [107, 107]), (156, [100, 100]), (OP, [100, 100]))
    body = layer([_piece(UPPER, UPPER_GRAD, (12, -12)), _piece(LOWER, LOWER_GRAD, (-12, 12))],
                 nm="bolt", p=(233, 256), a=(256, 256), s=pop)
    return animation([layer(_sparks(), nm="sparks", p=(0, 0)), body], "bolt")
