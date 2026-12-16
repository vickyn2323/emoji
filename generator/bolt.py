"""⚡ Lightning custom emoji in the Secret Terminal emoji style:
flat logo gradients -> purple neon outline -> outline collapses and redraws -> fills back."""
from lottie import BACK, OP, OUT, animation, fill, gfill, group, gstroke, kf, layer, rounded_poly, stroke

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

    # --- 3D look: extruded side (stacked copies going down-right), bevel rim, glossy face
    depth = 7
    extrude = []
    for i in range(depth, 0, -1):
        off = kf((0, [i * 3, i * 3]), (52, [i * 3, i * 3]), (62, [0, 0], "hold"), (120, [0, 0]),
                 (140, [i * 3, i * 3]), (OP, [i * 3, i * 3]))
        k = (i - 1) / (depth - 1)  # 0 = next to the face, 1 = back
        c0 = [int(0x6A + (0x2E - 0x6A) * k), int(0x6E + (0x30 - 0x6E) * k), int(0x84 + (0x3A - 0x84) * k)]
        c1 = [max(0, v - 0x22) for v in c0]
        extrude.append(group([rounded_poly(local),
                              gfill([(0, "#%02X%02X%02X" % tuple(c0)), (1, "#%02X%02X%02X" % tuple(c1))],
                                    (-150, -150), (150, 150))], nm=f"side{i}", p=off))
    extrude.append(group([rounded_poly(local), stroke("#0E0F13", 3, o=60)], nm="edge",
                         p=kf((0, [depth * 3, depth * 3]), (52, [depth * 3, depth * 3]), (62, [0, 0], "hold"),
                              (120, [0, 0]), (140, [depth * 3, depth * 3]), (OP, [depth * 3, depth * 3]))))
    bevel = gstroke([(0, "#FFFFFF"), (0.45, "#B9BDD6"), (1, "#202128")], (-150, -150), (150, 150), 9, o=85)
    gloss = gfill([(0, "#FFFFFF"), (1, stops[0][1])], (gs[0], gs[1] - 60), (gs[0] + 120, gs[1] + 140), o=35)
    face = group([rounded_poly(local), bevel, gloss], nm="gloss")
    base = group([rounded_poly(local), gfill(stops, gs, ge)], nm="face")
    solid = group([face, base] + extrude, nm="fill", o=fill_o)
    neon = group([rounded_poly(local), trim, stroke(NEON, 9), stroke(NEON, 24, o=28)], nm="neon", o=line_o)
    p = kf((0, [cx, cy]), (58, [cx, cy]), (76, [cx + shift[0], cy + shift[1]]),
           (110, [cx + shift[0], cy + shift[1]], BACK), (128, [cx, cy]), (OP, [cx, cy]))
    return group([neon, solid], nm="piece", p=p)


def bolt():
    pop = kf((0, [100, 100]), (130, [100, 100], OUT), (140, [107, 107]), (156, [100, 100]), (OP, [100, 100]))
    body = layer([_piece(UPPER, UPPER_GRAD, (12, -12)), _piece(LOWER, LOWER_GRAD, (-12, 12))],
                 nm="bolt", p=(233, 256), a=(256, 256), s=pop)
    return animation([body], "bolt")
