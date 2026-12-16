"""Colour variants of the approved pack: every colour of an emoji keeps its lightness and gets a light tint of
the target hue (silver parts get a whisper of colour, saturated parts a soft one).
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
TINTS = {"red": 356, "purple": 268, "blue": 218, "yellow": 46, "green": 150}   # hue, degrees


def recolor(rgb, hue):
    h, l, s = colorsys.rgb_to_hls(*rgb)
    if l < 0.04 or l > 0.985:                      # keep pure black / pure white
        return list(rgb)
    s2 = min(0.62, 0.16 + 0.42 * s)                # light tint: never louder than the original
    return [round(c, 4) for c in colorsys.hls_to_rgb(hue / 360, l, s2)]


def _grad(k, p, hue):
    k = list(k)
    for n in range(p):
        k[n * 4 + 1:n * 4 + 4] = recolor(k[n * 4 + 1:n * 4 + 4], hue)
    return k


def walk(o, hue):
    if isinstance(o, dict):
        ty = o.get("ty")
        if ty in ("fl", "st") and "c" in o:
            c = o["c"]
            if c.get("a"):
                for key in c["k"]:
                    for f in ("s", "e"):
                        if f in key:
                            key[f] = recolor(key[f][:3], hue) + key[f][3:]
            else:
                c["k"] = recolor(c["k"][:3], hue) + c["k"][3:]
        if ty in ("gf", "gs") and "g" in o:
            g, p = o["g"], o["g"]["p"]
            if g["k"].get("a"):
                for key in g["k"]["k"]:
                    for f in ("s", "e"):
                        if f in key:
                            key[f] = _grad(key[f], p, hue)
            else:
                g["k"]["k"] = _grad(g["k"]["k"], p, hue)
        for v in o.values():
            walk(v, hue)
    elif isinstance(o, list):
        for v in o:
            walk(v, hue)


def main():
    dst = os.path.join(OUT, "tints")
    os.makedirs(dst, exist_ok=True)
    for name, src in EMOJI.items():
        base = json.load(open(os.path.join(OUT, src + ".json")))
        for tint, hue in TINTS.items():
            a = copy.deepcopy(base)
            walk(a, hue)
            a["nm"] = f"{name}-{tint}"
            size = dump(a, os.path.join(dst, f"{name}-{tint}.json"), os.path.join(dst, f"{name}-{tint}.tgs"))
            print(f"{name}-{tint:7s} {size / 1024:5.1f} KB {'OK' if size <= 65536 else 'TOO BIG'}")


if __name__ == "__main__":
    main()
