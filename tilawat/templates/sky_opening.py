"""Vertical template: sunbeams coming through an opening in the clouds."""
import numpy as np

from .. import picture as p
from .vertical import Look

LABELS = "amiri"
LOOK = Look(now="#fff3a8", glow="#ffc23c", inner_glow="#fff0b8", shadow="#04182c", word_shadow=.8, waiting_shadow=.8, waiting_opacity=.65, middle=860, surah="#ffffff", ayahs="#ffffff", names_shadow="#04182c")
W, H = LOOK.size


def scene(add, seconds):
    x, y = p.grid(W, H)
    a = p.photo("rays", W, H, x=.40, y=.5)
    a = p.tone(p.levels(a, .02, 1, 1.25), (0, "#031226"), (.35, "#124068"), (.7, "#5f9cc6"), (1, "#f6fbff"), keep=.2)
    a = a * (1 - .42 * p.blur((np.abs(y - 900) < 420).astype(np.float32), 160) - .35 * p.step(y, 1300, 1800))[..., None]
    add("back", p.film(p.vignette(a, .35)), W, H)
    c = p.clouds("rays", 2600, H, .55, 1, "#ffffff", (.5, .9))
    add("clouds", c, c.shape[1], H)
    return ["layer back 0 0 1 0 1 0", "drift clouds 0 15 0.30 -", "rays 420 60 1900 0.20 1 0.96 0.8", "mist 6 900 1900 6 10 0.22 0.8 0.9 1", "dust 6 90 200 1900 14 1 1 0.9"]
