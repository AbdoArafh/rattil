"""Wide template: lit minarets under a moving blue night sky, a tiled medallion and a dark bar for the verse."""
import math


from .. import picture as p
from .ornament import SILVER, bloom, city, mandala, petal, ramp, ring, soft
from .wide import Spot, Wide

NIGHT = ((0, "#02051c"), (.12, "#0a1a5c"), (.35, "#2a55c8"), (.6, "#78a8ff"), (1, "#f2f8ff"))


def tiles(r):
    """A ring of blue tiles with a dark middle"""
    n, d, e = 16, "", ""
    for i in range(n):
        a, b = math.tau * i / n, math.tau / n * .42
        q = lambda k, t: f"{r + r * k * math.cos(a + t):.1f} {r + r * k * math.sin(a + t):.1f}"
        d += f"M{q(.93, -b)}L{q(.93, b)}L{q(.82, b * 1.1)}L{q(.70, 0)}L{q(.82, -b * 1.1)}Z"
        e += petal(r, r, r * .74, r * .92, a, r * .045)
    return (f'<defs>{ramp("t", "#2d7fd8", "#b9ecff", "#4aa0ea", down=True)}{ramp("m", "#0a1440", "#02061c", down=True)}</defs>'
            f'<path d="{ring(r, r, r * .985)}" fill="#0e3f96"/><path d="{ring(r, r, r * .985)}{ring(r, r, r * .95)}" fill="none" stroke="#a9e2ff" stroke-width="3"/>'
            f'<path d="{d}" fill="url(#t)" stroke="#e4f8ff" stroke-width="2"/><path d="{e}" fill="#0f4aa8" stroke="#d8f4ff" stroke-width="1.5"/>'
            f'<path d="{ring(r, r, r * .67)}" fill="url(#m)" stroke="#9fdcff" stroke-width="4"/><path d="{ring(r, r, r * .635)}" fill="none" stroke="#4f8fe0" stroke-width="1.5"/>')


def scene(add):
    W, H = 1920, 1080
    a = p.photo("night_mosque", x=1, y=.12, zoom=1.12)
    x, y = p.grid()
    sky = 1 - p.step(p.blur(p.light(a), 3), .10, .2)
    a = p.tone(p.levels(p.light(a)[..., None], .03, .85, .8), *NIGHT)
    a = p.screen(a, p.colour("#2446b8") * p.step(y, 60, 700)[..., None] * .55 * sky[..., None])
    a = p.vignette(a, .45)
    a = p.draw(a, f'<g opacity=".16">{"<g transform=%s>" % chr(34)}translate(60 -230)">{mandala(520, "#bfe0ff", 1)}</g></g>')
    a = p.draw(a, f'<defs>{ramp("c", "#0b1c66", "#01030f", down=True)}</defs><path d="{city(W, 1000, 2, 90)}" fill="url(#c)"/>')
    add("back", p.film(a), W, H)
    add("sky", p.blur(sky * (1 - p.step(y, 420, 650)), 4), W, H)
    c = p.clouds("storm", 2900, H, .16, .85, "#9dbcff", (0, .72), y=0, zoom=1.0)
    add("clouds", c, c.shape[1], H)
    t, b, m = 640, 862, 751
    corner = lambda cx: f'<g>{bloom(cx, m, 92, "#bfefff", 12)}<path d="{ring(cx, m, 100)}{ring(cx, m, 94)}" fill="none" stroke="#8fd8ff" stroke-width="2.5"/></g>'
    add("bar", f'''<defs>{SILVER}{soft("z", 16)}{ramp("b", "#15348f", "#2f7fd6", "#15348f")}{ramp("k", "#000318", "#050d33", "#00020f", down=True)}</defs>
      <path d="M0 {t}H{W}V{b}H0Z" fill="#000" opacity=".7" filter="url(#z)"/><path d="M0 {t}H{W}V{b}H0Z" fill="url(#b)"/>{corner(28)}{corner(W - 28)}
      <path d="M0 {t}H{W}M0 {b}H{W}" stroke="#a9d8ff" stroke-width="3.5"/><path d="M0 {t + 9}H{W}M0 {b - 9}H{W}" stroke="#6fb0f0" stroke-width="1.2"/>
      <rect x="112" y="{t + 16}" width="{W - 224}" height="{b - t - 32}" rx="95" fill="url(#k)" stroke="#8fc6ff" stroke-width="3"/>
      <rect x="1040" y="908" width="800" height="118" rx="59" fill="#04103c" fill-opacity=".82" stroke="#5f9ae8" stroke-width="2.5"/>''', W, H)
    add("ring", tiles(300), 600, 600)
    return ["layer back 0 0 1 0 1 0", "drift clouds 0 13 0.62 sky", "stars 5 70 0 420 0.8 0.9 1",
            "glow 1330 330 260 330 0.05 0.10 0.22 0.3 9", "mist 4 420 700 4 6 0.22 0.45 0.62 1",
            "spin ring 420 300 1 2.2", "layer bar 0 0 1 0 1 0", "glint 1880 640 40 640 6 15 2 34 0.6 0.85 1", "glint 40 862 1880 862 6 15 9 26 0.5 0.75 1",
            "dust 8 60 0 1080 14 0.7 0.85 1"]


WIDE = Wide(scene, LABELS="kufi", lines_at=(778,), room=1560, number="#9fe0ff", shadow="#000214",
            surah_at=Spot(420, 268, 82, "#ffffff", room=350, above=95, split=1.25), juz_at=Spot(1840, 80, 38, "#dbe9ff", "right", font="body"),
            reciter_at=Spot(1440, 985, 56, "#ffffff", room=700, before="القارئ /"), riwayah_at=Spot(80, 985, 46, "#cfe2ff", "left", font="body"))
