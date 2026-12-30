"""Wide template: a full moon over still water between dark cliffs, with the verse on a sheer band."""
import numpy as np

from .. import picture as p
from .ornament import ramp, soft
from .wide import Spot, Wide


def scene(add):
    W, H = 1920, 1080
    x, y = p.grid()
    s = p.photo("canyon", W, H, x=.5, y=.62, zoom=1.0)
    l = p.levels(p.light(s), .02, .92)
    sky = p.step(p.blur(l, 2.5), .5, .68) * p.step(y, 690, 640)
    a = p.tone(l[..., None] ** 1.05, (0, "#020406"), (.25, "#1a2520"), (.5, "#4d5a4c"), (.8, "#93a4b0"), (1, "#c8d6ea"))
    night = p.tone((y / 700).clip(0, 1)[..., None], (0, "#040812"), (.5, "#1a2b48"), (.85, "#5d7695"), (1, "#a9bccb"))
    a = p.mix(a * .8, night, sky)
    mx, my, r = 1000, 215, 62
    halo = np.exp(-np.hypot(x - mx, y - my) / 210)
    a = p.screen(a, halo[..., None] * p.colour("#8fa9cf") * .75 * (.35 + .65 * sky)[..., None])
    moon = p.photo("moon", 2 * r + 12, 2 * r + 12)
    disc = p.step(np.hypot(*(v - r - 6 for v in p.grid(2 * r + 12, 2 * r + 12))), r + 1, r - 2)
    box = (slice(my - r - 6, my + r + 6), slice(mx - r - 6, mx + r + 6))
    a[box] = p.mix(a[box], p.tone(p.levels(moon, .05, .8), (0, "#8b95a5"), (1, "#fffdf2")), disc)
    path = np.exp(-((x - mx) / (40 + (y - 690).clip(0) * .42)) ** 2) * p.step(y, 690, 720)
    a = p.screen(a, path[..., None] * p.colour("#cfe0f6") * (.32 + .4 * p.noise(8, cells=22, octaves=4, stretch=6))[..., None])
    add("back", p.film(p.vignette(a, .45)), W, H)
    add("sky", p.blur(sky, 2) * p.step(np.hypot(x - mx, y - my), r + 4, r + 60), W, H)
    add("water", p.step(y, 690, 712), W, H)
    c = p.clouds("storm", 2900, H, .2, .9, "#aebfd8", (0, .62), y=0)
    add("clouds", c, c.shape[1], H)
    t, b = 742, 950
    add("band", f'''<defs>{soft("z", 14)}{ramp("k", ("#3b4030", .72), ("#565c46", .66), ("#2c3024", .78), down=True)}{ramp("e", ("#e8edd2", 0), "#f4f7e2", ("#e8edd2", 0))}</defs>
      <path d="M0 {t}H{W}V{b}H0Z" fill="#000" opacity=".45" filter="url(#z)"/><path d="M0 {t}H{W}V{b}H0Z" fill="url(#k)"/><path d="M0 {b}H{W}V{H}H0Z" fill="#070a08" opacity=".78"/><path d="M0 {t}H{W}M0 {b}H{W}" stroke="url(#e)" stroke-width="3"/>''', W, H)
    return ["layer back 0 0 1 0 1 0", "stars 9 90 0 420 0.85 0.92 1", "drift clouds 0 11 0.45 sky", "ripple water 15 34 5", f"glow {mx} {my} 240 220 0.10 0.13 0.18 0.4 9", "mist 4 520 760 5 6 0.35 0.62 0.72 0.82",
            "layer band 0 0 1 0 1 0", "glint 1880 742 40 742 7 17 3 26 0.9 1 0.85", "dust 3 40 300 1080 9 0.85 0.95 1"]


WIDE = Wide(scene, LABELS="amiri", lines_at=(874,), room=1720, number="#f0e3a8", shadow="#050804", shadow_strength=1,
            surah_at=Spot(80, 130, 92, "#f3f6ff", "left", room=700, above=105), juz_at=Spot(1840, 100, 42, "#dfe8f8", "right", font="body"),
            reciter_at=Spot(1840, 1040, 58, "#f4f6e6", "right", room=1000, before="القارئ /"), riwayah_at=Spot(80, 1040, 46, "#dfe5cc", "left", font="body"))
