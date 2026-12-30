"""Vertical template: a white flower on black, with the verse under it."""
import numpy as np

from .. import picture as p
from .vertical import Look

LABELS = "amiri"
LOOK = Look(now="#ffe39a", glow="#ffb84d", inner_glow="#ffdf9e", shadow="#000000", said_glow=0.0, text_size=112, middle=1120, reciter_y=1420, surah="#ffffff", ayahs="#d8d8d8", surah_y=60)
W, H = LOOK.size


def scene(add, seconds):
    x, y = p.grid(W, H)
    f = p.photo("white_flower", W, 720, x=.36, y=.4, zoom=1.0)
    a = np.zeros((H, W, 3), np.float32) + p.colour("#040403")
    fade = p.step(np.arange(720, dtype=np.float32), 720, 470) * p.step(np.arange(720, dtype=np.float32), 0, 90)
    side = p.step(np.minimum(x[0], W - x[0]), 0, 160)
    a[200:920] += p.levels(f, .06, 1, 1.05) * (fade[:, None] * side[None])[..., None]
    add("back", p.film(a, amount=.008), W, H)
    m = p.step(y, 900, 260)
    add("flower", m, W, H)
    return ["layer back 0 0 1 0 1 0", "sway flower 7 420 7", "dust 5 70 100 1900 12 1 0.95 0.85"]
