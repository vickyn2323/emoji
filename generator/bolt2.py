"""⚡ v2 — built with the same technique as the approved reference wave.tgs:
one rounded silhouette, 6-stop base gradient, light gradient rim, two dark graphite rims shifted down
for thickness, soft radial highlights with opacity falloff, stacked translucent strips for volume,
echo arcs, and the reference timing/easing. Nothing disappears."""
from lottie import P, OP, animation, group, kf, layer, path, rounded_poly

EASE_REF = (0.38, 0, 0.62, 1)
FADE = [0, 1, 0.25, 0.88, 0.5, 0.55, 0.75, 0.16, 1, 0]   # radial opacity falloff from the reference


def _rgb(h):
    h = h.lstrip("#")
    return [round(int(h[i:i + 2], 16) / 255, 4) for i in (0, 2, 4)]


def _grad(stops):
    k = []
    for off, col in stops:
        k += [off] + _rgb(col)
    return {"p": len(stops), "k": P(k)}


def lin_fill(stops, s, e, o=100):
    return {"ty": "gf", "o": P(o), "r": 1, "s": P(list(s)), "e": P(list(e)), "t": 1, "g": _grad(stops)}


def lin_stroke(stops, s, e, w, o=100):
    return {"ty": "gs", "o": P(o), "w": P(w), "s": P(list(s)), "e": P(list(e)), "t": 1, "g": _grad(stops),
            "lc": 2, "lj": 2, "ml": 4}


def glow(center, radius, color, o):
    """Soft radial spot: solid colour fading to transparent (reference opacity curve)."""
    c = _rgb(color)
    return {"ty": "gf", "o": P(o), "r": 1, "t": 2, "s": P(list(center)), "e": P([center[0] + radius, center[1]]),
            "h": P(0), "a": P(0), "g": {"p": 2, "k": P([0] + c + [1] + c + FADE)}}


# reference palettes
BASE = [(0, "#D2D9EE"), (0.2, "#E9EDFC"), (0.4, "#D0D5EA"), (0.6, "#A7AECA"), (0.8, "#858DA9"), (1, "#555D79")]
RIM = [(0, "#FAFDFF"), (0.25, "#E5ECFF"), (0.5, "#AAB4D1"), (0.75, "#68728F"), (1, "#454B60")]
DEPTH = [(0, "#353947"), (0.25, "#646B82"), (0.5, "#383D51"), (0.75, "#272D3B"), (1, "#53596F")]
STRIP = [(0, "#BBC5E0"), (0.143, "#F7F9FF"), (0.286, "#EEF2FF"), (0.429, "#DDE3F6"), (0.571, "#CDD4EA"),
         (0.714, "#B7BED8"), (0.857, "#979FBD"), (1, "#717B9A")]
ECHO = [(0, "#B3CCE6"), (0.5, "#80808F"), (1, "#4D6680")]

# ⚡ silhouette (local coords, centre ~0,0), clockwise, with corner radii
A, B, C, D, E, F, G = (-22, -200), (104, -200), (34, -48), (118, -48), (-40, 206), (14, 22), (-108, 22)
SIL_PTS = [(*A, 28), (*B, 24), (*C, 10), (*D, 20), (*E, 18), (*F, 10), (*G, 20)]


def sil():
    return rounded_poly(SIL_PTS)


def _x_on(p, q, y):
    return p[0] + (q[0] - p[0]) * (y - p[1]) / (q[1] - p[1])


def strips(top_y, bottoms, left, right, inset=16, sh=None):
    """Stacked translucent quads sharing a top edge (reference 'finger' shading)."""
    out = []
    tl, tr_ = left(top_y) + inset, right(top_y) - inset
    s = sh or (tl, top_y)
    for by in bottoms:
        bl, br = left(by) + inset, right(by) - inset
        if br - bl < 6:
            continue
        out.append(group([path([[tl, top_y], [tr_, top_y], [br, by], [bl, by]]),
                          lin_fill(STRIP, s, (tr_, top_y + 8), o=14)], nm="strip"))
    return out


