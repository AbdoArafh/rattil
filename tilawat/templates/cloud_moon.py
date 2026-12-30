"""Vertical template: the moon behind passing clouds, quiet and very dark."""

from .. import picture as p
from .vertical import Look

LABELS = "amiri"
LOOK = Look(now="#ffffff", waiting="#aeb6c4", said="#e6eaf2", glow="#9fbfff", inner_glow="#dbe7ff", shadow="#000000", waiting_opacity=.42, middle=960, surah="#e8edf8", ayahs="#b9c1d0", reciter="#e8edf8")
W, H = LOOK.size


def scene(add, seconds):
    x, y = p.grid(W, H)
    a = p.photo("cloud_moon", W, H, x=.56, y=.0, zoom=1.0)
    a = p.tone(p.levels(a, .03, .95, 1.0), (0, "#03040a"), (.3, "#1c2436"), (.7, "#8c97ac"), (1, "#ffffff"), keep=.25)
    a = a * (1 - .5 * p.step(y, 700, 1300))[..., None]
    add("back", p.film(p.vignette(a, .4)), W, H)
    c = p.clouds("storm", 2400, H, .35, .95, "#8d9ab4", (.2, .75))
    add("clouds", c, c.shape[1], H)
    return ["layer back 0 0 1 0 1 0", "drift clouds 0 13 0.28 -", "mist 8 300 1100 6 12 0.20 0.45 0.52 0.65"]
