"""Wide template: white minarets against a teal sky with moving clouds, cut by a slanted glass panel."""
import numpy as np

from .. import picture as p
from .ornament import bloom, mandala, ramp, soft
from .wide import Spot, Wide


def scene(add):
    W, H = 1920, 1080
    x, y = p.grid()
    a = p.photo("white_mosque", W, 1000, x=1, y=0, zoom=1.0)
    a = np.pad(a, ((0, 80), (0, 0), (0, 0)), "edge")
    a = np.roll(a, 90, 1)
    a[:, :90] = a[:, 90:91]
    blue = a[..., 2] - np.minimum(a[..., 0], a[..., 1])
    front = 1 - p.step(p.blur(blue, 1.2), .22, .42)
    sky = p.tone((.25 + .5 * (y / 800).clip(0, 1))[..., None], (0, "#04222c"), (.4, "#0f5566"), (1, "#8fd3d6"))
    stone = p.mix(a, p.tone(a, (0, "#06181d"), (.45, "#4e7f86"), (.8, "#f3e8d2"), (1, "#fffdf4")), .75)
    pic = p.mix(sky, stone, front)
    add("back", p.film(p.vignette(pic, .35)), W, H)
    add("sky", (1 - p.blur(front, 1)) * p.step(y, 760, 560), W, H)
    c = p.clouds("storm", 2900, H, .2, .85, "#ffffff", (.05, .75), y=0)
    add("clouds", c, c.shape[1], H)
    slant = f"M0 0H1290L560 {H}H0Z"
    t, b = 672, 890
    add("panel", f'''<defs>{soft("z", 22)}{ramp("s", ("#0b4452", .97), ("#0c5262", .93), ("#1a7484", .55))}{ramp("k", ("#03151b", .95), ("#06252e", .9), ("#03151b", .93), down=True)}{ramp("l", "#58c9d2", "#d8fbff", "#58c9d2")}</defs>
      <path d="M1290 0L560 {H}" stroke="#000" stroke-width="40" opacity=".55" filter="url(#z)"/><path d="{slant}" fill="url(#s)"/><path d="M1290 0L560 {H}" stroke="url(#l)" stroke-width="5"/><path d="M1322 0L592 {H}" stroke="#bff5f8" stroke-width="1.6" opacity=".6"/>
      <g opacity=".5">{bloom(560, 270, 330, "#2f8d9c", 16, 1.5)}</g><g transform="translate(300 10)" opacity=".28">{mandala(260, "#c9f7fa", 0, 2)}</g>
      <path d="M0 {t}H{W}V{b}H0Z" fill="#000" opacity=".7" filter="url(#z)"/><path d="M0 {t}H{W}V{b}H0Z" fill="url(#k)"/><path d="M0 {t}H{W}M0 {b}H{W}" stroke="url(#l)" stroke-width="3.5"/>
      <path d="M0 {b + 2}H{W}V{H}H0Z" fill="#0b1f25" opacity=".93"/><path d="M1920 {t}L1500 {t}L1920 560Z" fill="#1c8c9a" opacity=".7"/><path d="M1500 {t}L1920 560" stroke="#c9f7fa" stroke-width="3"/>''', W, H)
    return ["layer back 0 0 1 0 1 0", "drift clouds 0 20 0.85 sky", "layer panel 0 0 1 0 1 0", "glint 1290 0 838 668 5 15 2 34 0.7 1 1", "glint 1880 672 40 672 6 15 7 30 0.7 1 1",
            "dust 6 60 0 1080 12 0.8 1 1"]


WIDE = Wide(scene, LABELS="kufi", lines_at=(810,), room=1700, number="#9ff0f2", shadow="#001014",
            surah_at=Spot(560, 300, 118, "#ffffff", room=620, above=150), juz_at=Spot(560, 400, 42, "#d5f6f8", font="body"),
            reciter_at=Spot(1840, 1008, 64, "#ffffff", "right", room=1000, before="القارئ /"), riwayah_at=Spot(80, 1008, 48, "#bdeef0", "left", font="body"))
