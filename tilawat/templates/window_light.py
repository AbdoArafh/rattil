"""Vertical template: light from a window falling on a dark wall, with the shadows of leaves moving in it."""
import numpy as np

from .. import picture as p
from .ornament import petal
from .vertical import Look

LABELS = "amiri"
LOOK = Look(now="#ffe2a0", glow="#ffa53c", inner_glow="#ffd08a", shadow="#0b0704", middle=820, word_shadow=.8, surah="#ffe7c0", ayahs="#e9d9c4")
W, H = LOOK.size


def scene(add, seconds):
    x, y = p.grid(W, H)
    wall = .5 + .18 * (p.noise(3, W, H, cells=5, octaves=8, fall=.7) - .5) + .05 * (p.noise(5, W, H, cells=80, octaves=2) - .5)
    a = p.tone(wall[..., None], (0, "#0c0806"), (.5, "#3a2a20"), (1, "#8a6a50"))
    add("back", p.film(p.vignette(a * .42, .5), amount=.018), W, H)
    panes = "".join(f"M{250 + c * 215} {330 + r * 300 - c * 60}l195 -54v276l-195 54Z" for c in range(3) for r in range(4))
    light = p.shape(f'<path d="{panes}" fill="#fff"/>', W, H)
    light = (p.blur(light, 7) * .8 + p.blur(light, 60) * .35) * (1 - .55 * p.step(y, 500, 1500))
    add("light", np.dstack([np.broadcast_to(p.colour("#ffc987"), (H, W, 3)), light * .50]), W, H)
    rng = np.random.default_rng(7)
    leaves = ""
    for k in range(16):
        bx, by = 1080 - 60 * k + rng.uniform(-60, 60), 240 + 80 * (k % 9) + rng.uniform(-80, 80)
        leaves += "".join(petal(bx + 34 * j, by - 22 * j, 0, rng.uniform(80, 130), rng.uniform(1.8, 3.6), 24) for j in range(5)) + f"M{bx} {by}q90 -70 190 -110l3 6q-100 46 -190 108Z"
    s = p.blur(p.shape(f'<path d="{leaves}" fill="#fff"/>', W, H), 9)
    add("leaves", np.dstack([np.broadcast_to(p.colour("#120b07"), (H, W, 3)), s * .62 * p.step(p.blur(light, 30), .05, .4)]), W, H)
    add("shade", p.step(y, 1500, 300), W, H)
    return ["layer back 0 0 1 0 1 0", "layer light 0 0 1 0 1 0", "layer leaves 0 0 1 16 9 0", "sway shade 5 330 7", "dust 6 90 200 1500 10 1 0.85 0.6"]
