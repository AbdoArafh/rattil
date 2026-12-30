"""Vertical template: a picture in a frame over a soft copy of itself, with the verse below."""
import numpy as np

from .. import picture as p
from .vertical import Look

LABELS = "amiri"
LOOK = Look(now="#ffe08a", glow="#ff9d1c", inner_glow="#ffd38a", shadow="#0c0508", text_size=108, middle=1120, reciter_y=1410, surah_y=40, surah="#ffffff")
W, H = LOOK.size


def scene(add, seconds):
    x, y = p.grid(W, H)
    a = p.blur(p.photo("sunlit_forest", W, H, x=.6), 38) * .46
    inside = p.photo("sunlit_forest", 880, 560, x=.6, y=.4)
    add("behind", a, W, H)
    box = p.shape('<rect x="100" y="256" width="880" height="560" rx="40" fill="#fff"/>', W, H)
    shade = p.blur(np.roll(box, 16, 0), 26)
    pic = np.zeros((H, W, 3), np.float32)
    pic[256:816, 100:980] = inside
    alpha = np.maximum(box, shade * .6)
    add("card", np.dstack([p.mix(np.zeros_like(pic), pic, box), alpha]), W, H)
    add("edge", '<rect x="101.5" y="257.5" width="877" height="557" rx="39" fill="none" stroke="#fff" stroke-opacity=".65" stroke-width="3"/>', W, H)
    add("in", box, W, H)
    add("leaf", '<path d="M35 6C50 20 54 38 36 62C16 42 18 22 35 6Z" fill="#ffb648"/><path d="M35 8L36 66" stroke="#b86a1c" stroke-width="2"/>', 70, 70)
    return ["layer behind 0 0 1 0 1 0", "leaves leaf 5 9 0 1900 80 30", "layer card 0 0 1 0 1 0", "shimmer 4 in 0.45 260 700 7", "layer edge 0 0 1 0 1 0", "dust 5 70 200 1800 12 1 0.85 0.5"]
