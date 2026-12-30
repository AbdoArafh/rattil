"""Wide template: an olive branch in soft light beside a clear side for the verse, in two lines."""
from .. import picture as p
from .ornament import ramp
from .wide import Spot, Wide


def scene(add):
    W, H = 1920, 1080
    x, y = p.grid()
    a = p.photo("olive", x=.86, y=.45, zoom=1.22, flip=False)
    a = p.levels(a, .0, .92, .92)
    clear = p.step(x, 560, 960)
    soft = p.blur(a, 40)
    dark = p.tone(p.light(soft)[..., None], (0, "#0b1206"), (.4, "#2a3a18"), (1, "#8f9a5a"))
    a = p.mix(a, dark * .75, clear * .93)
    add("back", p.film(p.vignette(a, .4)), W, H)
    add("branch", p.step(x, 1000, 300) * p.step(y, 0, 300), W, H)
    add("line", f'<defs>{ramp("l", ("#e9d48a", 0), "#f7e9b4", ("#e9d48a", 0))}</defs><path d="M1010 770H1760" stroke="url(#l)" stroke-width="2.5"/>', W, H)
    return ["layer back 0 0 1 0 1 0", "sway branch 9 420 6", "rays 300 -200 1500 0.20 1 0.95 0.65", "layer line 0 0 1 0 1 0", "glint 1750 770 1020 770 5 13 3 22 1 0.95 0.6", "dust 7 130 0 1080 13 1 0.97 0.7"]


WIDE = Wide(scene, LABELS="amiri", TEXT_SIZE=80, lines_at=(520, 670), room=1060, middle=1340, number="#f2df95", shadow="#0a1005", shadow_strength=1,
            surah_at=Spot(1385, 250, 116, "#f7e9b4", room=800, above=140), juz_at=Spot(1385, 368, 38, "#e4e6cc", font="body"),
            reciter_at=Spot(1385, 870, 66, "#ffffff", room=800), riwayah_at=Spot(1385, 940, 40, "#e4e6cc", font="body"))
