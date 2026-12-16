"""Secret Terminal animated sticker pack (first batch).

Run:  python3 build.py   -> out/<name>.tgs + out/<name>.json
"""
from lottie import (BACK, EASE, IN, LIN, OP, OUT, animation, ellipse, fill, gfill, group, kf, layer,
                    path, poly, rect, rounded_poly, stroke, trim)
from text import text

# ---------------------------------------------------------------- brand palette
WHITE = "#F1F2FA"
LAV = "#C9CCE0"
INK = "#0B0C10"
GREEN = "#22C55E"
RED = "#EF4444"
GOLD = "#F5C542"

# ---------------------------------------------------------------- logo geometry
# Measured from the flat logo, origin = logo centre. Units ~ 1 logo px (logo is 1188 x 1025).
L, R, T, B = -594, 594, -512.5, 512.5
Y1, Y2 = -172.5, 169.5     # horizontal splits
SX1, SX2 = -172, 171       # stem edges
RAD = 170
G = 9                      # half gap between blocks

PIECES = {
    "top": dict(pts=[(L, T, RAD), (R, T, RAD), (R, Y1 - G, 0), (L, Y1 - G, 0)],
                grad=([(0, "#8E93AD"), (1, "#30333A")], (L, 0), (R, 0))),
    "mid": dict(pts=[(L, Y1 + G, 0), (R, Y1 + G, RAD), (R, Y2 - G, 0), (SX2 - G, Y2 - G, 0),
                     (SX2 - G, B, 0), (SX1 + G, B, 0), (SX1 + G, Y2 - G, 0), (L, Y2 - G, RAD)],
                grad=([(0, "#D0D3E7"), (1, "#8A8EAB")], (0, Y1), (0, B))),
    "bl": dict(pts=[(L, Y2 + G, 0), (SX1 - G, Y2 + G, 0), (SX1 - G, B, 0), (L, B, RAD)],
               grad=([(0, "#35383F"), (1, "#555869")], (L, 0), (SX1, 0))),
    "br": dict(pts=[(SX2 + G, Y2 + G, 0), (R, Y2 + G, 0), (R, B, RAD), (SX2 + G, B, 0)],
               grad=([(0, "#6C7083"), (1, "#8C90AE")], (SX2, 0), (R, 0))),
}
FACE_Y = (T + Y1 - G) / 2  # centre of the top bar = the mascot's "visor"


def piece(name, offset=None, scale=None, rot=None, opacity=100):
    d = PIECES[name]
    xs = [p[0] for p in d["pts"]]; ys = [p[1] for p in d["pts"]]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    pts = [(x - cx, y - cy, r) for x, y, r in d["pts"]]
    stops, s, e = d["grad"]
    shapes = [rounded_poly(pts),
              stroke("#E4E7F7", 7, o=22),
              gfill(stops, (s[0] - cx, s[1] - cy), (e[0] - cx, e[1] - cy))]
    t = {"p": offset if offset is not None else [cx, cy]}
    if isinstance(offset, list) and offset and isinstance(offset[0], tuple):
        t["p"] = kf(*[(k[0], [cx + k[1][0], cy + k[1][1]]) + tuple(k[2:]) for k in offset])
    if scale is not None:
        t["s"] = scale
    if rot is not None:
        t["r"] = rot
    t["o"] = opacity
    return group(shapes, nm=name, **t)


# ---------------------------------------------------------------- faces (drawn on the top bar)
def eyes_normal(blink=(), o=100):
    """blink: frames at which to blink."""
    keys = [(0, [100, 100])]
    for b in blink:
        keys += [(b, [100, 100]), (b + 5, [100, 8]), (b + 11, [100, 100])]
    keys.append((OP, [100, 100]))
    s = kf(*keys) if blink else [100, 100]
    eye = lambda x: group([rect(104, 178, 52), fill(WHITE)], p=[x, 0])
    return group([eye(-215), eye(215)], nm="eyes", p=[0, FACE_Y], s=s, o=o)


def eyes_happy(o=100):
    arc = lambda x: group([path([[-78, 38], [0, -40], [78, 38]], closed=False),
                           stroke(WHITE, 46, lc=2, lj=2)], p=[x, 0])
    return group([arc(-215), arc(215)], nm="happy", p=[0, FACE_Y], o=o)


def eyes_shock(o=100, pupil_p=None):
    def eye(x):
        pup = group([ellipse(70, 70), fill(INK)], p=pupil_p or [0, 0])
        return group([pup, ellipse(190, 190), fill(WHITE)], p=[x, 0])
    return group([eye(-215), eye(215)], nm="shock", p=[0, FACE_Y], o=o)


