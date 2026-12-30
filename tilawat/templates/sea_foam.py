"""Vertical template: a dark sea seen from above, with foam that moves."""
import numpy as np

from .. import picture as p
from .vertical import Look

LABELS = "kufi"
LOOK = Look(now="#c8fff0", glow="#2fd9c0", inner_glow="#b8fff0", shadow="#010a0c", word_shadow=.9, waiting_shadow=.9, middle=860, surah="#ffffff", ayahs="#cfe9e6")
W, H = LOOK.size


def scene(add, seconds):
    x, y = p.grid(W, H)
    a = p.photo("foam", W, H, x=.86, y=.5)
    a = a * (1 - .55 * p.step(y, 1180, 1330))[..., None]
    a = p.levels(a, 0, .9, .85) * p.colour("#e6fffb") * (1 - .72 * p.blur((np.abs(y - 860) < 360).astype(np.float32), 120))[..., None]
    add("back", p.film(p.vignette(a, .4)), W, H)
    add("all", np.ones((H, W), np.float32), W, H)
    add("white", p.blur(p.step(p.light(a), .2, .6), 6), W, H)
    return ["layer back 0 0 1 0 1 0", "sway all 14 260 6", "ripple white 9 60 5", "shimmer 5 white 0.5 160 200 4", "mist 6 0 1900 5 10 0.10 0.6 0.9 0.88"]
