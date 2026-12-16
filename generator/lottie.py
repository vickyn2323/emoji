"""Minimal Lottie / Telegram .tgs builder (shape layers only — what rlottie supports)."""
import gzip
import json
import math

FR = 60
OP = 180  # 3 s at 60 fps (Telegram max)
W = H = 512

EASE = (0.33, 0, 0.67, 1)
OUT = (0.15, 0.6, 0.25, 1)
IN = (0.5, 0, 0.85, 0.4)
BACK = (0.3, 0, 0.35, 1.45)  # overshoot
LIN = (0, 0, 1, 1)


def hexc(h, a=1.0):
    h = h.lstrip("#")
    return [round(int(h[i:i + 2], 16) / 255, 4) for i in (0, 2, 4)] + [a]


def _as_list(v):
    return v if isinstance(v, list) else [v]


def kf(*keys):
    """kf((t, value[, ease]), ...) -> animated property. ease applies to the segment after that key.
    ease may be 'hold'."""
    out = []
    for n, key in enumerate(keys):
        t, v = key[0], key[1]
        e = key[2] if len(key) > 2 else EASE
        k = {"t": t, "s": _as_list(v)}
        if n < len(keys) - 1:
            if e == "hold":
                k["h"] = 1
            else:
                k["o"] = {"x": [e[0]], "y": [e[1]]}
                k["i"] = {"x": [e[2]], "y": [e[3]]}
        out.append(k)
    return {"a": 1, "k": out}


def P(v):
    return v if isinstance(v, dict) else {"a": 0, "k": v}


def _pad3(v):
    if isinstance(v, dict):
        if v.get("a") == 1:
            for k in v["k"]:
                if len(k["s"]) == 2:
                    k["s"] = k["s"] + [0]
            return v
        v = v["k"]
    return {"a": 0, "k": (v + [0]) if len(v) == 2 else v}


def tr(p=(0, 0), a=(0, 0), s=(100, 100), r=0, o=100, sk=0, sa=0):
    return {"ty": "tr", "p": P(list(p) if not isinstance(p, dict) else p),
            "a": P(list(a) if not isinstance(a, dict) else a),
            "s": P(list(s) if not isinstance(s, dict) else s),
            "r": P(r), "o": P(o), "sk": P(sk), "sa": P(sa)}


def group(items, nm="g", **t):
    return {"ty": "gr", "nm": nm, "it": list(items) + [tr(**t)]}


def path(v, i=None, o=None, closed=True):
    z = [[0, 0] for _ in v]
    return {"ty": "sh", "ks": {"a": 0, "k": {"v": v, "i": i or z, "o": o or [x[:] for x in z], "c": closed}}}


def poly(points, closed=True):
    return path([list(p) for p in points], closed=closed)


def rect(w, h, r=0, p=(0, 0)):
    return {"ty": "rc", "d": 1, "p": P(list(p) if not isinstance(p, dict) else p),
            "s": P([w, h] if not isinstance(w, dict) else w), "r": P(r)}


def ellipse(w, h, p=(0, 0)):
    return {"ty": "el", "d": 1, "p": P(list(p)), "s": P([w, h] if not isinstance(w, dict) else w)}


def fill(c, o=100):
    return {"ty": "fl", "c": P(hexc(c) if isinstance(c, str) else c), "o": P(o), "r": 1}


def stroke(c, w, o=100, lc=2, lj=2):
    return {"ty": "st", "c": P(hexc(c) if isinstance(c, str) else c), "o": P(o), "w": P(w),
            "lc": lc, "lj": lj, "ml": 4}


def gfill(stops, s, e, o=100):
    g = []
    for off, col in stops:
        g += [off] + hexc(col)[:3]
    return {"ty": "gf", "o": P(o), "r": 1, "s": P(list(s)), "e": P(list(e)), "t": 1,
            "g": {"p": len(stops), "k": P(g)}}


def gstroke(stops, s, e, w, o=100, lc=2, lj=2):
    """Gradient stroke. stops: [(offset, hex), ...]"""
    g = []
    for off, col in stops:
        g += [off] + hexc(col)[:3]
    return {"ty": "gs", "o": P(o), "w": P(w), "s": P(list(s)), "e": P(list(e)), "t": 1,
            "g": {"p": len(stops), "k": P(g)}, "lc": lc, "lj": lj, "ml": 4}


def trim(s=0, e=100, o=0):
    return {"ty": "tm", "s": P(s), "e": P(e), "o": P(o), "m": 1}


def rounded_poly(pts, k=0.5523):
    """pts: [(x, y, radius), ...] clockwise. Returns closed bezier path."""
    v, ii, oo = [], [], []
    n = len(pts)
    for idx in range(n):
        x, y, r = pts[idx]
        if not r:
            v.append([x, y]); ii.append([0, 0]); oo.append([0, 0]); continue
        ax, ay, _ = pts[idx - 1]
        bx, by, _ = pts[(idx + 1) % n]
        da = math.hypot(ax - x, ay - y); db = math.hypot(bx - x, by - y)
        p1 = (x + (ax - x) / da * r, y + (ay - y) / da * r)
        p2 = (x + (bx - x) / db * r, y + (by - y) / db * r)
        v.append(list(p1)); ii.append([0, 0]); oo.append([(x - p1[0]) * k, (y - p1[1]) * k])
        v.append(list(p2)); ii.append([(x - p2[0]) * k, (y - p2[1]) * k]); oo.append([0, 0])
    return path(v, ii, oo)


def layer(shapes, nm="layer", p=(256, 256), a=(0, 0), s=(100, 100), r=0, o=100, ip=0, op=OP):
    def q(v):
        return v if isinstance(v, dict) else list(v)
    return {"ddd": 0, "ty": 4, "nm": nm, "sr": 1, "ao": 0, "bm": 0, "ip": ip, "op": op, "st": 0,
            "ks": {"p": _pad3(q(p)), "a": _pad3(q(a)), "s": _pad3(q(s) if not isinstance(s, dict) else s),
                   "r": P(r), "o": P(o)},
            "shapes": shapes}


def animation(layers_bottom_to_top, nm="sticker"):
    layers = list(reversed(layers_bottom_to_top))
    for n, l in enumerate(layers, 1):
        l["ind"] = n
    return {"tgs": 1, "v": "5.7.4", "fr": FR, "ip": 0, "op": OP, "w": W, "h": H, "nm": nm,
            "ddd": 0, "assets": [], "layers": layers}


def _round(o):
    if isinstance(o, float):
        r = round(o, 2)
        return int(r) if r == int(r) else r
    if isinstance(o, list):
        return [_round(x) for x in o]
    if isinstance(o, dict):
        return {k: _round(v) for k, v in o.items()}
    return o


def dump(anim, json_path, tgs_path):
    data = json.dumps(_round(anim), separators=(",", ":"), ensure_ascii=False)
    with open(json_path, "w", encoding="utf-8") as f:
        f.write(data)
    with gzip.open(tgs_path, "wb", compresslevel=9) as f:
        f.write(data.encode("utf-8"))
    import os
    return os.path.getsize(tgs_path)
