"""LIVE icons, three variants, our glossy style:
  live_badge — dark glass badge, silver-lavender LIVE, red dot top-right that pulses (like the channel covers)
  live_dot   — glossy red dot that breathes, soft red light rings spread from it
  live_red   — red glossy pill, white LIVE, white dot that pulses
Nothing disappears; only the dot pulses and soft light moves."""
from bolt2 import FADE, glow, lin_fill, lin_stroke
from gift import part
from lottie import OP, P, animation, ellipse, fill, group, kf, layer, path
from socials import XB, circ, rrect, sweep
from text import glyph_paths

SOFT = (0.42, 0, 0.58, 1)
WHITE = "#FFFFFF"
RED = dict(base=[(0, "#FF7A85"), (0.25, "#FF3B4D"), (0.55, "#F0142E"), (0.8, "#C00A20"), (1, "#7E0414")],
           rim=[(0, "#FFD0D5"), (0.5, "#FF4A5C"), (1, "#6A0010")], vol="#FF9AA5", shade="#4A0008",
           dark=[(0, "#7A0414"), (0.5, "#45000A"), (1, "#650010")])
GLASS = dict(XB, rim=[(0, "#E4E2FF"), (0.45, "#6A6880"), (1, "#141418")])
SILVER_TXT = [(0, "#FFFFFF"), (0.45, "#E2E1FF"), (0.8, "#B9B8E6"), (1, "#8D8CC0")]
WHITE_TXT = [(0, "#FFFFFF"), (0.6, "#F6F2F4"), (1, "#D9CED3")]


def text_shapes(s, size, cx, cy):
    letters, width = glyph_paths(s, size)
    x0, dy = cx - width / 2, 0.727 * size / 2 + cy
    out = []
    for contours, _ in letters:
        for c in contours:
            out.append(path([[v[0] + x0, v[1] + dy] for v in c["v"]], c["i"], c["o"]))
    return out, width


def embossed_text(s, size, cx, cy, grad, deep, nm="text"):
    t = lambda: text_shapes(s, size, cx, cy)[0]
    top, bot = cy - size * 0.37, cy + size * 0.37
    return [
        group(t() + [glow((cx - size, top), size * 0.9, WHITE, 35)], nm=nm + "_hi"),
        group(t() + [lin_fill(grad, (cx, top), (cx, bot))], nm=nm),
        group(t() + [lin_stroke([(0, "#FFFFFF"), (1, grad[-1][1])], (cx, top), (cx, bot), 2.5)], nm=nm + "_rim"),
        group(t() + [fill(deep, 85)], nm=nm + "_depth", p=(2, 5)),
    ]


def pulse_dot(cx, cy, r, pal, nm="dot", t_period=60):
    """Glossy dot with a breathing scale and a soft halo of its own colour."""
    sc, ho = [], []
    for t0 in range(0, OP, t_period):
        sc += [(t0, [100, 100], SOFT), (t0 + t_period * 0.45, [116, 116], SOFT)]
        ho += [(t0, 25, SOFT), (t0 + t_period * 0.45, 80, SOFT)]
    sc.append((OP, [100, 100])); ho.append((OP, 25))
    c = pal["base"][1][1]
    halo = group([ellipse(r * 5, r * 5, (cx, cy)), glow((cx, cy), r * 2.5, c, 100)], nm=nm + "_halo", o=kf(*ho))
    dot = part(circ(cx, cy, r), pal, (cx - r, cy - r), (cx + r, cy + r),
               [((cx - r * 0.35, cy - r * 0.4), r * 0.55, WHITE, 85)],
               w=2, dark=pal["dark"], off=(1, 2.5), layers=10, depth=0.4, nm=nm)
    return [group(dot, nm=nm + "_all", a=(cx, cy), p=(cx, cy), s=kf(*sc)), halo]


def _anim(shapes, nm, s=92):
    return animation([layer(shapes, nm=nm, p=(256, 256), a=(256, 256), s=(s, s))], nm)


def text_block(size, cx, cy, grad, deep, split):
    """Whole LIVE centred at cx, or (split) LI / VE kept clear of the seam at x=256 so that neither half
    cuts a letter (Telegram overlaps neighbouring emoji by a few pixels)."""
    if not split:
        return embossed_text("LIVE", size, cx, cy, grad, deep)
    gap = 9
    w_li, w_ve = glyph_paths("LI", size)[1], glyph_paths("VE", size)[1]
    return (embossed_text("LI", size, 256 - gap - w_li / 2, cy, grad, deep, nm="li") +
            embossed_text("VE", size, 256 + gap + w_ve / 2, cy, grad, deep, nm="ve"))


