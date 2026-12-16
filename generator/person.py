"""👤 Profile — the user's reference: lavender chrome person (sphere head + dome body) and no list bars (removed
at the user's request). The figure is static; a soft white reflection glides over the chrome.
Coordinates follow the reference photo (1536x1024); the layer scales them to 512."""
from bolt2 import FADE, glow, lin_fill, lin_stroke
from gift import part
from lottie import OP, P, animation, ellipse, group, kf, layer, path

SOFT = (0.42, 0, 0.58, 1)

CHROME = dict(base=[(0, "#E6E4FF"), (0.3, "#C6C5F5"), (0.6, "#A4A4E2"), (0.85, "#7070BA"), (1, "#3A3B7C")],
              rim=[(0, "#FFFFFF"), (0.4, "#D9D8FF"), (0.8, "#6C6DB4"), (1, "#2A2B66")], vol="#F2F1FF", shade="#2E2F6E")
NAVY_DARK = [(0, "#3A3B7C"), (0.4, "#1E1F4C"), (0.8, "#141533"), (1, "#2E2F6E")]
BAR = dict(base=[(0, "#8E8E9C"), (0.18, "#4A4A57"), (0.45, "#1E1E26"), (0.8, "#121218"), (1, "#3C3C48")],
           rim=[(0, "#F4F4FF"), (0.5, "#9A9AAE"), (1, "#3A3A48")], vol="#5A5A6A", shade="#050508")
BAR_DARK = [(0, "#1A1A22"), (0.5, "#0A0A0E"), (1, "#22222C")]
WHITE, NAVY, BLUE = "#FFFFFF", "#2E2F6E", "#5A5EE6"


def circle(cx, cy, r):
    def f(d=0):
        return ellipse(2 * (r - d), 2 * (r - d), (cx, cy))
    f.size, f.c = 2 * r, (cx, cy)
    return f


def dome():
    """Body: rounded dome with a softly flattened base."""
    v = [(424, 792), (384, 742), (605, 578), (826, 742), (786, 792)]
    i = [(0, 0), (0, 30), (-168, 0), (0, -94), (28, 0)]
    o = [(-28, 0), (0, -94), (168, 0), (0, 30), (0, 0)]
    cx, cy, size = 605, 700, 212

    def f(d=0):
        k = 1 - 2 * d / size
        return path([[cx + (x - cx) * k, cy + (y - cy) * k] for x, y in v],
                    [[x * k, y * k] for x, y in i], [[x * k, y * k] for x, y in o])
    f.size, f.c = size, (cx, cy)
    return f


def pill(x0, y0, x1, y1):
    from lottie import rect
    cx, cy, w, h = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0

    def f(d=0):
        return rect(w - 2 * d, h - 2 * d, min(14, (h - 2 * d) / 2), (cx, cy))
    f.size, f.c = h, (cx, cy)
    return f


def person():
    head = part(circle(612, 428, 134), CHROME, (500, 300), (720, 560),
                [((560, 370), 70, WHITE, 90), ((690, 352), 44, WHITE, 70), ((706, 486), 96, NAVY, 42),
                 ((612, 552), 90, BLUE, 55), ((612, 570), 60, "#1C1D4A", 45), ((520, 470), 40, WHITE, 35)],
                w=4, dark=NAVY_DARK, off=(2, 4), layers=24, depth=0.45, nm="head")
    body = part(dome(), CHROME, (420, 580), (800, 790),
                [((480, 640), 80, WHITE, 85), ((650, 620), 60, WHITE, 55), ((800, 730), 120, NAVY, 45),
                 ((540, 780), 130, BLUE, 40), ((605, 820), 260, NAVY, 45), ((440, 740), 50, WHITE, 30)],
                w=4, dark=NAVY_DARK, off=(2, 4), layers=24, depth=0.4, nm="body")
    return head + body


BARS = [420, 522, 624, 724]
X0, X1, BH = 838, 1098, 52


def bar(n, yc):
    sh = pill(X0, yc - BH / 2, X1, yc + BH / 2)
    # glossy specular strip along the top of the bar
    strip = pill(X0 + 14, yc - BH / 2 + 9, X1 - 14, yc - BH / 2 + 19)
    t0 = 100 + n * 9
    a, b = (X0 - 60, yc), (X1 + 60, yc)
    gpos = kf((0, list(a), "hold"), (t0, list(a), SOFT), (t0 + 36, list(b), "hold"), (OP, list(a)))
    gend = kf((0, [a[0] + 46, a[1]], "hold"), (t0, [a[0] + 46, a[1]], SOFT), (t0 + 36, [b[0] + 46, b[1]], "hold"),
              (OP, [a[0] + 46, a[1]]))
    gop = kf((0, 0, "hold"), (t0, 0, SOFT), (t0 + 14, 85, SOFT), (t0 + 36, 0, "hold"), (OP, 0))
    glint = {"ty": "gf", "o": gop, "r": 1, "t": 2, "s": gpos, "e": gend, "h": P(0), "a": P(0),
             "g": {"p": 2, "k": P([0, 1, 1, 1, 1, 1, 1, 1] + FADE)}}
    items = ([group([sh(), glint], nm="glint"),
              group([strip(), lin_fill([(0, "#FFFFFF"), (1, "#B9B9C8")], (0, yc - 20), (0, yc - 6), o=55)],
                    nm="gloss")] +
             part(sh, BAR, (X0, yc - BH / 2), (X0, yc + BH / 2),
                  [((X0 + 40, yc - 10), 40, WHITE, 25), ((X1 - 30, yc + 14), 50, "#000000", 40)],
                  w=3, dark=BAR_DARK, off=(1.5, 3), layers=10, depth=0.35, nm=f"bar{n}"))
    # the bar shrinks toward its left end and springs back — one after another
    s0 = 12 + n * 10
    k = [(0, [100, 100], "hold"), (s0, [100, 100], SOFT), (s0 + 14, [58, 100], SOFT),
         (s0 + 30, [104, 100], SOFT), (s0 + 42, [99, 100], SOFT), (s0 + 52, [100, 100], SOFT), (OP, [100, 100])]
    return group(items, nm=f"bar{n}", a=(X0, yc), p=(X0, yc), s=kf(*k))


def sweep(sh, t0, dur, a, b, radius, peak):
    """Soft white reflection gliding over the chrome (clipped by the shape)."""
    pos = kf((0, list(a), "hold"), (t0, list(a), SOFT), (t0 + dur, list(b), "hold"), (OP, list(a)))
    end = kf((0, [a[0] + radius, a[1]], "hold"), (t0, [a[0] + radius, a[1]], SOFT),
             (t0 + dur, [b[0] + radius, b[1]], "hold"), (OP, [a[0] + radius, a[1]]))
    op = kf((0, 0, "hold"), (t0, 0, SOFT), (t0 + dur * 0.45, peak, SOFT), (t0 + dur, 0, "hold"), (OP, 0))
    g = {"ty": "gf", "o": op, "r": 1, "t": 2, "s": pos, "e": end, "h": P(0), "a": P(0),
         "g": {"p": 2, "k": P([0, 1, 1, 1, 1, 1, 1, 1] + FADE)}}
    return group([sh(), g], nm="sweep")


def profile():
    shapes = [sweep(circle(612, 428, 134), 20, 70, (440, 300), (780, 560), 90, 75),
              sweep(dome(), 44, 80, (360, 600), (860, 800), 110, 65)] + person()
    return animation([layer(shapes, nm="Profile", p=(256, 258), a=(605, 543), s=(84, 84))], "profile")
