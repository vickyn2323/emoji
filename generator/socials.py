"""Social icons in our glossy style, brand colours: YouTube, Telegram, Instagram, X.
Each: brand-coloured 3D button (pillow volume layers, base gradient, light rim, dark rim for thickness,
soft glows) with an embossed white porcelain glyph. Animation: a soft white reflection glides over
the icon, nothing moves or disappears."""
from bolt2 import FADE, glow, lin_stroke
from gift import part, shape
from lottie import OP, P, animation, ellipse, group, kf, layer, rect

SOFT = (0.42, 0, 0.58, 1)
WHITE = "#FFFFFF"
GLYPH = dict(base=[(0, "#FFFFFF"), (0.45, "#F4F6FC"), (0.8, "#DCE1EE"), (1, "#BCC3D6")],
             rim=[(0, "#FFFFFF"), (0.5, "#F2F4FA"), (1, "#AEB5CA")], vol="#FFFFFF", shade="#8E97B2")


def rrect(cx, cy, w, h, r):
    def f(d=0):
        return rect(w - 2 * d, h - 2 * d, max(r - d, 2), (cx, cy))
    f.size, f.c = min(w, h), (cx, cy)
    return f


def circ(cx, cy, r):
    def f(d=0):
        return ellipse(2 * (r - d), 2 * (r - d), (cx, cy))
    f.size, f.c = 2 * r, (cx, cy)
    return f


def button(sh, pal, g0, g1, nm, extra_glows=()):
    return part(sh, pal, g0, g1,
                [((g0[0] + 70, g0[1] + 60), 110, WHITE, 55), ((g0[0] + 40, g0[1] + 30), 50, WHITE, 60),
                 ((g1[0] - 40, g1[1] - 30), 150, pal["shade"], 55)] + list(extra_glows),
                w=5, dark=pal["dark"], off=(3, 6), layers=20, depth=0.3, nm=nm)


def glyph(sh, g0, g1, deep, nm, layers=10):
    return part(sh, GLYPH, g0, g1, [((g0[0] + 10, g0[1] + 10), 40, WHITE, 80)],
                w=2.5, dark=[(0, deep), (1, deep)], off=(2.5, 5), layers=layers, depth=0.3, nm=nm)


def ring(sh, w, deep, nm):
    """Embossed white ring (stroke-based glyph)."""
    return [group([sh(), lin_stroke([(0, "#FFFFFF"), (0.6, "#EEF1F8"), (1, "#C2C8DA")], (150, 150), (360, 360), w)],
                  nm=nm),
            group([sh(), lin_stroke([(0, deep), (1, deep)], (0, 0), (1, 1), w + 2)], nm=nm + "_dark", p=(2.5, 5),
                  o=70)]


def sweep(sh, t0=34, dur=80, a=(60, 80), b=(470, 470), radius=120, peak=60):
    pos = kf((0, list(a), "hold"), (t0, list(a), SOFT), (t0 + dur, list(b), "hold"), (OP, list(a)))
    end = kf((0, [a[0] + radius, a[1]], "hold"), (t0, [a[0] + radius, a[1]], SOFT),
             (t0 + dur, [b[0] + radius, b[1]], "hold"), (OP, [a[0] + radius, a[1]]))
    op = kf((0, 0, "hold"), (t0, 0, SOFT), (t0 + dur * 0.45, peak, SOFT), (t0 + dur, 0, "hold"), (OP, 0))
    g = {"ty": "gf", "o": op, "r": 1, "t": 2, "s": pos, "e": end, "h": P(0), "a": P(0),
         "g": {"p": 2, "k": P([0, 1, 1, 1, 1, 1, 1, 1] + FADE)}}
    return group([sh(), g], nm="sweep")


def _anim(shapes, nm):
    return animation([layer(shapes, nm=nm, p=(256, 256), a=(256, 256), s=(92, 92))], nm)


# ---------------- YouTube ----------------
YT = dict(base=[(0, "#FF7070"), (0.25, "#FF2E2E"), (0.55, "#F20000"), (0.8, "#C40000"), (1, "#850000")],
          rim=[(0, "#FFD0D0"), (0.5, "#FF4A4A"), (1, "#700000")], vol="#FF9A9A", shade="#4A0000",
          dark=[(0, "#7A0000"), (0.5, "#420000"), (1, "#650000")])


