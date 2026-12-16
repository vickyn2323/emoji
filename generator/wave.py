"""👋 Wave emoji: a hand built from logo-style 3D blocks; waves, then rests. Nothing disappears."""
from lottie import OP, animation, kf, layer, rect
from style import BR, MID, TOP, block3d

FW, FGAP = 46, 8                       # finger width, gap
PALM_L, PALM_R, PALM_T, PALM_B = 150, 358, 250, 432
FINGER_BOTTOM = PALM_T - FGAP
FINGER_TOPS = [96, 74, 92, 128]        # index, middle, ring, pinky


def _fingers():
    out = []
    for n, top in enumerate(FINGER_TOPS):
        x0 = PALM_L + n * (FW + FGAP)
        h = FINGER_BOTTOM - top
        c = (x0 + FW / 2, top + h / 2)
        out.append(block3d(lambda h=h: rect(FW, h, FW / 2), c, TOP, (0, 60), (0, FINGER_BOTTOM + 40), nm=f"finger{n}"))
    return out


def _palm():
    w, h = PALM_R - PALM_L, PALM_B - PALM_T
    c = ((PALM_L + PALM_R) / 2, (PALM_T + PALM_B) / 2)
    return block3d(lambda: rect(w, h, 46), c, MID, (0, PALM_T), (0, PALM_B), nm="palm")


def _thumb():
    return block3d(lambda: rect(50, 150, 25), (118, 318), BR, (60, 250), (170, 390), nm="thumb", r=-38)


def wave():
    rot = kf((0, 0), (14, -16), (30, 12), (46, -16), (62, 12), (80, 0, "hold"), (OP, 0))
    hand = layer([_palm()] + _fingers() + [_thumb()], nm="hand",
                 p=(287, 434), a=(254, 440), r=rot)
    return animation([hand], "wave")
