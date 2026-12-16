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


CHARGE = "#A487FF"  # brand neon, softened
SPINE = [(40, -165), (62, -40), (0, 80), (-30, 172)]   # top arm -> corner -> tip


def charge(starts, dur=28, radius=78):
    """A bright discharge highlight running down the bolt (clipped by the silhouette)."""
    seg = dur / (len(SPINE) - 1)
    pos, op = [(0, list(SPINE[0]), "hold")], [(0, 0, "hold")]
    for t0 in starts:
        for n, pt in enumerate(SPINE):
            pos.append((t0 + n * seg, list(pt), (0.45, 0, 0.55, 1)))
        pos.append((t0 + dur + 10, list(SPINE[-1]), "hold"))
        pos.append((t0 + dur + 11, list(SPINE[0]), "hold"))
        op += [(t0, 0, EASE_REF), (t0 + 6, 70, EASE_REF), (t0 + dur - 2, 70, EASE_REF), (t0 + dur + 10, 0, "hold")]
    pos.append((OP, list(SPINE[0]))); op.append((OP, 0))
    dd = lambda ks: sorted({round(k[0], 2): k for k in ks}.values())
    pk = kf(*dd(pos))
    ek = kf(*[(k[0], [k[1][0] + radius, k[1][1]]) + k[2:] for k in dd(pos)])
    g = {"ty": "gf", "o": kf(*dd(op)), "r": 1, "t": 2, "s": pk, "e": ek, "h": P(0), "a": P(0),
         "g": {"p": 2, "k": P([0] + _rgb(CHARGE) + [1] + _rgb(CHARGE) + FADE)}}
    return group([sil(), g], nm="charge")


def bolt2():
    hits = (12, 70)
    keys = [(0, [100, 100], EASE_REF)]
    for t0 in hits:
        hit = t0 + 28
        keys += [(hit - 4, [100, 100], EASE_REF), (hit + 4, [104, 95], EASE_REF),
                 (hit + 14, [98.5, 101.5], EASE_REF), (hit + 26, [100, 100], EASE_REF)]
    keys.append((OP, [100, 100]))
    body = layer([charge(hits)] + bolt_groups(), nm="Bolt", p=(262, 422), a=(0, 172), s=kf(*keys))
    return animation([body], "bolt")
