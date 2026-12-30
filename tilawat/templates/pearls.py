"""Wide template: sand hills over the Nile at Aswan, and two strings of glass beads around two lines of the verse."""
import math

import numpy as np

from .. import picture as p
from .ornament import soft
from .wide import Spot, Wide


def beads(y0, up, lift, big=44):
    """Beads along a wave, growing and shrinking"""
    out, x, i = "", -30.0, 0
    while x < 1960:
        s = 13 + big * (0.5 - 0.5 * math.cos((x / 1920 * 2.2 + (0 if up else .5)) * math.tau)) ** 1.3
        y = y0 + lift * math.sin(x / 1920 * math.tau * 1.15 + (0 if up else 1.2))
        out += f'<g transform="translate({x + s:.1f} {y:.1f})"><circle r="{s + 5:.1f}" fill="#00140f" opacity=".45" cy="6" filter="url(#y)"/><circle r="{s:.1f}" fill="url(#b)" stroke="#eafff8" stroke-width="{1 + s / 30:.1f}"/><ellipse cx="{-s * .28:.1f}" cy="{-s * .42:.1f}" rx="{s * .42:.1f}" ry="{s * .22:.1f}" fill="#fff" opacity=".75"/></g>'
        x += 2 * s + 9
        i += 1
    return out


def scene(add):
    W, H = 1920, 1080
    x, y = p.grid()
    a = p.photo("nile_sand", W, 760, x=.5, y=.60, zoom=1.0)
    a = np.pad(a, ((0, H - 760), (0, 0), (0, 0)), "edge")
    sky = p.step(p.blur(a[..., 2] - a[..., 0], 1.5), -.07, -.02) * p.step(y, 330, 170)
    a = p.levels(a, .03, .93, 1.05)
    a = p.mix(a, p.tone((1 - y / 240).clip(0, 1)[..., None], (0, "#d6ecf6"), (.5, "#5fa6da"), (1, "#1c5fae")), sky)
    water = p.step(y, 404, 424)
    a = p.mix(a, p.tone(p.levels(a, .1, .75), (0, "#052c4a"), (.5, "#2c82ae"), (1, "#e0f8ff")), water * .8)
    add("back", p.film(a), W, H)
    add("sky", p.blur(sky, 2), W, H)
    add("water", water * p.step(y, 760, 620), W, H)
    c = p.clouds("storm", 2900, H, .3, .85, "#ffffff", (0, .3), y=0)
    add("clouds", c, c.shape[1], H)
    wave = lambda y0, up: "".join(f"{'M' if i == 0 else 'L'}{i} {y0 + (40 if up else 18) * math.sin(i / 1920 * math.tau * 1.15 + (0 if up else 1.2)):.1f}" for i in range(0, 1930, 10))
    deep = p.noise(12, cells=5, octaves=7, fall=.6)
    m = p.shape(f'<path d="{wave(512, True)}V{H}H0Z" fill="#fff"/>')
    d = p.tone((.1 + .75 * p.levels(deep, .3, .75) * np.exp(-((y - 720) / 330) ** 2))[..., None], (0, "#02110f"), (.5, "#0e4a42"), (1, "#4fa892"))
    low = p.shape(f'<path d="{wave(948, False)}V{H}H0Z" fill="#fff"/>')
    d = d * (1 - .6 * low)[..., None]
    add("deep", np.dstack([d, m * .93]), W, H)
    glass = '<radialGradient id="b" cx=".45" cy=".3" r=".8"><stop offset="0" stop-color="#e9fff8"/><stop offset=".45" stop-color="#8fd9c6"/><stop offset="1" stop-color="#1f7f72"/></radialGradient>'
    add("beads", f'<defs>{glass}{soft("y", 7)}</defs>{beads(512, True, 40)}{beads(948, False, 18, 24)}', W, H)
    return ["layer back 0 0 1 0 1 0", "drift clouds 0 14 0.8 sky", "ripple water 16 46 5", "layer deep 0 0 1 0 1 0", "mist 6 540 920 5 7 0.28 0.45 0.85 0.75", "layer beads 0 0 1 0 1 0",
            "glint 1880 470 40 480 8 17 2 44 0.8 1 0.95", "glint 40 940 1880 960 8 17 10 44 0.8 1 0.95", "dust 7 60 500 1080 12 0.8 1 0.95"]


WIDE = Wide(scene, LABELS="ruqaa", lines_at=(696, 838), room=1560, TEXT_SIZE=84, number="#aef5de", shadow="#00100c", shadow_strength=1,
            surah_at=Spot(1840, 110, 96, "#ffffff", "right", room=800, above=95), juz_at=Spot(80, 90, 42, "#ffffff", "left", font="body"),
            reciter_at=Spot(1840, 1052, 56, "#ffffff", "right", room=900), riwayah_at=Spot(80, 1052, 44, "#d5fff2", "left", font="body"))
