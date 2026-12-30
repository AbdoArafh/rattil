"""Vertical template: a green river under a blue sky, bright and full of life."""
import numpy as np

from .. import picture as p
from .vertical import Look

LABELS = "kufi"
LOOK = Look(now="#fff27a", glow="#ffd000", inner_glow="#fff3a0", shadow="#02160a", word_shadow=.95, waiting_shadow=.9, waiting_opacity=.75, middle=1080, reciter_y=1390, surah="#ffffff", ayahs="#f2fff2")
W, H = LOOK.size


def scene(add, seconds):
    x, y = p.grid(W, H)
    a = p.photo("green_river", W, H, x=.62, y=.5)
    l = p.light(a)[..., None]
    a = np.clip(l + (a - l) * 1.45, 0, 1) * np.array([.92, 1.04, .98], np.float32)
    a = a * (1 - .45 * p.step(y, 700, 1050) + .0)[..., None]
    add("back", p.film(p.vignette(a, .4), amount=.01), W, H)
    add("water", p.step(y, 1290, 1340), W, H)
    add("trees", p.step(y, 200, 420) * p.step(y, 1300, 1150), W, H)
    b = p.photo("green_river", W, H, x=.62, y=.5)
    add("sky", p.step(p.blur(b[..., 2] - b[..., 1], 2), .02, .12) * p.step(y, 900, 700), W, H)
    c = p.clouds("storm", 2400, H, .35, .9, "#ffffff", (.1, .45))
    add("clouds", c, c.shape[1], H)
    return ["layer back 0 0 1 0 1 0", "drift clouds 0 14 0.5 sky", "sway trees 5 170 6", "ripple water 14 60 5", "rays 1000 -200 1700 0.16 1 0.95 0.7", "dust 5 60 200 1700 12 1 1 0.7"]
