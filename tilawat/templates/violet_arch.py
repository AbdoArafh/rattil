"""Wide template: a mosque at nightfall behind a great ring, storm clouds, and an ornate silver bar."""
import numpy as np

from .. import picture as p
from .ornament import SILVER, cartouche, mandala, petal, ramp, ring, soft
from .wide import Spot, Wide


def scene(add):
    W, H = 1920, 1080
    x, y = p.grid()
    s = p.photo("silhouette", W, H, x=.5, y=.30, zoom=1.12)
    a = p.tone(p.levels(p.light(s)[..., None], .05, .97, 1.6), (0, "#07060f"), (.3, "#2b2947"), (.6, "#6c6a98"), (1, "#cfcbe8"))
    front = 1 - p.step(p.blur(s[..., 2], 1.3), .30, .46)
    a = a * (1 - .45 * front)[..., None]
    d = np.hypot(x - 960, y - 560)
    out = p.step(d, 742, 746)
    a = a * (1 - .5 * np.exp(-((d - 745) / 40) ** 2))[..., None]
    a = p.mix(a, a * .55 + p.colour("#5a5680") * .30, out)
    a = p.vignette(a, .4)
    add("back", p.film(a), W, H)
    add("sky", (1 - p.blur(front, 1.5)) * p.step(y, 900, 640), W, H)
    c = p.clouds("storm", 2900, H, .14, .8, "#c9c6ea", (0, .85), y=0)
    add("clouds", c, c.shape[1], H)
    r = 780
    add("ring", f'<g opacity=".34">{mandala(r, "#d8d4f4", 1, 3)}</g>', 2 * r, 2 * r)
    add("hole", f'<defs>{SILVER}</defs><path d="{ring(960, 560, 745)}{ring(960, 560, 733)}" fill="none" stroke="url(#sv)" stroke-width="3" opacity=".85"/>', W, H)
    t, h, m = 610, 216, 718
    tip = lambda cx, u: "".join(petal(cx, m, 6, r1, (0 if u > 0 else 3.1416) + t0, w) for t0, r1, w in ((0, 84, 15), (.75, 62, 13), (-.75, 62, 13), (1.5, 54, 11), (-1.5, 54, 11))) + ring(cx, m, 11)
    add("bar", f'''<defs>{SILVER}{soft("z", 18)}{ramp("k", "#1c1a30", "#3a3858", "#141224", down=True)}</defs>
      <path d="{cartouche(66, t - 14, W - 132, h + 28, 120)}" fill="#000" opacity=".7" filter="url(#z)"/><path d="{cartouche(66, t - 14, W - 132, h + 28, 120)}" fill="#5b5690" stroke="url(#sv)" stroke-width="4"/>
      <path d="{cartouche(98, t, W - 196, h, 112)}" fill="url(#k)" stroke="url(#sv)" stroke-width="3"/><path d="{tip(62, -1)}{tip(W - 62, 1)}" fill="url(#sv)" stroke="#2b2947" stroke-width="1.5"/>''', W, H)
    return ["layer back 0 0 1 0 1 0", "drift clouds 0 18 0.75 sky", "spin ring 960 560 0.5 0.9", "layer hole 0 0 1 0 1 0", "glow 960 300 700 260 0.05 0.05 0.10 0.5 8", "layer bar 0 0 1 0 1 0",
            "glint 1760 596 160 596 6 15 2 34 0.85 0.85 1", "glint 160 840 1760 840 6 15 9 28 0.85 0.85 1", "dust 6 80 0 1080 12 0.85 0.85 1"]


WIDE = Wide(scene, LABELS="kufi", lines_at=(744,), room=1480, number="#d3ccff", shadow="#05040c",
            surah_at=Spot(960, 330, 110, "#ffffff", room=800, above=140), juz_at=Spot(960, 430, 42, "#e2def8", font="body"),
            reciter_at=Spot(960, 942, 66, "#ffffff", room=1000, before="القارئ /"), riwayah_at=Spot(960, 1024, 44, "#dcd8f4", font="body"))
