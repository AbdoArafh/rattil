"""Wide template: burgundy velvet with turning gold wheels and two gold chains around the verse."""
import numpy as np

from .. import picture as p
from .ornament import GOLD, chain, city, mandala, ramp, soft
from .shapes import girih
from .wide import Spot, Wide


def scene(add):
    W, H = 1920, 1080
    x, y = p.grid()
    glow = np.exp(-((x - 820) / 900) ** 2 - ((y - 420) / 520) ** 2)
    a = p.tone((.16 + .55 * glow + .14 * (p.noise(5, cells=5, octaves=6) - .5))[..., None], (0, "#1c090d"), (.5, "#5a2b32"), (1, "#935560"))
    a = p.draw(a, f'<defs><pattern id="p" width="130" height="130" patternUnits="userSpaceOnUse"><path d="{girih(130)}" fill="none" stroke="#e8b9a8" stroke-width="1.3"/></pattern></defs><path d="M0 0H{W}V{H}H0Z" fill="url(#p)" opacity=".07"/>')
    a = p.draw(a, f'<defs>{ramp("s", ("#d99a8f", .34), ("#d99a8f", .02), down=True)}</defs><g transform="translate(300 0)"><path d="{city(900, 395, 0)}" fill="url(#s)" stroke="#e9b7a4" stroke-opacity=".35" stroke-width="1.5"/></g>')
    fold = p.shape(f'<path d="M1500 0C1400 330 1470 760 1540 {H}H{W}V0Z" fill="#fff"/>')
    a = a * (1 - .6 * p.blur(fold, 34))[..., None]
    silk = .20 + .13 * np.sin((x - 1500 + 60 * np.sin(y / 330)) / 47) + .07 * np.sin(x / 19 + y / 240)
    a = p.mix(a, p.tone(silk[..., None], (0, "#17070a"), (.4, "#4d232a"), (1, "#a05a60")), fold)
    a = p.draw(a, f'<path d="M1500 0C1400 330 1470 760 1540 {H}" fill="none" stroke="#c98f86" stroke-width="2" opacity=".6"/>')
    band = p.step(y, 412, 440) * (1 - p.step(y, 690, 718))
    a = p.vignette(a * (1 - .5 * band)[..., None], .5)
    add("back", p.film(a), W, H)
    for n, r, k in (("w1", 300, 0), ("w2", 170, 1), ("w3", 120, 2), ("w4", 250, 0)):
        add(n, f'<defs>{GOLD}</defs><g opacity="{.95 if r < 200 or k == 0 else .8}">{mandala(r, kind=k, line=3 if r > 200 else 2.2)}</g>', 2 * r, 2 * r)
    add("chain", f'<defs>{GOLD}{soft("z", 7)}</defs><g filter="url(#z)" opacity=".7">{chain(-10, W + 10, 416, colour="#120407")}{chain(-10, W + 10, 716, colour="#120407")}</g>{chain(-10, W + 10, 412)}{chain(-10, W + 10, 712)}', W, H)
    return ["layer back 0 0 1 0 1 0", "spin w1 60 70 0.95 2.0", "spin w2 372 150 0.95 -2.6", "spin w3 180 330 0.9 3.4", "spin w4 1790 990 0.55 -1.8", "spin w2 1500 1010 0.4 2.4",
            "layer chain 0 0 1 0 1 0", "glint 1880 412 40 412 7 16 2 30 1 0.82 0.45", "glint 40 712 1880 712 7 16 10 30 1 0.82 0.45", "dust 2 110 0 1080 12 1 0.8 0.5"]


GOLDEN = "#f3cf82"
WIDE = Wide(scene, LABELS="amiri", lines_at=(596,), room=1700, text="#fffaf2", number=GOLDEN, shadow="#160508",
            surah_at=Spot(1130, 250, 112, "#ffffff", room=560, above=140), juz_at=Spot(1130, 345, 40, "#f4d9c8", font="body"),
            reciter_at=Spot(960, 890, 84, GOLDEN, room=1000, before="القارئ /"), riwayah_at=Spot(960, 985, 46, "#f4d9c8", font="body"))