def hold_visible(on_ranges):
    """Opacity keys that show a group only inside [(start, end), ...]."""
    keys, t_prev = [], None
    state0 = 100 if on_ranges and on_ranges[0][0] == 0 else 0
    keys.append((0, state0, "hold"))
    for a, b in on_ranges:
        if a > 0:
            keys.append((a, 100, "hold"))
        keys.append((b, 0, "hold"))
    keys.append((OP, keys[-1][1]))
    # deduplicate equal times
    out = {}
    for k in keys:
        out[k[0]] = k
    return kf(*sorted(out.values()))


def mascot(face, nm="mascot", base=(256, 340), scale=26, p=None, r=None, s=None, pieces=None):
    """Logo-mascot layer. Anchor = bottom centre of the logo."""
    items = list(face) + (pieces or [piece("top"), piece("mid"), piece("bl"), piece("br")])
    kw = dict(p=p if p is not None else base, a=(0, B), s=s if s is not None else (scale, scale))
    if r is not None:
        kw["r"] = r
    return layer([group(items, nm="logo")], nm=nm, **kw)


def label(s, size, y, color=WHITE, letter_anim=None, tracking=0.0, nm="label", x=256, **kw):
    shapes, _ = text(s, size, color=color, tracking=tracking, letter_anim=letter_anim)
    return layer(shapes, nm=nm, p=(x, y), **kw)


def letter_jump(start, step=5, height=16, dur=22, cycles=(0,)):
    def f(i, n, base):
        keys = [(0, base)]
        for c in cycles:
            t0 = start + c + i * step
            keys += [(t0, base, OUT), (t0 + dur * 0.45, [base[0], base[1] - height], IN),
                     (t0 + dur, base)]
        keys.append((OP, base))
        return {"p": kf(*keys)}
    return f


def letter_pop(start, step=6, dur=18, peak=128):
    def f(i, n, base):
        t0 = start + i * step
        return {"s": kf((0, [100, 100]), (t0, [100, 100], OUT), (t0 + dur * 0.4, [peak, peak]),
                        (t0 + dur, [100, 100]), (OP, [100, 100]))}
    return f


