"""Shared Secret Terminal emoji style: flat logo gradients + metallic 3D extrusion + bevel."""
from lottie import fill, gfill, group, gstroke, stroke

# logo tones
TOP = [(0, "#8E93AD"), (1, "#30333A")]      # dark top bar
MID = [(0, "#D0D3E7"), (1, "#8A8EAB")]      # light middle block
BL = [(0, "#35383F"), (1, "#555869")]       # bottom-left block
BR = [(0, "#6C7083"), (1, "#8C90AE")]       # bottom-right block
NEON = "#9A5BF0"


def _hex(c):
    return "#%02X%02X%02X" % tuple(c)


def block3d(shape, center, stops, g_start, g_end, depth=6, step=3, nm="block", **t):
    """shape: callable -> a fresh Lottie shape item in local coords (centre = 0,0).
    center: absolute position; g_start / g_end: gradient points in absolute coords."""
    cx, cy = center
    gs, ge = (g_start[0] - cx, g_start[1] - cy), (g_end[0] - cx, g_end[1] - cy)
    sides = []
    for i in range(depth, 0, -1):
        k = (i - 1) / max(depth - 1, 1)
        c0 = [int(0x6A + (0x2E - 0x6A) * k), int(0x6E + (0x30 - 0x6E) * k), int(0x84 + (0x3A - 0x84) * k)]
        c1 = [max(0, v - 0x22) for v in c0]
        sides.append(group([shape(), gfill([(0, _hex(c0)), (1, _hex(c1))], (-150, -150), (150, 150))],
                           nm=f"side{i}", p=[i * step, i * step]))
    sides.append(group([shape(), stroke("#0E0F13", 3, o=60)], nm="edge", p=[depth * step, depth * step]))
    bevel = gstroke([(0, "#FFFFFF"), (0.45, "#B9BDD6"), (1, "#202128")], (-150, -150), (150, 150), 8, o=85)
    gloss = gfill([(0, "#FFFFFF"), (1, stops[0][1])], (gs[0], gs[1] - 60), (gs[0] + 120, gs[1] + 140), o=30)
    face = group([shape(), bevel, gloss], nm="gloss")
    base = group([shape(), gfill(stops, gs, ge)], nm="face")
    t.setdefault("p", [cx, cy])
    return group([face, base] + sides, nm=nm, **t)