def bolt_groups():
    # upper arm: between edge A->G (left) and B->C (right)
    upper = strips(-188, range(-150, -26, 9), lambda y: _x_on(A, G, y), lambda y: _x_on(B, C, y), inset=5)
    # lower wedge: between C->F / F->E (left) and D->E (right)
    lower_left = lambda y: _x_on(C, F, y) if y < F[1] else _x_on(F, E, y)
    lower = strips(-40, range(10, 160, 13), lower_left, lambda y: _x_on(D, E, y), inset=6)
    hi = [
        group([sil(), glow((10, -170), 30, "#FFFFFF", 85)], nm="tip_hi"),
        group([sil(), glow((60, -36), 26, "#FFFFFF", 80)], nm="corner_hi"),
    ]
    spots = [
        group([sil(), glow((-60, -110), 34, "#FFFFFF", 71)], nm="hi1"),
        group([sil(), glow((-40, -60), 58, "#FAFCFF", 65)], nm="hi2"),
        group([sil(), glow((10, 10), 48, "#7C86A9", 45)], nm="shade1"),
        group([sil(), glow((70, -20), 49, "#EBEEFF", 26)], nm="hi3"),
        group([sil(), glow((-30, -120), 60, "#FFFFFF", 78)], nm="hi4"),
        group([sil(), glow((-15, 110), 90, "#F7FAFF", 65)], nm="hi5"),
        group([sil(), glow((30, 60), 94, "#747C9E", 22)], nm="shade2"),
        group([sil(), glow((-20, -40), 150, "#FFFFFF", 55)], nm="hi6"),
    ]
    base = group([sil(), lin_fill(BASE, (-90, -200), (90, 120))], nm="base")
    rim = group([sil(), lin_stroke(RIM, (-120, -190), (115, 40), 14)], nm="rim")
    depth = [group([sil(), lin_stroke(DEPTH, (-150, 0), (120, 0), 14)], nm=f"depth{n}", p=p)
             for n, p in enumerate([[1.5, 8], [3, 16]])]
    return hi + upper + lower + spots + [base, rim] + depth


def shine(sweeps, radius=120):
    """White specular sweep across the metal (clipped by the silhouette)."""
    start, end = (-150, -230), (150, 220)
    pos, op = [(0, list(start), "hold")], [(0, 0, "hold")]
    for t0, dur, peak in sweeps:
        pos += [(t0, list(start), EASE_REF), (t0 + dur, list(end), "hold")]
        op += [(t0, 0, EASE_REF), (t0 + dur * 0.35, peak, EASE_REF), (t0 + dur, 0, "hold")]
    pos.append((OP, list(start))); op.append((OP, 0))
    ek = kf(*[(k[0], [k[1][0] + radius, k[1][1]]) + k[2:] for k in pos])
    g = {"ty": "gf", "o": kf(*op), "r": 1, "t": 2, "s": kf(*pos), "e": ek, "h": P(0), "a": P(0),
         "g": {"p": 2, "k": P([0, 1, 1, 1, 1, 1, 1, 1] + FADE)}}
    return group([sil(), g], nm="shine")


def _jitter(t0, t1, amp, step=3, base=0.0):
    out, n = [], 0
    for t in range(t0, t1, step):
        a = amp * (1 - (t - t0) / (t1 - t0))
        out.append((t, base + (a if n % 2 == 0 else -a), (0.3, 0, 0.7, 1)))
        n += 1
    return out


SNAP = (0.55, 0, 0.9, 0.6)    # accelerate into the slam
OUTQ = (0.1, 0.6, 0.3, 1)     # fast settle


def bolt2():
    X, Y = 256, 442
    pos = kf((0, [X, Y]), (10, [X, Y], EASE_REF), (20, [X, Y - 40], SNAP), (26, [X, Y + 4], OUTQ),
             (32, [X, Y]),
             *[(t, [X + v, Y], (0.3, 0, 0.7, 1)) for t, v, _ in _jitter(32, 56, 7)],
             (56, [X, Y]), (100, [X, Y], EASE_REF), (110, [X, Y - 30], SNAP), (115, [X, Y + 3], OUTQ),
             (120, [X, Y]), *[(t, [X + v, Y], (0.3, 0, 0.7, 1)) for t, v, _ in _jitter(120, 138, 4)],
             (138, [X, Y]), (OP, [X, Y]))
    scl = kf((0, [88, 88]), (10, [88, 88], EASE_REF), (20, [81.8, 96.8], SNAP), (26, [102.1, 73.9], OUTQ),
             (33, [83.6, 93.3]), (41, [90.6, 85.4]), (50, [88, 88]), (100, [88, 88], EASE_REF),
             (110, [84.5, 92.4], SNAP), (115, [95.9, 80.1], OUTQ), (122, [86.2, 90.6]), (132, [88, 88]), (OP, [88, 88]))
    rot = kf((0, 0), (10, 0, EASE_REF), (20, -9, SNAP), (26, 4, OUTQ), *_jitter(30, 56, 5),
             (56, 0), (100, 0, EASE_REF), (110, -5, SNAP), (115, 2, OUTQ), *_jitter(118, 138, 3), (138, 0), (OP, 0))
    body = layer([shine([(24, 30, 95), (114, 26, 70)])] + bolt_groups(), nm="Bolt",
                 p=pos, a=(0, 206), s=scl, r=rot)
    return animation([body], "bolt")
