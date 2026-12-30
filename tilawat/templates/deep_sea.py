"""Wide template: sunbeams falling through turquoise water, with rising bubbles."""
from .. import picture as p
from .ornament import ramp
from .wide import Spot, Wide


def scene(add):
    W, H = 1920, 1080
    x, y = p.grid()
    a = p.photo("underwater", x=.5, y=.0, zoom=1.0)
    a = p.mix(a, p.tone(a, (0, "#001a26"), (.4, "#026a80"), (.7, "#2cc0c6"), (1, "#f2ffff")), .55)
    a = a * (1 - .35 * p.step(y, 250, 900))[..., None]
    add("back", p.film(p.vignette(a, .55), amount=.01), W, H)
    add("all", p.step(y, 1080, 300), W, H)
    b = '<radialGradient id="q" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#dff" stop-opacity=".05"/><stop offset=".78" stop-color="#cff" stop-opacity=".18"/><stop offset=".95" stop-color="#fff" stop-opacity=".75"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
    add("bubble", f'<defs>{b}</defs><circle cx="30" cy="30" r="28" fill="url(#q)"/><ellipse cx="20" cy="17" rx="7" ry="4" fill="#fff" opacity=".85" transform="rotate(-35 20 17)"/>', 60, 60)
    add("line", f'<defs>{ramp("l", ("#bffcff", 0), "#e8ffff", ("#bffcff", 0))}</defs><path d="M610 700H1310" stroke="url(#l)" stroke-width="2.5"/>', W, H)
    return ["layer back 0 0 1 0 1 0", "shimmer 6 all 0.9 330 2600 12", "rays 1010 -260 1700 0.42 0.55 0.95 0.95", "ripple all 7 210 9", "bubbles bubble 5 26 1080 0 62", "layer line 0 0 1 0 1 0",
            "glint 1290 700 630 700 5 13 3 22 0.7 1 1", "dust 9 120 0 1080 22 0.75 1 1"]


WIDE = Wide(scene, LABELS="kufi", TEXT_SIZE=108, lines_at=(612,), room=1740, number="#aef6ff", shadow="#00242e", shadow_strength=1, shadow_size=9,
            surah_at=Spot(960, 800, 76, "#ffffff", room=900), juz_at=Spot(960, 868, 38, "#d3fbff", font="body"),
            reciter_at=Spot(1840, 1010, 52, "#ffffff", "right", room=800), riwayah_at=Spot(80, 1010, 40, "#d3fbff", "left", font="body"))
