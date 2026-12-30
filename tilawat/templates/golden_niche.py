"""Vertical template: a golden arch with a lamp behind the verse, and light moving over the carving."""
import numpy as np

from .. import picture as p
from .ornament import GOLD, soft
from .shapes import girih
from .vertical import Look

LABELS = "kufi"
LOOK = Look(now="#fff2b8", glow="#ffb52e", inner_glow="#ffe08a", shadow="#050b14", said_glow=.2, text_size=100, width=790, middle=880, surah="#ffe8b0", ayahs="#e9dcc0", surah_y=205)
W, H = LOOK.size


def scene(add, seconds):
    x, y = p.grid(W, H)
    arch = lambda i: f"M{70 + i} {1560 - i}V{620}C{70 + i} {330 + i * .6} {330 + i * .4} {250 + i} 540 {60 + i * 1.5}C{750 - i * .4} {250 + i} {1010 - i} {330 + i * .6} {1010 - i} 620V{1560 - i}Z"
    base = p.tone((.5 + .3 * (p.noise(2, W, H, octaves=5) - .5))[..., None], (0, "#04101a"), (1, "#0d3040"))
    a = p.draw(base, f'<defs>{GOLD}<pattern id="p" width="135" height="135" patternUnits="userSpaceOnUse"><path d="{girih(135)}" fill="none" stroke="url(#g)" stroke-width="2.4"/></pattern></defs><rect width="{W}" height="{H}" fill="url(#p)" opacity=".62"/>')
    inside = p.shape(f'<path d="{arch(34)}" fill="#fff"/>', W, H)
    warm = np.exp(-np.hypot((x - 540) / 430, (y - 420) / 640) ** 2)
    deep = p.tone(warm[..., None], (0, "#07131f"), (.5, "#2c2219"), (1, "#8a5a1e"))
    a = p.mix(a, deep, inside)
    a = p.draw(a, f'<defs>{GOLD}{soft("z", 14)}</defs><path d="{arch(20)}" fill="none" stroke="#000" stroke-width="34" opacity=".55" filter="url(#z)"/>' + "".join(f'<path d="{arch(i)}" fill="none" stroke="url(#g)" stroke-width="{w}"/>' for i, w in ((0, 9), (18, 2.5), (34, 5))))
    add("back", p.film(a), W, H)
    add("gold", 1 - inside, W, H)
    return ["layer back 0 0 1 0 1 0", "shimmer 3 gold 1.1 380 520 5", "glow 540 420 420 420 0.16 0.09 0.02 0.35 6", "rays 540 230 1100 0.16 1 0.8 0.4", "glint 74 1540 74 640 4 9 1 24 1 0.9 0.6", "glint 1006 640 1006 1540 4 9 5 24 1 0.9 0.6", "dust 5 110 200 1560 12 1 0.85 0.5"]
