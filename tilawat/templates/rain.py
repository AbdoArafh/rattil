"""Wide template: rain over a misty pine forest."""
from .. import picture as p
from .wide import Spot, Wide


def scene(add):
    W, H = 1920, 1080
    x, y = p.grid()
    a = p.photo("pines", x=.5, y=.8, zoom=1.0)
    a = p.tone(p.levels(a, .02, .92, 1.15), (0, "#04090c"), (.25, "#16303a"), (.55, "#54737e"), (.85, "#a8bcc4"), (1, "#dfe9ec"), keep=.25)
    add("back", p.film(p.vignette(a, .5)), W, H)
    add("trees", p.step(y, 420, 820), W, H)
    return ["layer back 0 0 1 0 1 0", "sway trees 4 150 7", "mist 4 160 760 7 16 0.50 0.78 0.85 0.88", "mist 12 420 980 5 -13 0.32 0.62 0.72 0.76",
            "rain 3 420 1080 46 1250 0.09 0.34 0.85 0.93 0.97", "rain 8 130 1080 110 2100 0.09 0.42 0.92 0.97 1"]


WIDE = Wide(scene, LABELS="amiri", TEXT_SIZE=108, lines_at=(700,), room=1740, number="#cfe9f2", shadow="#03090d", shadow_strength=1, shadow_size=10,
            surah_at=Spot(1840, 960, 76, "#ffffff", "right", room=800, above=90), juz_at=Spot(1840, 1028, 38, "#d5e3e8", "right", font="body"),
            reciter_at=Spot(80, 960, 58, "#ffffff", "left", room=800), riwayah_at=Spot(80, 1028, 38, "#d5e3e8", "left", font="body"))
