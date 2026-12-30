"""Vertical template: a wall of blue and green tiles with light passing over it, and a dark medallion for the verse."""
import numpy as np

from .. import picture as p
from .ornament import GOLD
from .shapes import star
from .vertical import Look

LABELS = "kufi"
LOOK = Look(now="#ffe39a", glow="#ffa72e", inner_glow="#ffd98a", shadow="#03101c", text_size=100, width=800, middle=850, surah="#ffe8b0", ayahs="#dcecf2")
W, H = LOOK.size


def scene(add, seconds):
    x, y = p.grid(W, H)
    s = 180
    C = ("#0f5f8c", "#0e7f74", "#134a86", "#1b93a0")
    grout = p.tone((.5 + .4 * (p.noise(5, W, H, cells=30, octaves=4) - .5))[..., None], (0, "#c9bfa6"), (1, "#f3ecd9"))
    d = "".join(f'<path d="{star(i * s + s / 2, j * s + s / 2, s * .475)}" fill="{C[(i * 3 + j * 5) % 4]}"/><path d="{star(i * s + s / 2, j * s + s / 2, s * .30)}" fill="#f4ead0"/><path d="{star(i * s + s / 2, j * s + s / 2, s * .255)}" fill="{C[(i + j * 2 + 1) % 4]}"/><path d="{star(i * s + s / 2, j * s + s / 2, s * .11, .5)}" fill="#e2b24a"/>' for i in range(6) for j in range(11))
    d += "".join(f'<path d="{star(i * s, j * s, s * .185)}" fill="#0b2f52"/><path d="{star(i * s, j * s, s * .1, .5)}" fill="#e2b24a"/>' for i in range(7) for j in range(12))
    a = p.draw(grout * .8, d)
    glaze = .80 + .55 * (p.noise(9, W, H, cells=16, octaves=5) - .5)
    a = a * (glaze * (.25 + .75 * np.exp(-np.hypot((x - 300) / 900, (y - 250) / 1100) ** 2)))[..., None]
    plate = p.shape('<rect x="60" y="430" width="960" height="840" rx="130" fill="#fff"/>', W, H)
    a = a * (1 - .5 * p.blur(plate, 40))[..., None]
    a = p.mix(a, p.tone((p.blur(plate, 80))[..., None], (0, "#030b14"), (1, "#0b2740")), plate * .95)
    bar = lambda y0, y1: p.blur(((y > y0) & (y < y1)).astype(np.float32), 34)
    a = a * (1 - .82 * np.maximum(bar(60, 280), bar(1340, 1570)))[..., None]
    a = p.draw(a, f'<defs>{GOLD}</defs><rect x="60" y="430" width="960" height="840" rx="130" fill="none" stroke="url(#g)" stroke-width="7"/><rect x="80" y="450" width="920" height="800" rx="112" fill="none" stroke="url(#g)" stroke-width="2"/>')
    add("back", p.film(p.vignette(a, .4), amount=.01), W, H)
    add("tiles", 1 - plate, W, H)
    return ["layer back 0 0 1 0 1 0", "shimmer 3 tiles 1.3 300 420 5", "glint 950 432 130 432 4 10 1 24 1 0.9 0.6", "glint 130 1268 950 1268 4 10 6 24 1 0.9 0.6"]
