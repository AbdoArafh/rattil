"""Wide template: mountain tops over a sea of clouds at first light."""
import numpy as np

from .. import picture as p
from .ornament import ramp
from .wide import Spot, Wide


def scene(add):
    W, H = 1920, 1080
    x, y = p.grid()
    a = p.photo("summit", x=.5, y=.35, zoom=1.0)
    l = p.levels(p.light(a)[..., None], .1, .92, 1)
    dawn = p.tone(l, (0, "#1d1b3a"), (.35, "#4c4a7c"), (.6, "#c08aa0"), (.8, "#ffcf9e"), (1, "#fff7e6"))
    a = p.mix(a, dawn, .8)
    high = p.tone((y / 260).clip(0, 1)[..., None], (0, "#232a5c"), (.5, "#6d5a94"), (1, "#f0a98e"))
    a = p.mix(a, high, .92 * p.step(y, 290, 90))
    a = p.screen(a, np.exp(-np.hypot((x - 960) / 760, (y - 250) / 170) ** 2)[..., None] * p.colour("#ffd9a0") * .5)
    add("back", p.film(a), W, H)
    add("low", p.step(y, 430, 700), W, H)
    c = p.clouds("summit", 2900, H, .55, .95, "#fff1e2", (.9, 1.3), y=.75)
    c[..., 3] *= p.step(p.grid(c.shape[1], H)[1], 520, 860)
    add("clouds", c, c.shape[1], H)
    add("shade", f'<defs>{ramp("k", ("#1d1b3a", 0), ("#1d1b3a", .62), ("#1d1b3a", .62), ("#1d1b3a", 0), down=True)}</defs><path d="M0 540H{W}V1000H0Z" fill="url(#k)"/>', W, H)
    return ["layer back 0 0 1 0 1 0", "glow 960 210 640 190 0.14 0.08 0.04 0.4 12", "drift clouds 0 15 0.5 -", "mist 5 480 1000 7 18 0.35 1 0.9 0.85", "layer shade 0 0 1 0 1 0",
            "dust 6 70 0 1080 11 1 0.9 0.75"]


WIDE = Wide(scene, LABELS="amiri", TEXT_SIZE=108, lines_at=(790,), room=1740, number="#ffdca6", shadow="#161330", shadow_strength=1, shadow_size=10,
            surah_at=Spot(960, 130, 88, "#ffffff", room=900, above=105), juz_at=Spot(1840, 90, 38, "#fff0dd", "right", font="body"),
            reciter_at=Spot(1840, 1020, 56, "#ffffff", "right", room=800), riwayah_at=Spot(80, 1020, 40, "#fff4e6", "left", font="body"))
