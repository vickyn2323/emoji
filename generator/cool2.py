"""🆒 COOL — porcelain button (reference illustration style) with a dark terminal screen,
neon 'COOL' and a blinking cursor. Gentle motion, nothing but the cursor blinks."""
from bolt2 import BASE, DEPTH, EASE_REF, RIM, glow, lin_fill, lin_stroke
from lottie import OP, animation, ellipse, fill, group, kf, layer, path, rounded_poly, stroke
from text import glyph_paths

SOFT = (0.42, 0, 0.58, 1)
NEON = "#9A5BF0"
NEON_CORE = "#EFE6FF"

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
        group(_text_paths("COOL", size, x0, SY)[0] + [stroke("#B48CFF", 8)], nm="tube"),
        group(_text_paths("COOL", size, x0, SY)[0] + [stroke("#0B0C12", 13)], nm="cut"),
        group(_text_paths("COOL", size, x0, SY)[0] + [stroke(NEON, 26, o=50)], nm="glow", o=breathe),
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
        group([cursor, stroke("#B48CFF", 8)], nm="tube"),
        group([rounded_poly([(x0 + w + gap, SY - cap / 2, 4), (x0 + total, SY - cap / 2, 4), (x0 + total, SY + cap / 2, 4), (x0 + w + gap, SY + cap / 2, 4)]), stroke(NEON, 26, o=45)], nm="glow"),
    ], nm="cursor", o=kf(*ok))
    return [cur_g, text_g]


def chart():
    """Dim, semi-transparent order book (стакан) on the screen background, Secret Terminal style:
    volume bars (lavender, pink densities), red/green spread rows, price ticks, tape prints on the left."""
    import random
    rnd = random.Random(5)
    row, gap = 15, 3
    col_l, col_r, price_l = -36, 176, 118
    top = SY - 176
    n_rows = int(352 // (row + gap))
    mid = n_rows // 2
    bars, dens, prices, bg_ask, bg_bid, anim = [], [], [], [], [], []
    for i in range(n_rows):
        y0 = top + i * (row + gap)
        rect_ = lambda x0, x1, y=y0: rounded_poly([(x0, y, 1.5), (x1, y, 1.5), (x1, y + row, 1.5), (x0, y + row, 1.5)])
        (bg_ask if i < mid - 1 else bg_bid).append(rect_(col_l, col_r))
        prices.append(rect_(price_l, price_l + rnd.randint(34, 50)))
        if i in (mid - 1, mid):
            continue
        big = rnd.random() < 0.12
        w = rnd.randint(70, 150) if big else rnd.randint(14, 60)
        (dens if big else bars).append(rect_(col_l, col_l + w))
    spread_ask = rounded_poly([(col_l, top + (mid - 1) * (row + gap), 1.5), (col_r, top + (mid - 1) * (row + gap), 1.5),
                               (col_r, top + (mid - 1) * (row + gap) + row, 1.5), (col_l, top + (mid - 1) * (row + gap) + row, 1.5)])
    yb = top + mid * (row + gap)
    spread_bid = rounded_poly([(col_l, yb, 1.5), (col_r, yb, 1.5), (col_r, yb + row, 1.5), (col_l, yb + row, 1.5)])
    # tape prints to the left of the book
    ymid = yb - gap / 2
    pts = [(-178, ymid + 30), (-160, ymid + 42), (-140, ymid + 18), (-118, ymid - 8), (-96, ymid - 20),
           (-80, ymid + 6), (-62, ymid - 4), (-46, ymid - 2)]
    tape = path([list(p) for p in pts], closed=False)
    prints = []
    for (x, y), r, col in [(pts[0], 13, "#FA6D79"), (pts[2], 10, "#20CE86"), (pts[4], 16, "#FA6D79"),
                           (pts[6], 12, "#20CE86"), (pts[7], 9, "#20CE86")]:
        prints.append(group([ellipse(r * 2, r * 2, p=(x, y)), fill(col)]))
    return group([
        group(prints, nm="prints"),
        group([tape, stroke("#8A93B8", 2.5)], nm="tape"),
        group(prices + [fill("#BED7FE")], nm="prices", o=45),
        group(dens + [fill("#FFA4FF")], nm="densities"),
        group(bars + [fill("#A4ACFF")], nm="volumes"),
        group([spread_ask, fill("#FA6D79")], nm="ask"),
        group([spread_bid, fill("#20CE86")], nm="bid"),
        group(bg_ask + [fill("#6789AE")], nm="ask_bg", o=55),
        group(bg_bid + [fill("#354F6C")], nm="bid_bg", o=75),
    ], nm="orderbook", o=30)


def screen_groups():
    return [
        group([screen(), lin_fill([(0, "#FFFFFF"), (1, "#FFFFFF")], (0, 0), (1, 0), o=0)], nm="pad"),
        chart(),
        group([screen(), glow((0, SY), 170, NEON, 14)], nm="neon_bleed"),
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
