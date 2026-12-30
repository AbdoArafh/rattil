"""Vertical template: a waterfall between dark rocks, with spray in the air."""
import numpy as np

from .. import picture as p
from .vertical import Look

LABELS = "kufi"
LOOK = Look(now="#fff0a0", glow="#ffb52e", inner_glow="#ffe9a8", shadow="#04080a", word_shadow=.85, waiting_opacity=.6, middle=1130, reciter_y=1420, surah="#ffffff", ayahs="#eaf3f7")
W, H = LOOK.size


def scene(add, seconds):
    x, y = p.grid(W, H)
    a = p.photo("fall", W, H, x=.5, y=.5)
    a = p.levels(a, .02, 1, 1.1) * (1 - .55 * p.step(y, 820, 1200))[..., None]
    add("back", p.film(p.vignette(a, .4)), W, H)
    b = p.photo("fall", W, H, x=.5, y=.5)
    white = p.step(p.light(b), .62, .85) * p.step(np.abs(x - 560), 260, 200) * p.step(y, 560, 620) * p.step(y, 1240, 1160)
    add("fall", p.blur(white, 5), W, H)
    c = p.clouds("storm", 2400, H, .35, .9, "#ffffff", (.1, .36))
    add("clouds", c, c.shape[1], H)
    add("sky", p.step(p.light(p.blur(b, 2)), .5, .62) * p.step(y, 640, 520), W, H)
    return ["layer back 0 0 1 0 1 0", "drift clouds 0 12 0.45 sky", "ripple fall 5 90 1.4", "shimmer 5 fall 0.7 60 260 1.8", "mist 6 950 1350 4 16 0.42 0.92 0.96 1", "rain 3 260 1920 26 500 0.05 0.16 1 1 1", "dust 7 120 700 1900 26 1 1 1"]
