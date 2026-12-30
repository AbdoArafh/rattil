"""Wide template: one tree under the Milky Way, with twinkling stars and now and then a falling one."""
from .. import picture as p
from .wide import Spot, Wide


def scene(add):
    W, H = 1920, 1080
    x, y = p.grid()
    a = p.photo("milky", x=.6, y=.62, zoom=1.02, flip=True)
    a = p.levels(a, .015, .72, .82)
    ground = p.step(y, 835, 880)
    add("back", p.film(p.vignette(a, .4), amount=.012), W, H)
    band = p.step(p.blur(p.light(a), 26), .12, .34) * (1 - ground)
    add("lit", band, W, H)
    return ["layer back 0 0 1 0 1 0", "shimmer 9 lit 0.7 500 500 7", "stars 12 240 0 800 0.92 0.9 1", "glow 500 860 900 90 0.10 0.09 0.02 0.3 12",
            "glint 1650 60 1180 300 1.1 23 6 13 1 0.95 1", "glint 1250 40 900 190 0.9 31 17 11 0.9 0.95 1", "mist 6 700 900 6 8 0.16 0.45 0.42 0.35"]


WIDE = Wide(scene, LABELS="ruqaa", TEXT_SIZE=106, lines_at=(560,), room=1740, number="#d9b8ff", shadow="#05020c", shadow_strength=1, shadow_size=10,
            surah_at=Spot(1840, 985, 84, "#f1e6ff", "right", room=800, above=95), juz_at=Spot(1840, 1045, 36, "#cfc4de", "right", font="body"),
            reciter_at=Spot(960, 1000, 54, "#ffffff", room=700), riwayah_at=Spot(80, 1000, 40, "#cfc4de", "left", font="body"))
