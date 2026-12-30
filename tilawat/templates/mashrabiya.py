"""Wide template: sunlight through a carved screen, moving slowly over a plaster wall."""
import numpy as np

from .. import picture as p
from .shapes import star
from .wide import Spot, Wide


def scene(add):
    W, H = 1920, 1080
    x, y = p.grid()
    wall = .55 + .16 * (p.noise(3, cells=6, octaves=8, fall=.7) - .5) + .05 * (p.noise(5, cells=90, octaves=3) - .5)
    wall = wall * (.62 + .5 * np.exp(-np.hypot((x - 900) / 1100, (y - 420) / 700) ** 2))
    a = p.tone(wall[..., None], (0, "#120a06"), (.45, "#5b3a26"), (.8, "#b98a5e"), (1, "#ecc794"))
    add("back", p.film(a * .5, amount=.02), W, H)
    s = 190
    w = 2280
    holes = "".join(star(cx * s, cy * s + (cx % 2) * s / 2, s * .37) + "".join(star(cx * s + dx * s / 2, cy * s + (cx % 2) * s / 2 + dy * s / 2, s * .10, .55) for dx, dy in ((1, .5), (0, 1), (-1, .5))) for cx in range(-1, 14) for cy in range(-1, 9))
    light = p.shape(f'<g transform="skewX(-16) translate(120 0)"><path d="{holes}" fill="#fff"/></g>', w, H + 60)
    glow = p.blur(light, 26)
    light = p.blur(light, 2.2)
    gx, gy = p.grid(w, H + 60)
    fall = np.exp(-np.hypot((gx - 1200) / 760, (gy - 400) / 430) ** 2)
    m = (light * .95 + glow * .28) * fall
    add("light", np.dstack([np.broadcast_to(p.colour("#ffd08a"), (*m.shape, 3)), m.clip(0, 1) * .86]), w, H + 60)
    add("shade", np.dstack([np.zeros((H, W, 3), np.float32) + p.colour("#1a0d06"), .78 * p.step(y, 560, 690) * p.step(y, 1000, 860)]), W, H)
    add("all", np.ones((H, W), np.float32), W, H)
    return ["layer back 0 0 1 0 1 0", "layer light -180 -30 1 70 90 0", "shimmer 7 all 0.30 1200 900 5", "rays 1700 -300 1900 0.20 1 0.8 0.45", "layer shade 0 0 1 0 1 0", "dust 6 200 0 1080 12 1 0.85 0.55"]


WIDE = Wide(scene, LABELS="kufi", TEXT_SIZE=106, lines_at=(800,), room=1740, number="#ffd38c", shadow="#120803", shadow_strength=1, shadow_size=9,
            surah_at=Spot(960, 262, 130, "#fff1d6", room=1000, above=160), juz_at=Spot(960, 360, 42, "#ffe6bf", font="body"),
            reciter_at=Spot(1840, 1000, 58, "#fff1d6", "right", room=800), riwayah_at=Spot(80, 1000, 42, "#ffe6bf", "left", font="body"))
