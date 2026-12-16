"""Builds every sticker into out/<name>.tgs (+ .json for previewing)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lottie import dump  # noqa: E402
from stickers import STICKERS  # noqa: E402
from bolt import bolt  # noqa: E402
from wave import wave  # noqa: E402
from bolt2 import bolt2  # noqa: E402
from cool2 import cool2  # noqa: E402
from like import like  # noqa: E402
from gift import gift  # noqa: E402
from person import profile  # noqa: E402
from socials import instagram, telegram, xlogo, youtube  # noqa: E402
from live import live_badge, live_badge_l, live_badge_r, live_dot, live_red, live_red_l, live_red_r  # noqa: E402

STICKERS = {"bolt": ("⚡", bolt), "bolt2": ("⚡", bolt2), "wave": ("👋", wave), "cool2": ("🆒", cool2), "like": ("👍", like), "gift": ("🎁", gift), "profile": ("👤", profile), "youtube": ("▶️", youtube), "telegram": ("✈️", telegram), "instagram": ("📷", instagram), "x": ("✖️", xlogo), "live_badge": ("🔴", live_badge), "live_dot": ("🔴", live_dot), "live_red": ("🔴", live_red), "live_badge_l": ("🔴", live_badge_l), "live_badge_r": ("🔴", live_badge_r), "live_red_l": ("🔴", live_red_l), "live_red_r": ("🔴", live_red_r), **STICKERS}

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out")
os.makedirs(OUT, exist_ok=True)
only = set(sys.argv[1:])
for name, (emoji, fn) in STICKERS.items():
    if only and name not in only:
        continue
    size = dump(fn(), os.path.join(OUT, name + ".json"), os.path.join(OUT, name + ".tgs"))
    flag = "OK" if size <= 64 * 1024 else "TOO BIG (>64 KB)"
    print(f"{emoji} {name:8s} {size / 1024:6.1f} KB  {flag}")
