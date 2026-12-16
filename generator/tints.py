"""Colour variants of the approved pack: the illustration stays as approved; each part gets a saturated
coloured light from the lower right (like the red rim light on the channel covers), cool's neon takes the colour.
usage: python3 tints.py            -> out/tints/<emoji>-<tint>.json/.tgs"""
import colorsys
import copy
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lottie import dump  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "out")
EMOJI = {"bolt": "bolt2", "cool": "cool2", "like": "like", "gift": "gift", "profile": "profile"}
# saturated accent colours (the illustration itself stays silver; only the light gets the colour)
TINTS = {"red": "#FF2E45", "purple": "#9A4DFF", "blue": "#2E7BFF", "yellow": "#FFBE0B", "green": "#12D985"}
FADE = [0, 1, 0.25, 0.88, 0.5, 0.55, 0.75, 0.16, 1, 0]
SKIP = {"orderbook"}                  # cool's order book keeps its own bid/ask colours


def _rgb(h):
    h = h.lstrip("#")
    return [round(int(h[i:i + 2], 16) / 255, 4) for i in (0, 2, 4)]


def _static(prop):
    return prop.get("a", 0) == 0


def _is_base(it):
    """Main body fill of a part: a static linear gradient with several stops at full opacity."""
    return (it.get("ty") == "gf" and it.get("t") == 1 and it["g"]["p"] >= 4 and _static(it["o"])
            and it["o"]["k"] == 100 and _static(it["s"]) and _static(it["e"]))


def bases(o, acc):
    if isinstance(o, dict):
        if _is_base(o):
            acc += [o["s"]["k"], o["e"]["k"]]
        for v in o.values():
            bases(v, acc)
    elif isinstance(o, list):
        for v in o:
            bases(v, acc)
    return acc


LIGHT = {}


def rim_light(base_item, col, o=100):
    """One coloured light for the whole emoji, from the lower right (like the rim light on the covers)."""
    c, r = LIGHT["c"], LIGHT["r"]
    return {"ty": "gf", "o": {"a": 0, "k": o}, "r": 1, "t": 2, "s": {"a": 0, "k": c},
            "e": {"a": 0, "k": [c[0] + r, c[1]]}, "h": {"a": 0, "k": 0}, "a": {"a": 0, "k": 0},
            "g": {"p": 2, "k": {"a": 0, "k": [0] + col + [1] + col + FADE}}}


def neon(rgb, col):
    """cool's neon tube/glow: re-hue saturated purple strokes/fills to the accent colour."""
    h, l, s = colorsys.rgb_to_hls(*rgb)
    if s < 0.45 or l < 0.2:
        return list(rgb)
    th, tl, ts = colorsys.rgb_to_hls(*col)
    return [round(c, 4) for c in colorsys.hls_to_rgb(th, max(l, 0.55) if l < 0.9 else l, max(ts, 0.85))]


BOX = ("lid_top", "lid_r", "lid_l", "body_r", "body_l")    # gift: the box itself is the coloured part


def rehue(rgb, col):
    h, l, s = colorsys.rgb_to_hls(*rgb)
    th, _, _ = colorsys.rgb_to_hls(*col)
    return [round(c, 4) for c in colorsys.hls_to_rgb(th, l, min(1, s * 1.05))]


def paint(o, col):
    """Re-hue every colour inside o (keeps lightness and saturation)."""
    if isinstance(o, dict):
        if o.get("ty") in ("fl", "st") and _static(o["c"]):
            o["c"]["k"] = rehue(o["c"]["k"][:3], col) + o["c"]["k"][3:]
        if o.get("ty") in ("gf", "gs") and _static(o["g"]["k"]):
            k, p = o["g"]["k"]["k"], o["g"]["p"]
            for n in range(p):
                k[n * 4 + 1:n * 4 + 4] = rehue(k[n * 4 + 1:n * 4 + 4], col)
        for v in o.values():
            paint(v, col)
    elif isinstance(o, list):
        for v in o:
            paint(v, col)


def walk(o, col):
    if isinstance(o, dict):
        if o.get("nm") in SKIP:
            return
        if LIGHT.get("box") and str(o.get("nm", "")).startswith(BOX):
            paint(o, col)
        if o.get("ty") == "gr":
            it = o["it"]
            shapes = [x for x in it if x.get("ty") in ("sh", "rc", "el")]
            bases = [x for x in it if _is_base(x)]
            if shapes and bases:
                light = {"ty": "gr", "nm": "tint_light",
                         "it": copy.deepcopy(shapes) + [rim_light(bases[0], col), copy.deepcopy(it[-1])]}
                o["__light"] = light
        for k in ("fl", "st"):
            if LIGHT.get("neon") and o.get("ty") == k and _static(o["c"]):
                o["c"]["k"] = neon(o["c"]["k"][:3], col) + o["c"]["k"][3:]
        for v in list(o.values()):
            walk(v, col)
    elif isinstance(o, list):
        for v in o:
            walk(v, col)
        # put each part's coloured light right above its base group
        n = 0
        while n < len(o):
            x = o[n]
            if isinstance(x, dict) and "__light" in x:
                o.insert(n, x.pop("__light"))
                n += 1
            n += 1


def main():
    dst = os.path.join(OUT, "tints")
    os.makedirs(dst, exist_ok=True)
    for name, src in EMOJI.items():
        base = json.load(open(os.path.join(OUT, src + ".json")))
        for tint, hexcol in TINTS.items():
            a = copy.deepcopy(base)
            pts = bases(a, [])
            x0, y0 = min(p[0] for p in pts), min(p[1] for p in pts)
            x1, y1 = max(p[0] for p in pts), max(p[1] for p in pts)
            w, h = x1 - x0, y1 - y0
            LIGHT.update(c=[x1 + 0.05 * w, y1 + 0.02 * h], r=0.7 * max(w, h), neon=(name == "cool"),
                         box=(name == "gift"))
            if name == "bolt":                       # thin shape: bring the light closer, from the right
                LIGHT.update(c=[x1, y0 + 0.62 * h], r=0.95 * max(w, h))
            walk(a, _rgb(hexcol))
            a["nm"] = f"{name}-{tint}"
            size = dump(a, os.path.join(dst, f"{name}-{tint}.json"), os.path.join(dst, f"{name}-{tint}.tgs"))
            print(f"{name}-{tint:7s} {size / 1024:5.1f} KB {'OK' if size <= 65536 else 'TOO BIG'}")


if __name__ == "__main__":
    main()
