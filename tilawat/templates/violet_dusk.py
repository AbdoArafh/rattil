"""Vertical template: a tree against a violet and red evening sky, with moving clouds."""
import numpy as np

from .. import picture as p
from .vertical import Look

LABELS = "ruqaa"
LOOK = Look(now="#ffd98a", glow="#ff7a4a", inner_glow="#ffc08a", shadow="#12040f", word_shadow=.7, middle=760, surah="#ffe3cf", ayahs="#ffeef4", names_shadow="#12040f")
W, H = LOOK.size


def scene(add, seconds):
    x, y = p.grid(W, H)
    a = p.photo("violet_tree", W, H, x=.12, y=.5)
    a = p.levels(a, .02, .92, 1.0)
    a = a * (1 - .28 * p.blur((np.abs(y - 760) < 300).astype(np.float32), 90))[..., None]
    add("back", p.film(a), W, H)
    sky = p.step(p.light(p.blur(a, 3)), .10, .22)
    add("sky", sky, W, H)
    c = p.clouds("violet_tree", 2400, H, .22, .6, "#ff9aa6", (.45, .8), x=0, y=0, zoom=1.6)
    add("clouds", c, c.shape[1], H)
    add("tree", p.step(y, 1500, 700), W, H)
    return ["layer back 0 0 1 0 1 0", "drift clouds 0 14 0.30 sky", "sway tree 5 210 6", "glow 760 1500 620 150 0.24 0.09 0.03 0.4 8", "dust 5 60 200 1700 10 1 0.75 0.6"]
