"""Wide template: a pink mosque at dusk inside a glass disc, over a crimson band with a running vine."""
import numpy as np

from .. import picture as p
from .ornament import mandala, ramp, scroll, soft
from .wide import Spot, Wide


def scene(add):
    W, H = 1920, 1080
    x, y = p.grid()
    base = p.tone((p.noise(4, cells=4, octaves=5) * .5 + .28 * (1 - y / H) + .1)[..., None], (0, "#2a0f2c"), (.5, "#6b3566"), (1, "#b57aa8"))
    base = p.draw(base, "".join(f'<g opacity="{o}" transform="translate({cx - r} {cy - r})">{mandala(r, "#f3c6ea", k, 3)}</g>' for cx, cy, r, k, o in ((250, 180, 330, 0, .16), (1700, 560, 420, 1, .13), (980, 960, 300, 2, .12), (30, 960, 300, 0, .12))))
    base = p.vignette(base, .5)
    m = p.photo("pink_mosque", 1240, 760, x=.22, y=.35, zoom=1.12)
    m = p.mix(m, p.tone(p.levels(m, .03, .9, .85), (0, "#2b0828"), (.3, "#8a2f78"), (.6, "#ee8fce"), (1, "#fff2fb")), .72)
    cx, cy, r = 960, 600, 520
    d = np.hypot(x - cx, y - cy)
    disc = 1 - p.step(d, r - 1.5, r + 1.5)
    back = base * (1 - .55 * (y < 640) * np.exp(-((d - r).clip(0) / 46) ** 2))[..., None]
    pic = base.copy()
    pic[0:760, cx - 620:cx + 620] = m
    gx = np.exp(-((d - r * .93) / 34) ** 2) * p.step(cy - y, 0, 420)
    pic = p.screen(pic * (1 - .35 * p.step(d, r * .75, r))[..., None], gx[..., None] * p.colour("#ffe4f8") * .75)
    a = p.mix(back, pic, disc * (y < 640))
    add("back", p.film(a), W, H)
    add("sky", disc * p.step(p.blur(p.light(a), 2), .3, .5) * p.step(p.grid()[1], 470, 300) * (np.abs(x - 830) > 210), W, H)
    c = p.clouds("rays", 2900, H, .35, 1, "#ffe6f7", (0, .6), y=.1)
    add("clouds", c, c.shape[1], H)
    t, b = 612, 834
    add("band", f'''<defs>{soft("z", 20)}{ramp("k", "#1d0210", "#5d0a2a", "#1d0210", down=True)}{ramp("e", ("#1a000c", .85), ("#1a000c", 0), ("#1a000c", .85))}{ramp("o", "#7d1a48", "#3a0a2c", down=True)}{ramp("s", "#f7b9d2", "#fff", "#f7b9d2")}</defs>
      <path d="M0 {t}H{W}V{b}H0Z" fill="#000" opacity=".75" filter="url(#z)"/>
      <path d="M260 {b}A330 330 0 0 0 860 {b}Z" fill="#000" opacity=".5" filter="url(#z)"/><path d="M270 {b}A300 215 0 0 0 850 {b}Z" fill="url(#o)" stroke="#f2a9cc" stroke-width="3"/>
      <path d="M0 {t}H{W}V{b}H0Z" fill="url(#k)"/><g opacity=".5" transform="translate(0 {t + 10})">{scroll(W, b - t - 20, "#c02350", 4)}</g>
      <path d="M0 {t}H{W}V{b}H0Z" fill="url(#e)"/><path d="M0 {t}H{W}M0 {b}H{W}" stroke="url(#s)" stroke-width="3"/><path d="M0 {t + 10}H{W}M0 {b - 10}H{W}" stroke="#d6688f" stroke-width="1.2"/>''', W, H)
    return ["layer back 0 0 1 0 1 0", "drift clouds 0 12 0.30 sky", "glow 960 300 420 260 0.12 0.05 0.10 0.4 10", "layer band 0 0 1 0 1 0",
            "glint 1880 612 40 612 6 14 2 34 1 0.75 0.9", "glint 40 834 1880 834 6 14 9 28 1 0.7 0.85", "dust 6 110 0 1080 13 1 0.8 0.95"]


WIDE = Wide(scene, LABELS="kufi", lines_at=(750,), room=1680, number="#ffc7dd", shadow="#1c0010", shadow_strength=1,
            surah_at=Spot(560, 940, 70, "#ffffff", room=390, above=85), juz_at=Spot(1850, 90, 40, "#ffe6f6", "right", font="body"),
            reciter_at=Spot(1840, 965, 64, "#ffffff", "right", room=860, before="القارئ /"), riwayah_at=Spot(60, 90, 46, "#ffe6f6", "left", font="body"))