def letter_shake(amp=5, every=4):
    def f(i, n, base):
        keys = []
        for t in range(0, OP + 1, every):
            k = (t // every + i) % 4
            dx = [0, amp, 0, -amp][k]
            dy = [amp * 0.6, 0, -amp * 0.6, 0][k]
            keys.append((t, [base[0] + dx, base[1] + dy], LIN))
        return {"p": kf(*keys)}
    return f


def streak(starts, draw=14, lag=8):
    """Trim-path that draws a stroke on and then wipes it off, once per start frame."""
    e_keys, s_keys = [(0, 0, "hold")], [(0, 0, "hold")]
    for c0 in starts:
        e_keys += [(c0, 0, EASE), (c0 + draw, 100, "hold")]
        s_keys += [(c0, 0, EASE), (c0 + lag, 0, EASE), (c0 + lag + draw, 100, "hold")]
    e_keys.append((OP, 0)); s_keys.append((OP, 0))
    dd = lambda ks: sorted({k[0]: k for k in ks}.values())
    return {"ty": "tm", "s": kf(*dd(s_keys)), "e": kf(*dd(e_keys)), "o": {"a": 0, "k": 0}, "m": 1}


# ---------------------------------------------------------------- stickers
def hello():
    """👋 Привет: the mascot waves (rocks) with happy eyes, then blinks."""
    rock = kf((0, 0), (16, -10), (32, 8), (48, -10), (64, 8), (82, 0, "hold"), (OP, 0))
    squash = kf((0, [26, 26]), (84, [26, 26], OUT), (92, [27.5, 24.5]), (104, [26, 26]), (OP, [26, 26]))
    face = [eyes_happy(o=hold_visible([(0, 90)])),
            eyes_normal(blink=(128,), o=hold_visible([(90, OP)]))]
    m = mascot(face, r=rock, s=squash, p=(256, 330))
    # wave marks next to the head
    marks = []
    for n, (rad, delay) in enumerate([(34, 0), (58, 6)]):
        arc = path([[0, -rad], [rad, 0], [0, rad]], [[0, 0], [0, -rad * 0.55], [rad * 0.55, 0]],
                   [[rad * 0.55, 0], [0, rad * 0.55], [0, 0]], closed=False)
        marks.append(group([arc, streak([6 + delay, 40 + delay], draw=14, lag=10), stroke(LAV, 11)],
                           nm=f"mark{n}"))
    wave = layer(marks, nm="wave", p=(410, 120), r=-20)
    txt = label("ПРИВЕТ!", 74, 430, letter_anim=letter_jump(8, cycles=(0, 34)))
    return animation([wave, m, txt], "hello")


def cool():
    """🆒 Cool: sunglasses drop on, glint, fly off."""
    def lens(x):
        glint = group([path([[-70, 45], [10, -45]], closed=False),
                       {"ty": "tm", "s": kf((0, 0), (58, 0), (78, 100), (OP, 100)),
                        "e": kf((0, 0), (50, 0), (70, 100), (OP, 100)), "o": {"a": 0, "k": 0}, "m": 1},
                       stroke(WHITE, 26, o=85)])
        return group([glint, rect(330, 200, 70), stroke(LAV, 16), fill("#07080B")], p=[x, 0])
    bridge = group([rect(150, 34, 12), fill("#07080B")], p=[0, -40])
    gp = kf((0, [0, FACE_Y - 900]), (6, [0, FACE_Y - 900], BACK), (28, [0, FACE_Y]),
            (150, [0, FACE_Y], IN), (170, [0, FACE_Y - 900]), (OP, [0, FACE_Y - 900]))
    go = kf((0, 0), (6, 0), (14, 100), (160, 100), (170, 0), (OP, 0))
    glasses = group([lens(-215), lens(215), bridge], nm="glasses", p=gp, o=go)
    bob = kf((0, [256, 336]), (90, [256, 326]), (OP, [256, 336]))
    m = mascot([glasses, eyes_normal(blink=(170,))], p=bob)
    txt = label("COOL", 104, 432, letter_anim=letter_pop(26, step=7))
    return animation([m, txt], "cool")


def speed():
    """⚡ Выбирай скорость: mascot rushes right with speed lines and a bolt."""
    lines = []
    for n, (y, x0, length, phase) in enumerate([(130, 135, 100, 0), (185, 120, 110, 12), (240, 135, 95, 5),
                                                (295, 115, 100, 18), (330, 140, 80, 9)]):
        lines.append(group([path([[x0, y], [x0 - length, y]], closed=False),
                            streak(range(phase, OP - 20, 30), draw=14, lag=8),
                            stroke(LAV, 12, o=90)], nm=f"line{n}"))
    lines_l = layer(lines, nm="lines", p=(0, 0), a=(0, 0))
    jit = []
    for t in range(0, OP + 1, 6):
        k = (t // 6) % 4
        jit.append((t, [292 + [0, 3, 0, -3][k], 326 + [0, -2, 0, 2][k]], LIN))
    m = mascot([eyes_normal(blink=(100,))], p=kf(*jit), r=7, s=(24, 24))
    bolt_pts = [(30, -90), (-40, 10), (0, 10), (-25, 90), (45, -15), (5, -15)]
    bolt = layer([group([poly(bolt_pts), stroke(INK, 10), fill("#FFD84D")])], nm="bolt", p=(440, 108),
                 s=kf((0, [85, 85]), (8, [100, 100]), (16, [85, 85]), (60, [85, 85]), (68, [100, 100]),
                      (76, [85, 85]), (120, [85, 85]), (128, [100, 100]), (136, [85, 85]), (OP, [85, 85])),
                 r=12)
    t1 = label("ВЫБИРАЙ", 56, 408, nm="t1")
    t2 = label("СКОРОСТЬ", 56, 468, nm="t2")
    for t in (t1, t2):
        for g in t["shapes"]:
            g["it"][-1]["sk"] = {"a": 0, "k": -12}
            g["it"][-1]["sa"] = {"a": 0, "k": 0}
    return animation([lines_l, m, bolt, t1, t2], "speed")


def candles(colors, heights, xs, bottom, grow_at, shrink_at, step=8, falling=False):
    groups = []
    for n, (x, h) in enumerate(zip(xs, heights)):
        t0 = grow_at + n * step
        sy = kf((0, [100, 0]), (t0, [100, 0], BACK), (t0 + 18, [100, 100]), (shrink_at, [100, 100], IN),
                (shrink_at + 16, [100, 0]), (OP, [100, 0]))
        body = group([rect(46, h, 8, p=(0, -h / 2)), stroke(INK, 8), fill(colors)])
        wick = group([rect(9, h + 44, 4, p=(0, -h / 2)), fill(colors)])
        groups.append(group([body, wick], nm=f"c{n}", p=[x, bottom], s=sy))
    return groups


def pump():
    """🚀 Памп: green candles grow, mascot jumps for joy."""
    cs = candles(GREEN, [60, 105, 150, 205], [300, 356, 412, 468], 345, 6, 150)
    arrow = group([poly([(0, -40), (36, 6), (12, 6), (12, 40), (-12, 40), (-12, 6), (-36, 6)]),
                   stroke(INK, 8), fill(GREEN)], nm="arrow",
                  p=kf((0, [468, 60]), (40, [468, 60]), (60, [468, 40]), (80, [468, 60]), (100, [468, 40]),
                       (120, [468, 60]), (OP, [468, 60])),
                  o=kf((0, 0), (36, 0), (46, 100), (148, 100), (156, 0), (OP, 0)))
    bg = layer(cs + [arrow], nm="chart", p=(0, 0))
    jump = kf((0, [140, 345]), (20, [140, 345], OUT), (36, [140, 290], IN), (52, [140, 345], OUT),
              (68, [140, 290], IN), (84, [140, 345]), (OP, [140, 345]))
    sq = kf((0, [21, 21]), (50, [21, 21]), (54, [23.5, 18.5]), (62, [21, 21]), (82, [21, 21]),
            (86, [23.5, 18.5]), (94, [21, 21]), (OP, [21, 21]))
    m = mascot([eyes_happy()], p=jump, s=sq)
    txt = label("ПАМП", 96, 440, color=GREEN, letter_anim=letter_jump(20, cycles=(0, 32), height=20))
    return animation([bg, m, txt], "pump")


def dump():
    """📉 Дамп: red candles, shocked shaking mascot, sweat drop."""
    cs = candles(RED, [205, 150, 105, 60], [300, 356, 412, 468], 345, 6, 150)
    bg = layer(cs, nm="chart", p=(0, 0))
    shake = []
    for t in range(0, OP + 1, 4):
        k = (t // 4) % 4
        shake.append((t, [-4, 0, 4, 0][k], LIN))
    m = mascot([eyes_shock(pupil_p=kf((0, [0, 0]), (40, [0, 0]), (50, [0, 50]), (OP, [0, 50])))],
               r=kf(*shake), p=(140, 345), s=(21, 21))
    drop = layer([group([path([[0, -30], [22, 8], [0, 30], [-22, 8]],
                              [[0, 0], [0, -14], [12, 0], [0, 12]], [[0, 14], [0, 12], [-12, 0], [0, -14]]),
                         stroke(INK, 6), fill("#7DD3FC")])], nm="drop",
                 p=kf((0, [238, 110]), (30, [238, 110], IN), (90, [246, 200]), (91, [238, 110], "hold"),
                      (120, [238, 110], IN), (OP, [246, 200])),
                 o=kf((0, 0), (25, 100), (80, 100), (90, 0, "hold"), (115, 0), (125, 100), (170, 100), (OP, 0)))
    txt = label("ДАМП", 96, 440, color=RED, letter_anim=letter_shake())
    return animation([bg, m, drop, txt], "dump")


def take():
    """💰 Тейк: coins rain down, mascot bounces happily."""
    coin_groups = []
    period = 90
    for n, (x, t0, size) in enumerate([(64, 0, 78), (170, 55, 66), (300, 25, 82), (448, 70, 70), (380, 40, 60), (120, 80, 58)]):
        y_top, y_bot = -50, 560
        v = (y_bot - y_top) / period
        y0 = y_top + v * ((0 - t0) % period)
        keys = [(0, [x, y0], LIN)]
        t = (period - ((0 - t0) % period)) % period or period
        while t < OP:
            keys += [(t, [x, y_bot], "hold"), (t + 1, [x, y_top], LIN)]
            t += period
        keys.append((OP, [x, y0]))
        spin = kf(*[(tt, [100 if (tt // 15 + n) % 2 == 0 else 45, 100]) for tt in range(0, OP + 1, 15)])
        dollar, _ = text("$", size * 0.55, color="#A8761C", outline=None)
        coin = group(dollar + [ellipse(size * 0.72, size * 0.72), stroke("#C9962B", 4),
                               ellipse(size, size), stroke(INK, 5), fill(GOLD)], nm=f"coin{n}", p=kf(*keys), s=spin)
        coin_groups.append(coin)
    coins = layer(coin_groups, nm="coins", p=(0, 0))
    hop = kf(*sum([[(c, [256, 340], OUT), (c + 15, [256, 312], IN)] for c in range(0, OP, 30)], []), (OP, [256, 340]))
    m = mascot([eyes_happy()], p=hop)
    txt = label("ТЕЙК!", 92, 438, color=GOLD, letter_anim=letter_pop(10, step=8))
    return animation([m, coins, txt], "take")


STICKERS = {
    "hello": ("👋", hello),
    "cool": ("🆒", cool),
    "speed": ("⚡", speed),
    "pump": ("🚀", pump),
    "dump": ("📉", dump),
    "take": ("💰", take),
}