def youtube():
    btn = rrect(256, 256, 404, 292, 86)
    play = shape([(218, 186, 16), (338, 256, 18), (218, 326, 16)])
    return _anim([sweep(btn)] + glyph(play, (218, 186), (338, 326), "#5A0000", "play") +
                 button(btn, YT, (54, 110), (458, 402), "yt"), "youtube")


# ---------------- Telegram ----------------
TG = dict(base=[(0, "#8AD8FF"), (0.3, "#3DB2E6"), (0.6, "#229ED9"), (0.85, "#1880BA"), (1, "#0D5A88")],
          rim=[(0, "#DDF4FF"), (0.5, "#4CB8EA"), (1, "#0B5280")], vol="#A6E1FF", shade="#06324F",
          dark=[(0, "#0B4F7A"), (0.5, "#06324F"), (1, "#0A4670")])


def telegram():
    btn = rrect(256, 256, 392, 392, 106)
    plane = shape([(142, 250, 10), (354, 164, 12), (320, 346, 10), (262, 304, 4), (236, 338, 8), (226, 286, 4)])
    fold = shape([(226, 286, 3), (322, 202, 3), (262, 304, 3)], 3)
    return _anim([sweep(btn)] +
                 part(fold, dict(GLYPH, base=[(0, "#D5E2F2"), (1, "#A9BBD3")]), (226, 202), (322, 304), (),
                      w=1.5, layers=4, depth=0.2, nm="fold") +
                 glyph(plane, (142, 164), (354, 346), "#073A5E", "plane", layers=12) +
                 button(btn, TG, (60, 60), (452, 452), "tg"), "telegram")


# ---------------- Instagram ----------------
IG = dict(base=[(0, "#FEDA75"), (0.22, "#FA7E1E"), (0.5, "#D62976"), (0.75, "#962FBF"), (1, "#4F5BD5")],
          rim=[(0, "#FFE9B0"), (0.5, "#FF7FB2"), (1, "#3B3FA0")], vol="#FFB6D6", shade="#2A0E4E",
          dark=[(0, "#6A1E4E"), (0.5, "#3A1048"), (1, "#2C2F7A")])


def instagram():
    btn = rrect(256, 256, 392, 392, 112)
    frame = rrect(256, 256, 236, 236, 70)
    lens = circ(256, 256, 56)
    dot = circ(334, 178, 17)
    # base gradient runs from bottom-left (yellow) to top-right (blue), like the logo
    return _anim([sweep(btn)] + glyph(dot, (317, 161), (351, 195), "#4A1250", "dot", layers=6) +
                 ring(lens, 26, "#4A1250", "lens") + ring(frame, 26, "#4A1250", "frame") +
                 part(btn, IG, (90, 430), (430, 80),
                      [((150, 120), 120, WHITE, 40), ((110, 90), 50, WHITE, 55), ((400, 420), 150, IG["shade"], 45)],
                      w=5, dark=IG["dark"], off=(3, 6), layers=20, depth=0.3, nm="ig"), "instagram")


# ---------------- X ----------------
XB = dict(base=[(0, "#5A5E6B"), (0.25, "#2C2F38"), (0.55, "#16171C"), (1, "#050507")],
          rim=[(0, "#C9CEDD"), (0.45, "#4A4E5C"), (1, "#0A0A0E")], vol="#7A7F8E", shade="#000000",
          dark=[(0, "#2A2C34"), (0.5, "#0B0C10"), (1, "#22242C")])


def xlogo():
    btn = rrect(256, 256, 392, 392, 100)
    thick = shape([(160, 158, 6), (226, 158, 6), (354, 354, 6), (288, 354, 6)])
    cut = shape([(186, 176, 3), (214, 176, 3), (324, 338, 3), (296, 338, 3)], 3)
    thin = shape([(328, 158, 4), (356, 158, 4), (186, 354, 4), (158, 354, 4)])
    cut_g = group([cut(), {"ty": "fl", "c": P([0.06, 0.06, 0.08, 1]), "o": P(100), "r": 1}], nm="cut")
    return _anim([sweep(btn), cut_g] + glyph(thick, (160, 158), (354, 354), "#000000", "thick") +
                 glyph(thin, (158, 158), (356, 354), "#000000", "thin") +
                 button(btn, XB, (60, 60), (452, 452), "x"), "x")
