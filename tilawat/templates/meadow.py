"""Wide template: a green marsh under a mountain, and a folded glass sheet holding two lines of the verse."""
import numpy as np

from .. import picture as p
from .ornament import ramp, soft
from .wide import Spot, Wide

EDGE = "M-10 610C260 640 560 640 840 600C1130 560 1330 560 1500 590C1600 606 1625 520 1680 500C1730 482 1735 560 1790 520C1840 484 1860 440 1930 420"


def scene(add):
    W, H = 1920, 1080
    x, y = p.grid()
    a = p.photo("marsh", W, 860, x=.5, y=.95, zoom=1.0)
    spot = p.step(np.abs(x - 1625), 90, 55) * p.step(np.abs(y - 325), 48, 26)
    a = p.mix(a, np.roll(a, 230, 1), spot[:860])  # someone is working in the field
    a = np.pad(a, ((0, H - 860), (0, 0), (0, 0)), "edge")
    a = p.mix(p.levels(a, .02, .95, 1.0), p.tone(a, (0, "#04210c"), (.4, "#3f7a22"), (.75, "#d9d36a"), (1, "#fffce0")), .38)
    blue = p.step(p.blur(a[..., 2] - a[..., 0], 3), -.1, .06)
    sky = p.step(y, 330, 250) * p.step(p.blur(p.light(a), 2), .60, .70)
    add("back", p.film(a), W, H)
    add("sky", sky, W, H)
    c = p.clouds("storm", 2900, H, .3, .85, "#fffdf0", (0, .34), y=0)
    add("clouds", c, c.shape[1], H)
    grass = p.step(p.blur(a[..., 1] - a[..., 2], 3), .06, .2) * p.step(y, 470, 640)
    add("grass", p.blur(grass, 5), W, H)
    add("water", p.step(y, 400, 420) * p.step(y, 620, 520) * (1 - p.blur(grass, 4)) * blue, W, H)
    m = p.shape(f'<path d="{EDGE}V{H + 10}H-10Z" fill="#fff"/>')
    fold = .5 + .5 * np.sin((x - 1500 + (y - 500) * .55) / 38) * p.step(x, 1470, 1640)
    g = p.tone((.30 + .32 * np.exp(-((y - 760) / 240) ** 2) + .24 * (fold - .5) + .012 * np.sin(y / 3.2))[..., None], (0, "#0b2f1a"), (.5, "#3f8f5d"), (1, "#d6ffd9"))
    rim = np.clip(m - p.blur(np.roll(m, 14, 0), 9), 0, 1)
    g = p.screen(g, rim[..., None] * p.colour("#f0ffe9") * .95)
    add("shade", np.dstack([np.zeros((H, W, 3), np.float32), p.blur(np.roll(m, -8, 0), 16) * .6]), W, H)
    add("sheet", np.dstack([g, m * .9]), W, H)
    add("lines", f'''<defs>{ramp("w", "#9be0a4", "#ffffff", "#9be0a4")}{ramp("f", ("#eafff0", .97), ("#a9dcb4", .95), down=True)}{soft("z", 10)}</defs>
      <path d="{EDGE}" fill="none" stroke="#fff" stroke-width="5" opacity=".9"/><path d="M0 958H{W}V{H}H0Z" fill="#04220f" opacity=".5" filter="url(#z)"/><path d="M0 966H{W}V{H}H0Z" fill="url(#f)"/><path d="M0 966H{W}" stroke="#fff" stroke-width="4"/>''', W, H)
    return ["layer back 0 0 1 0 1 0", "drift clouds 0 15 0.75 sky", "ripple water 7 26 5", "sway grass 9 60 4", "rays 300 -60 1300 0.16 1 0.95 0.6", "layer shade 0 0 1 0 1 0", "layer sheet 0 0 1 0 1 0", "layer lines 0 0 1 0 1 0",
            "glint 1500 588 30 616 6 15 2 34 0.9 1 0.8", "glint 40 966 1880 966 6 15 9 26 0.9 1 0.8", "dust 5 70 0 960 14 1 1 0.75"]


WIDE = Wide(scene, LABELS="kufi", lines_at=(760, 900), room=1500, TEXT_SIZE=84, middle=960, number="#fff3a0", shadow="#02180a", shadow_strength=1,
            surah_at=Spot(1840, 116, 92, "#ffffff", "right", room=800, above=95), juz_at=Spot(80, 96, 42, "#ffffff", "left", font="body"),
            reciter_at=Spot(1840, 1046, 58, "#0c4a22", "right", room=1000, before="القارئ /"), riwayah_at=Spot(80, 1046, 46, "#0c4a22", "left", font="body"))
