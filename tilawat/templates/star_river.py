"""Vertical template: the Milky Way over one tree, with falling stars."""

from .. import picture as p
from .vertical import Look

LABELS = "amiri"
LOOK = Look(now="#fff0b0", glow="#b06bff", inner_glow="#e9d2ff", shadow="#05020c", said_glow=.3, waiting_opacity=.65, word_shadow=.6, middle=800, surah="#f1e6ff", ayahs="#e6dcf2", riwayah="#ffffff", names_shadow="#05020c")
W, H = LOOK.size


def scene(add, seconds):
    x, y = p.grid(W, H)
    a = p.levels(p.photo("milky", W, H, x=.59, y=.6), .015, .75, .85)
    add("back", p.film(p.vignette(a, .4), amount=.012), W, H)
    add("lit", p.step(p.blur(p.light(a), 26), .12, .34) * p.step(y, 1300, 1100), W, H)
    return ["layer back 0 0 1 0 1 0", "shimmer 9 lit 0.8 400 500 7", "stars 12 230 0 1300 0.92 0.9 1", "glint 1000 120 420 420 1.0 9 2 13 1 0.95 1", "glint 700 60 200 330 0.9 13 9 11 0.9 0.95 1", "glint 1060 500 620 760 0.9 17 14 11 0.9 0.95 1"]
