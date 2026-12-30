"""Vertical template: the northern lights over snow."""

from .. import picture as p
from .vertical import Look

LABELS = "amiri"
LOOK = Look(now="#e4ffb0", glow="#39ffa8", inner_glow="#c8ffe6", shadow="#02101a", word_shadow=.6, said_glow=.25, middle=900, surah="#eafff6", ayahs="#c9f3e2")
W, H = LOOK.size


def scene(add, seconds):
    x, y = p.grid(W, H)
    a = p.levels(p.photo("aurora2", W, H, x=.78, y=.3), 0, .9, 1.0)
    a = a * (1 - .30 * p.step(y, 500, 800) - .25 * p.step(y, 1200, 1500))[..., None]
    add("back", p.film(p.vignette(a, .4), amount=.012), W, H)
    green = p.blur(p.step(p.blur(a[..., 1] - a[..., 0], 12), .02, .2) * p.step(y, 1200, 950), 10)
    add("lit", green, W, H)
    return ["layer back 0 0 1 0 1 0", "sway lit 26 330 10", "shimmer 4 lit 1.8 330 1500 8", "stars 6 130 0 700 0.85 1 0.95", "mist 9 1000 1400 5 7 0.20 0.45 0.85 0.75", "dust 4 80 500 1920 9 0.8 1 0.95"]
