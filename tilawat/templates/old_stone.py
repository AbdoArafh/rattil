"""Wide template: old Cairo on cracked, sunburnt paper, with the verse in a dark tear across the middle."""
import math

import numpy as np

from .. import picture as p
from .ornament import mandala, petal, ring
from .wide import Spot, Wide

SEPIA = ((0, "#120a04"), (.25, "#4a3118"), (.5, "#a9742f"), (.75, "#efc77c"), (1, "#fdf1cf"))


def burst(r):
    n, d, e = 48, "", ""
    for i in range(n):
        a = math.tau * i / n
        d += petal(r, r, r * .74, r * .99, a, r * .05)
        e += petal(r, r, r * .66, r * .76, a + math.tau / n / 2, r * .03) + ring(r + r * .7 * math.cos(a), r + r * .7 * math.sin(a), r * .012)
    return (f'<defs><radialGradient id="q"><stop offset="0" stop-color="#e9cd92"/><stop offset=".8" stop-color="#b98d4c"/><stop offset="1" stop-color="#5a3b18"/></radialGradient></defs>'
            f'<path d="{d}" fill="#1f1207" stroke="#c39a57" stroke-width="1.6"/><path d="{ring(r, r, r * .77)}" fill="#24160a"/><path d="{e}" fill="#d8b26a"/>'
            f'<path d="{ring(r, r, r * .62)}" fill="url(#q)" stroke="#2a1909" stroke-width="7"/><path d="{ring(r, r, r * .575)}" fill="none" stroke="#6b4a20" stroke-width="2"/>')


def scene(add):
    W, H = 1920, 1080
    x, y = p.grid()
    top = p.levels(p.light(p.photo("old_cairo", W, 760, x=.4, y=.35))[..., None], .08, .70, .85)
    low = p.levels(p.light(p.photo("stone_arches", W, 560, x=.55, y=.86, zoom=1.0))[..., None], .02, .95, .9)
    a = np.zeros((H, W, 1), np.float32)
    a[:760] = top
    b = np.zeros_like(a)
    b[520:] = low
    n = p.noise(3, cells=5, octaves=8, fall=.62)
    a = p.mix(a, b, p.step(y + 160 * (n - .5), 640, 760))
    a = p.tone(a, *SEPIA)
    stain = p.noise(9, cells=3, octaves=7, fall=.6)
    a = a * (1 - .4 * p.step(stain, .5, .66))[..., None]
    a = p.mix(a, p.colour("#f3dca8"), .5 * p.step(p.noise(21, cells=4, octaves=6), .55, .72) * p.step(y, 700, 300))
    ridge = np.abs(p.noise(14, cells=6, octaves=7, fall=.6) - .5)  # cracks run where the noise crosses its middle
    a = a * (1 - .42 * (1 - p.step(ridge, .0, .006)) * p.step(stain, .44, .56))[..., None]
    edge = 70 * (n - .5) * 2.6 + 16 * np.sin(x / 210)
    band = p.step(y + edge, 505, 530) * (1 - p.step(y - edge * .8, 752, 777))
    dark = p.tone((.10 + .5 * p.levels(p.noise(30, cells=8, octaves=8, stretch=2.5, fall=.66), .3, .75))[..., None], (0, "#0a0502"), (.5, "#2b1a0c"), (1, "#6a4722"))
    a = a * (1 - .55 * p.blur(band, 22))[..., None]
    a = p.mix(a, dark, band * .97)
    lip = np.abs(np.gradient(p.blur(band, 1.5), axis=0))
    a = p.screen(a, p.colour("#e8c98d") * (lip * 5).clip(0, .8)[..., None])
    a = p.vignette(a, .7, .72)
    add("back", p.film(a, amount=.03), W, H)
    add("burst", burst(250), 500, 500)
    add("lace", f'<g opacity=".5">{mandala(330, "#1c1006", 0, 3)}</g>', 660, 660)
    add("lit", (1 - band) * p.step(y, 1080, 0) ** .5, W, H)
    return ["layer back 0 0 1 0 1 0", "shimmer 5 lit 0.35 900 700 5", "spin lace 1800 330 0.9 -1.6", "spin burst 330 262 1 1.6",
            "glow 1150 120 700 260 0.12 0.08 0.03 0.4 13", "mist 7 60 520 4 7 0.16 1 0.9 0.66", "mist 9 700 1080 5 -6 0.14 1 0.86 0.6",
            "dust 3 130 0 1080 12 1 0.85 0.55"]


WIDE = Wide(scene, LABELS="kufi", lines_at=(668,), room=1660, text="#fff8e6", number="#f0c878", shadow="#0a0502", shadow_strength=1,
            surah_at=Spot(330, 284, 66, "#2a1707", room=265, above=95), juz_at=Spot(1230, 92, 40, "#fff3d2", font="body"),
            reciter_at=Spot(1800, 985, 66, "#fff3d2", "right", room=900, before="القارئ /"), riwayah_at=Spot(110, 985, 48, "#ffe9bd", "left", font="body"))