# ---------- 1: dark glass badge (as on the covers) ----------
def live_badge(split=False):
    btn = rrect(256, 256, 420, 210, 56)
    return _anim(
        [sweep(btn, t0=70, peak=45)] +
        pulse_dot(440, 192, 17, RED) +
        text_block(118, 240, 262, SILVER_TXT, "#05050A", split) +
        part(btn, GLASS, (46, 151), (466, 361),
             [((110, 170), 120, "#B9B8FF", 30), ((90, 160), 50, WHITE, 45), ((420, 350), 160, "#000000", 55),
              ((400, 190), 80, "#FF3B4D", 18)],
             w=4, dark=GLASS["dark"], off=(3, 6), layers=18, depth=0.3, nm="badge"),
        "live_badge")


# ---------- 2: red dot with light rings ----------
def live_dot():
    cx = cy = 256
    rings = []
    for n, t0 in enumerate((0, 60, 120)):
        r = kf((0, [240, 240], "hold"), (t0, [240, 240], SOFT), (t0 + 90, [430, 430], "hold"), (OP, [240, 240])) \
            if t0 + 90 <= OP else kf((0, [330, 330], SOFT), (t0 - 90, [430, 430], "hold"), (t0, [240, 240], SOFT),
                                      (OP, [335, 335]))
        o = kf((0, 0, "hold"), (t0, 55, SOFT), (t0 + 90, 0, "hold"), (OP, 0)) if t0 + 90 <= OP else \
            kf((0, 28, SOFT), (t0 - 90, 0, "hold"), (t0, 55, SOFT), (OP, 27))
        rings.append(group([{"ty": "el", "d": 1, "p": P([cx, cy]), "s": r},
                            {"ty": "st", "c": P([1, 0.25, 0.33, 1]), "o": P(100), "w": P(10), "lc": 2, "lj": 2,
                             "ml": 4}], nm=f"ring{n}", o=o))
    sc = kf((0, [100, 100], SOFT), (45, [106, 106], SOFT), (90, [100, 100], SOFT), (135, [106, 106], SOFT),
            (OP, [100, 100]))
    dot = part(circ(cx, cy, 118), RED, (138, 138), (374, 374),
               [((214, 206), 70, WHITE, 85), ((196, 188), 26, WHITE, 90), ((330, 330), 110, RED["shade"], 50)],
               w=4, dark=RED["dark"], off=(3, 6), layers=20, depth=0.4, nm="dot")
    halo = group([ellipse(520, 520, (cx, cy)), glow((cx, cy), 250, "#FF3B4D", 45)], nm="halo")
    return _anim([group(dot, nm="dot_all", a=(cx, cy), p=(cx, cy), s=sc)] + rings + [halo], "live_dot", s=100)


# ---------- 3: red pill, white LIVE ----------
def live_red(split=False):
    btn = rrect(256, 256, 430, 196, 98)
    white = dict(base=[(0, "#FFFFFF"), (0.5, "#F4EEF0"), (0.8, "#E2D6DA"), (1, "#C9B8BE")],
                 rim=[(0, "#FFFFFF"), (1, "#C9B8BE")], vol="#FFFFFF", shade="#9A7F88",
                 dark=[(0, "#6A0010"), (1, "#45000A")])
    return _anim(
        [sweep(btn, t0=70, peak=45)] +
        pulse_dot(112, 256, 24, white) +
        text_block(108, 296, 258, WHITE_TXT, "#5A000C", split) +
        part(btn, RED, (41, 158), (471, 354),
             [((120, 180), 110, WHITE, 40), ((96, 170), 40, WHITE, 55), ((420, 340), 150, RED["shade"], 55)],
             w=4, dark=RED["dark"], off=(3, 6), layers=18, depth=0.3, nm="pill"),
        "live_red")


# ---------- wide badges split into two emoji (left + right) that read as one when sent side by side ----------
def _half(fn, side, scale=225):
    a = fn(split=True)
    ks = a["layers"][0]["ks"]
    ks["p"] = {"a": 0, "k": [512 if side == "l" else 0, 256, 0]}
    ks["s"] = {"a": 0, "k": [scale, scale, 100]}
    a["nm"] = f"{a['nm']}_{side}"
    return a


def live_badge_l(): return _half(live_badge, "l")
def live_badge_r(): return _half(live_badge, "r")
def live_red_l(): return _half(live_red, "l", 222)
def live_red_r(): return _half(live_red, "r", 222)
