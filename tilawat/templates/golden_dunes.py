"""Wide template: warm dunes under blowing sand, the verse written large in the open sky."""
import numpy as np

from .. import picture as p
from .ornament import mandala
from .wide import Spot, Wide


def scene(add):
    W, H = 1920, 1080
    x, y = p.grid()
    a = p.photo("dunes", x=.5, y=.80, zoom=1.0)
    a = p.mix(a, p.tone(a, (0, "#2a0f04"), (.35, "#9c4a14"), (.62, "#e79a45"), (.85, "#fbdca2"), (1, "#fff6dc")), .7)
    sun = np.exp(-np.hypot((x - 1500) / 620, (y - 300) / 330) ** 2)
    a = p.screen(a, sun[..., None] * p.colour("#ffdf9a") * .55)
    a = a * (1 - .30 * p.step(y, 800, 1080))[..., None]
    a = p.draw(a, f'<g opacity=".13" transform="translate(440 -340)">{mandala(520, "#8a4312", 0, 3)}</g>')
    add("back", p.film(p.vignette(a, .35)), W, H)
    add("sand", p.step(y, 380, 520), W, H)
    return ["layer back 0 0 1 0 1 0", "shimmer 8 sand 0.28 900 300 6", "mist 5 330 640 6 34 0.40 1 0.86 0.6", "mist 11 620 1000 4 60 0.26 1 0.80 0.5", "glow 1500 260 420 260 0.12 0.08 0.03 0.4 11",
            "dust 6 160 200 1080 10 1 0.9 0.65"]


WIDE = Wide(scene, LABELS="ruqaa", TEXT_SIZE=108, lines_at=(262,), room=1740, text="#4a1c05", number="#a3470c", shadow="#fff1cc", shadow_strength=.9, shadow_size=9,
            surah_at=Spot(960, 96, 64, "#7a3208", room=900, above=78), juz_at=Spot(1840, 1040, 40, "#fff0cf", "right", font="body"),
            reciter_at=Spot(960, 1005, 66, "#ffffff", room=760), riwayah_at=Spot(80, 1040, 40, "#fff0cf", "left", font="body"))
