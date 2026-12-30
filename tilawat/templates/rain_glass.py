"""Vertical template: glowing words behind a night window, with rain drops that sit on the glass and run down."""
import numpy as np

from .. import picture as p
from .vertical import Look

LABELS = "amiri"
LOOK = Look(waiting="#8fa6bd", said="#fff3da", now="#fff0c0", glow="#ff9d2e", inner_glow="#ffd27a", shadow="#02050b", waiting_opacity=.45, said_glow=2, middle=880, surah="#ffe2ae", ayahs="#c5d3e2", reciter="#ffeccb")
W, H = LOOK.size


def scene(add, seconds):
    x, y = p.grid(W, H)
    rng = np.random.default_rng(12)
    night = p.tone((y / H)[..., None], (0, "#02060f"), (.5, "#0a1a2c"), (.72, "#13283a"), (1, "#04080f"))
    clear = night.copy()
    colours = ["#ffb45a", "#ffd9a0", "#ff7d3c", "#6fb7ff", "#ffe9c8", "#46d0c8", "#ff5a4a"]
    for k in range(130):  # lights of a far city, out of focus
        far = rng.random()
        cx, cy, r = rng.uniform(-40, W + 40), 1230 + rng.normal(0, 210) - 160 * far, 18 + 52 * rng.random() ** 2
        x0, x1, y0, y1 = int(max(0, cx - r - 3)), int(min(W, cx + r + 3)), int(max(0, cy - r - 3)), int(min(H, cy + r + 3))
        if x0 >= x1 or y0 >= y1:
            continue
        d = np.hypot(x[y0:y1, x0:x1] - cx, y[y0:y1, x0:x1] - cy) / r
        disc = p.step(d, 1.02, .93) * (.55 + .45 * d.clip(0, 1) ** 4) * rng.uniform(.35, 1.0)
        clear[y0:y1, x0:x1] = p.screen(clear[y0:y1, x0:x1], disc[..., None] * p.colour(colours[rng.integers(len(colours))]))
    add("clear", clear, W, H)
    fog = p.blur(clear, 26) * .85 + p.colour("#0b1826") * .20
    fog = fog * (.92 + .16 * p.noise(4, W, H, cells=5, octaves=6))[..., None]
    add("back", p.film(fog, amount=.010), W, H)
    return ["layer back 0 0 1 0 1 0", "glow 540 1250 620 280 0.10 0.06 0.02 0.25 9", "glass clear 7 900 13"]
