"""Vertical template: pink blossom against a blue sky, with falling petals."""
import numpy as np

from .. import picture as p
from .vertical import Look

LABELS = "ruqaa"
LOOK = Look(waiting="#3b4a70", said="#14203f", now="#b3134f", glow="#ffffff", inner_glow="#ffffff", shadow="#ffffff", waiting_opacity=.7, waiting_shadow=.8, word_shadow=.95, middle=1010, reciter_y=1340, surah_y=1010 - 560, surah="#8f1145", ayahs="#22305a", reciter="#8f1145")
W, H = LOOK.size


def scene(add, seconds):
    x, y = p.grid(W, H)
    a = p.photo("blossom", W, H, x=.62, y=.3)
    pale = p.mix(a, np.zeros_like(a) + p.colour("#dff0ff"), np.full((H, W), .70, np.float32))
    a = p.mix(a, p.blur(pale, 14), .97 * p.step(y, 330, 560))
    a = p.mix(a, p.tone((y / H)[..., None], (0, "#cfe8ff"), (.6, "#e9f4ff"), (1, "#ffe3ee")), .6 * p.step(y, 420, 900))
    add("back", p.film(a, amount=.008), W, H)
    add("branch", p.step(y, 560, 200), W, H)
    add("petal", '<defs><linearGradient id="a" x2="1" y2="1"><stop stop-color="#ffe4ee"/><stop offset="1" stop-color="#f58fb4"/></linearGradient></defs><path d="M30 6C52 14 54 40 32 56C28 50 26 50 22 54C6 36 10 14 30 6Z" fill="url(#a)"/>', 60, 60)
    return ["layer back 0 0 1 0 1 0", "sway branch 8 330 6", "leaves petal 4 20 0 1920 90 34", "leaves petal 9 14 0 1920 60 22"]
