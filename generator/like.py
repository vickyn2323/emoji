"""👍 Thumbs up — illustration taken from the user's reference thumb.tgs (assets/thumb_shapes.json:
porcelain silhouette, four plump fingers, graphite thickness strokes, soft glows).
Our own animation: "order confirmed" — a short wind-up, a firm nod forward, soft settle, then a
white shine glides over the porcelain. The hand never disappears."""
import copy
import json
import os

from bolt2 import FADE
from lottie import OP, P, animation, group, kf, layer

SOFT = (0.42, 0, 0.58, 1)
HERE = os.path.dirname(os.path.abspath(__file__))
SHAPES = json.load(open(os.path.join(HERE, "assets", "thumb_shapes.json")))
SIL = SHAPES[34]["it"][0]           # whole-hand silhouette (local units ~7..155)


def shine(t0=70, dur=48, peak=70, radius=34):
    """White specular spot sliding from the thumb tip down across the fingers, clipped by the hand."""
    a, b = (40, -10), (150, 150)
    pos = kf((0, list(a), "hold"), (t0, list(a), SOFT), (t0 + dur, list(b), "hold"), (OP, list(a)))
    end = kf((0, [a[0] + radius, a[1]], "hold"), (t0, [a[0] + radius, a[1]], SOFT),
             (t0 + dur, [b[0] + radius, b[1]], "hold"), (OP, [a[0] + radius, a[1]]))
    op = kf((0, 0, "hold"), (t0, 0, SOFT), (t0 + dur * 0.4, peak, SOFT), (t0 + dur, 0, "hold"), (OP, 0))
    g = {"ty": "gf", "o": op, "r": 1, "t": 2, "s": pos, "e": end, "h": P(0), "a": P(0),
         "g": {"p": 2, "k": P([0, 1, 1, 1, 1, 1, 1, 1] + FADE)}}
    return group([copy.deepcopy(SIL), g], nm="shine")


def like():
    anchor, base = [25, 108], [105, 333]       # wrist pivot, as in the reference
    rot = kf((0, 0, SOFT), (8, 0, SOFT), (22, -5, SOFT), (36, 6, SOFT), (50, -2, SOFT),
             (62, 0.8, SOFT), (74, 0, SOFT), (OP, 0))
    pos = kf((0, base, SOFT), (8, base, SOFT), (22, [base[0], base[1] - 8], SOFT),
             (36, [base[0], base[1] + 4], SOFT), (52, base, SOFT), (OP, base))
    k = 277
    scl = kf((0, [k, k], SOFT), (8, [k, k], SOFT), (22, [k * 0.985, k * 1.02], SOFT),
             (36, [k * 1.025, k * 0.97], SOFT), (52, [k, k], SOFT), (OP, [k, k]))
    hand = layer([shine()] + copy.deepcopy(SHAPES), nm="Thumbs up", p=pos, a=anchor, r=rot, s=scl)
    return animation([hand], "like")
