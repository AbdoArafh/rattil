"""Wide template: Andalusian arches mirrored in a pool that ripples, with the verse on the water."""
import numpy as np

from .. import picture as p
from .ornament import ramp
from .wide import Spot, Wide


def scene(add):
    W, H = 1920, 1080
    x, y = p.grid()
    a = p.photo("pool", x=.52, y=.30, zoom=1.06)
    a = p.levels(a, .02, .95, .95)
    a = p.mix(a, p.tone(a, (0, "#120a12"), (.4, "#7a4a2a"), (.7, "#edbf7c"), (1, "#fff4d8")), .55)
    line = 618
    a = a * np.where(y > line, .52, 1)[..., None]
    a = p.mix(a, a * p.colour("#6f9bb8") * 1.1, .55 * p.step(y, line, line + 60))
    a = a * (1 - .35 * p.step(y, 760, 1080))[..., None]
    lamp = sum(np.exp(-np.hypot((x - cx) / 150, (y - 420) / 170) ** 2) for cx in (330, 640, 965, 1290, 1600))
    a = p.screen(a, lamp[..., None] * p.colour("#ffb350") * .28)
    add("back", p.film(p.vignette(a, .45)), W, H)
    add("water", p.step(y, line + 6, line + 40), W, H)
    add("lit", (lamp / lamp.max()).astype(np.float32), W, H)
    add("line", f'<defs>{ramp("l", ("#ffe2a8", 0), "#ffe9bf", ("#ffe2a8", 0))}</defs><path d="M460 948H1460" stroke="url(#l)" stroke-width="2.5"/>', W, H)
    return ["layer back 0 0 1 0 1 0", "shimmer 3 lit 0.7 500 500 14", "ripple water 15 54 6", "mist 7 560 760 5 6 0.14 1 0.9 0.72", "layer line 0 0 1 0 1 0",
            "glint 1440 948 480 948 6 14 3 24 1 0.85 0.55", "dust 5 110 0 1080 12 1 0.85 0.55"]


WIDE = Wide(scene, LABELS="kufi", TEXT_SIZE=100, lines_at=(868,), room=1740, number="#ffd891", shadow="#0a0608", shadow_strength=1, shadow_size=10,
            surah_at=Spot(960, 1032, 62, "#ffe9bf", room=620), juz_at=Spot(1840, 1032, 38, "#f3e4cb", "right", font="body"),
            reciter_at=Spot(80, 1032, 52, "#ffffff", "left", room=560), riwayah_at=Spot(80, 80, 40, "#fff3dc", "left", font="body"))
