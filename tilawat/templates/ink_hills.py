"""Vertical template: hills in ink on white paper, with fog between them. The light one."""
import numpy as np

from .. import picture as p
from .vertical import Look

LABELS = "ruqaa"
LOOK = Look(waiting="#5a6478", said="#141a28", now="#0a6e74", glow="#9fe3df", inner_glow="#d8f5f2", shadow="#ffffff", waiting_opacity=.6, waiting_shadow=.3, middle=760, surah="#1d2a44", ayahs="#4a556b", reciter="#ffffff", reciter_y=1400, riwayah="#eaf1f8", names_shadow="#12283f")
W, H = LOOK.size


def scene(add, seconds):
    x, y = p.grid(W, H)
    paper = p.tone((.9 + .16 * (p.noise(3, W, H, cells=4, octaves=8, fall=.65) - .5))[..., None], (0, "#cdbf9f"), (.8, "#f3ecdc"), (1, "#fffdf6"))
    sun = p.step(np.hypot(x - 790, y - 470), 118, 108) * (.75 + .4 * (p.noise(8, W, H, cells=9) - .5))
    paper = p.mix(paper, np.zeros_like(paper) + p.colour("#d9603f"), sun * .62)
    add("back", p.film(paper, amount=.012), W, H)
    ops = ["layer back 0 0 1 0 1 0"]
    w = W + 120
    for k in range(5):
        n = p.noise(20 + k, w, 200, cells=3 + k, octaves=6, stretch=1, fall=.46)[100]
        crest = 1080 + k * 125 - (n - .5) * (560 - 60 * k)
        gx, gy = p.grid(w, H)
        under = gy - crest[None]
        wash = p.step(under, -1.5, 2) * ((.30 + .14 * k) * np.exp(-under.clip(0) / (210 + 70 * k)) + .10 + .13 * k) * (.82 + .5 * (p.noise(40 + k, w, H, cells=7, octaves=6) - .5))
        ink = np.dstack([np.broadcast_to(p.colour(("#8fa5b8", "#6c87a0", "#486783", "#2a4763", "#132c47")[k]), (H, w, 3)), wash.clip(0, 1) * (1 if k < 4 else 1.25)])
        add(f"h{k}", ink, w, H)
        ops += [f"layer h{k} -60 0 1 {8 + 9 * k} 70 {.2 * k}", f"mist {11 + k} {1150 + k * 130} {1420 + k * 130} 4 {6 if k % 2 else -6} 0.45 0.96 0.94 0.90"][:2 if k < 4 else 1]
    return ops
