"""Wide template: the northern lights dancing over snow, with the verse on the snow and nothing else in the way."""
from .. import picture as p
from .ornament import ramp
from .wide import Spot, Wide


def scene(add):
    W, H = 1920, 1080
    x, y = p.grid()
    a = p.photo("aurora2", x=.5, y=.35, zoom=1.0)
    a = p.levels(a, .0, .88, .95)
    a = a * (1 - .62 * p.step(y, 560, 800))[..., None]
    a = p.mix(a, a * p.colour("#7fb8d8"), .5 * p.step(y, 560, 700))
    add("back", p.film(p.vignette(a, .4), amount=.012), W, H)
    green = p.step(p.blur(a[..., 1] - a[..., 0], 12), .02, .2) * p.step(y, 640, 500)
    add("lit", p.blur(green, 10), W, H)
    add("line", f'<defs>{ramp("l", ("#9ff7cf", 0), "#c8ffe6", ("#9ff7cf", 0))}</defs><path d="M560 880H1360" stroke="url(#l)" stroke-width="2.5"/>', W, H)
    return ["layer back 0 0 1 0 1 0", "sway lit 26 330 11", "shimmer 4 lit 1.9 420 1500 9", "stars 6 150 0 420 0.85 1 0.95", "mist 9 520 760 5 7 0.20 0.45 0.85 0.75",
            "layer line 0 0 1 0 1 0", "glint 1340 880 580 880 5 13 3 22 0.6 1 0.85", "dust 4 90 300 1080 9 0.8 1 0.95"]


WIDE = Wide(scene, LABELS="amiri", TEXT_SIZE=104, lines_at=(805,), room=1720, number="#a6ffd8", shadow="#02101a", shadow_strength=1, shadow_size=9,
            surah_at=Spot(960, 965, 66, "#eafff6", room=800), juz_at=Spot(1840, 90, 38, "#dff7ee", "right", font="body"),
            reciter_at=Spot(960, 1035, 46, "#c9f3e2", room=900, font="body"), riwayah_at=Spot(80, 90, 38, "#dff7ee", "left", font="body"))
