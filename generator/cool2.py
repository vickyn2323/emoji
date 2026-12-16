"""🆒 COOL — porcelain button (reference illustration style) with a dark terminal screen,
neon 'COOL' and a blinking cursor. Gentle motion, nothing but the cursor blinks."""
from bolt2 import BASE, DEPTH, EASE_REF, RIM, glow, lin_fill, lin_stroke
from lottie import OP, animation, fill, group, kf, layer, path, rounded_poly, stroke
from text import glyph_paths

SOFT = (0.42, 0, 0.58, 1)
NEON = "#9A5BF0"
NEON_CORE = "#E9DEFF"

HALF, BR = 205, 92                 # button half-size, corner radius
SW, SH, SR, SY = 186, 182, 74, -2   # screen half-width/height, radius, centre y (thin bezel)


def button():
    return rounded_poly([(-HALF, -HALF, BR), (HALF, -HALF, BR), (HALF, HALF, BR), (-HALF, HALF, BR)])


def screen():
    return rounded_poly([(-SW, SY - SH, SR), (SW, SY - SH, SR), (SW, SY + SH, SR), (-SW, SY + SH, SR)])


def _text_paths(s, size, x0, y_mid):
    letters, width = glyph_paths(s, size)
    dy = 0.727 * size / 2 + y_mid
    shapes = []
    for contours, _cx in letters:
        for c in contours:
            shapes.append(path([[v[0] + x0, v[1] + dy] for v in c["v"]], c["i"], c["o"]))
    return shapes, width


def neon_text():
    size = 92
    _, w = glyph_paths("COOL", size)
    cur_w, gap = size * 0.40, size * 0.12
    total = w + gap + cur_w
    x0 = -total / 2
    cap = 0.727 * size
    letters, _ = _text_paths("COOL", size, x0, SY)
    cursor = rounded_poly([(x0 + w + gap, SY - cap / 2, 4), (x0 + total, SY - cap / 2, 4),
                           (x0 + total, SY + cap / 2, 4), (x0 + w + gap, SY + cap / 2, 4)])

    breathe = kf((0, 55, SOFT), (90, 75, SOFT), (OP, 55))
    text_g = group([
        group(letters + [fill(NEON_CORE)], nm="core"),
        group(_text_paths("COOL", size, x0, SY)[0] + [stroke("#B48CFF", 5)], nm="tube"),
        group(_text_paths("COOL", size, x0, SY)[0] + [stroke(NEON, 14, o=45)], nm="glow", o=breathe),
        group(_text_paths("COOL", size, x0, SY)[0] + [stroke(NEON, 28, o=16)], nm="halo", o=breathe),
    ], nm="COOL")

    # cursor: classic terminal blink, 3 blinks per loop, with short soft fades
    ok = []
    for t0 in range(0, OP, 60):
        ok += [(t0, 100, SOFT), (t0 + 28, 100, SOFT), (t0 + 32, 0, SOFT), (t0 + 56, 0, SOFT)]
    ok.append((OP, 100))
    cur_g = group([
        group([rounded_poly([(x0 + w + gap, SY - cap / 2, 4), (x0 + total, SY - cap / 2, 4),
                             (x0 + total, SY + cap / 2, 4), (x0 + w + gap, SY + cap / 2, 4)]),
               fill(NEON_CORE)], nm="core"),
        group([cursor, stroke("#B48CFF", 5)], nm="tube"),
        group([rounded_poly([(x0 + w + gap, SY - cap / 2, 4), (x0 + total, SY - cap / 2, 4), (x0 + total, SY + cap / 2, 4), (x0 + w + gap, SY + cap / 2, 4)]), stroke(NEON, 20, o=30)], nm="glow"),
    ], nm="cursor", o=kf(*ok))
    return [cur_g, text_g]


def chart():
    """Dim, semi-transparent candlestick chart filling the screen background."""
    import random
    rnd = random.Random(11)
    xs = list(range(-156, 157, 24))
    p, raw = 0.0, []
    for _ in xs:
        o = p
        c = o + rnd.uniform(-1.0, 1.25)
        raw.append((o, c, max(o, c) + rnd.uniform(0.2, 0.6), min(o, c) - rnd.uniform(0.2, 0.6)))
        p = c
    lo_all, hi_all = min(r[3] for r in raw), max(r[2] for r in raw)
    Y = lambda v: SY + 140 - (v - lo_all) / (hi_all - lo_all) * 280
    up, dn, wicks, ma = [], [], [], []
    for x, (o, c, hi, lo) in zip(xs, raw):
        top, bot = Y(max(o, c)), Y(min(o, c))
        bot = max(bot, top + 5)
        (up if c > o else dn).append(rounded_poly([(x - 7, top, 2), (x + 7, top, 2), (x + 7, bot, 2), (x - 7, bot, 2)]))
        wicks.append(path([[x, Y(hi)], [x, Y(lo)]], closed=False))
        ma.append([x, Y((o + c) / 2) + 14])
    grid = [rounded_poly([(-172, SY - 135 + n * 54, 0), (172, SY - 135 + n * 54, 0),
                          (172, SY - 134 + n * 54, 0), (-172, SY - 134 + n * 54, 0)]) for n in range(6)]
    return group([
        group(up + [fill("#34B27A")], nm="up"),
        group(dn + [fill("#C84B63")], nm="down"),
        group(wicks + [stroke("#9AA0BC", 3)], nm="wicks"),
        group([path(ma, closed=False), stroke("#9A5BF0", 4)], nm="ma"),
        group(grid + [fill("#8A8FA8")], nm="grid", o=45),
    ], nm="chart", o=34)


def screen_groups():
    return [
        group([screen(), lin_fill([(0, "#FFFFFF"), (1, "#FFFFFF")], (0, 0), (1, 0), o=0)], nm="pad"),
        chart(),
        group([screen(), glow((0, SY), 190, NEON, 22)], nm="neon_bleed"),
        group([screen(), lin_stroke([(0, "#0B0C10"), (1, "#C9CFE6")], (0, SY - SH), (0, SY + SH), 8)], nm="inset_rim"),
        group([screen(), lin_fill([(0, "#2B2E3A"), (1, "#121318")], (0, SY - SH), (0, SY + SH))], nm="screen"),
    ]


def button_groups():
    b = button
    return [
        group([b(), glow((-110, -130), 90, "#FFFFFF", 75)], nm="hi1"),
        group([b(), glow((-40, -60), 240, "#FFFFFF", 45)], nm="hi2"),
        group([b(), glow((130, 150), 170, "#747C9E", 30)], nm="shade"),
        group([b(), lin_fill(BASE, (-150, -210), (150, 210))], nm="base"),
        group([b(), lin_stroke(RIM, (-200, -200), (200, 120), 14)], nm="rim"),
    ] + [group([b(), lin_stroke(DEPTH, (-210, 0), (210, 0), 14)], nm=f"depth{n}", p=p)
         for n, p in enumerate([[1.5, 8], [3, 16]])]


def cool2():
    bob = kf((0, [256, 250], SOFT), (90, [256, 242], SOFT), (OP, [256, 250]))
    tilt = kf((0, -1.5, SOFT), (90, 1.5, SOFT), (OP, -1.5))
    body = layer(neon_text() + screen_groups() + button_groups(), nm="COOL", p=bob, r=tilt, s=(100, 100))
    return animation([body], "cool")
