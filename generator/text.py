"""Converts text to Lottie shape paths (Telegram stickers can't use text layers)."""
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont

from lottie import fill, group, path, stroke

FONT_PATH = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
_font = None


def font():
    global _font
    if _font is None:
        _font = TTFont(FONT_PATH)
    return _font


class _Pen(BasePen):
    def __init__(self, gs, xf):
        super().__init__(gs)
        self.xf = xf
        self.contours = []

    def _moveTo(self, p):
        self.cur = {"v": [self.xf(p)], "i": [[0, 0]], "o": [[0, 0]]}

    def _lineTo(self, p):
        c = self.cur
        c["v"].append(self.xf(p)); c["i"].append([0, 0]); c["o"].append([0, 0])

    def _curveToOne(self, p1, p2, p3):
        c = self.cur
        last = c["v"][-1]
        a, b, e = self.xf(p1), self.xf(p2), self.xf(p3)
        c["o"][-1] = [a[0] - last[0], a[1] - last[1]]
        c["v"].append(e); c["i"].append([b[0] - e[0], b[1] - e[1]]); c["o"].append([0, 0])

    def _closePath(self):
        c = self.cur
        if len(c["v"]) > 1 and abs(c["v"][-1][0] - c["v"][0][0]) < 1e-6 and abs(c["v"][-1][1] - c["v"][0][1]) < 1e-6:
            c["i"][0] = c["i"][-1]
            c["v"].pop(); c["i"].pop(); c["o"].pop()
        self.contours.append(c)

    _endPath = _closePath


def glyph_paths(s, size, tracking=0.0):
    """Returns (list of per-letter contour lists, total width, letter centers). Baseline-centred at 0."""
    f = font()
    upm = f["head"].unitsPerEm
    sc = size / upm
    cmap = f.getBestCmap()
    gs = f.getGlyphSet()
    hmtx = f["hmtx"]
    letters, x = [], 0.0
    for ch in s:
        gname = cmap.get(ord(ch))
        adv = hmtx[gname][0] * sc
        if ch != " ":
            x0 = x
            pen = _Pen(gs, lambda p, x0=x0: [round(p[0] * sc + x0, 1), round(-p[1] * sc, 1)])
            gs[gname].draw(pen)
            letters.append((pen.contours, x0 + adv / 2))
        x += adv + tracking * size
    width = x - tracking * size
    return letters, width


def text(s, size, color="#F1F2FA", outline="#0B0C10", outline_w=None, tracking=0.0,
         cap_center=True, letter_anim=None):
    """Text group centred at (0,0). letter_anim(i, n) -> dict(p=..., s=..., r=...) for per-letter groups."""
    letters, width = glyph_paths(s, size, tracking)
    cap = 0.727 * size  # Inter cap height
    dy = cap / 2 if cap_center else 0
    ow = outline_w if outline_w is not None else size * 0.22
    fills, outs = [], []
    n = len(letters)
    for idx, (contours, cx) in enumerate(letters):
        shapes = [path([[v[0] - cx, v[1] + dy] for v in c["v"]], c["i"], c["o"]) for c in contours]
        t = {"p": [cx - width / 2, 0]}
        if letter_anim:
            t.update(letter_anim(idx, n, [cx - width / 2, 0]))
        fills.append(group(shapes + [fill(color)], nm=f"ch{idx}", **t))
        if outline:
            outs.append(group(shapes + [stroke(outline, ow)], nm=f"o{idx}", **t))
    # outlines go under all fills so neighbouring letters never overlap
    return [group(fills, nm="fill")] + ([group(outs, nm="outline")] if outs else []), width
