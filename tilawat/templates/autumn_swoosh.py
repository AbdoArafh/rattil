"""Wide template: a sunlit forest behind silver curves, on red and blue, with falling leaves."""
from .. import picture as p
from .ornament import SILVER, city, mandala, ramp, soft
from .wide import Spot, Wide

LEAF = "M50 6C58 22 72 18 78 14 76 28 80 36 94 40 82 48 80 56 84 68 72 64 62 66 54 80L52 96H48L46 80C38 66 28 64 16 68 20 56 18 48 6 40 20 36 24 28 22 14 28 18 42 22 50 6Z"


def leaf(a, b):
    return f'<defs>{ramp("l", a, b, down=True)}</defs><path d="{LEAF}" fill="url(#l)"/><path d="M50 94V20M50 60L24 40M50 60L76 40M50 76L34 62M50 76L66 62" stroke="#5a1c08" stroke-width="1.6" fill="none" opacity=".6"/>'


def scene(add):
    W, H = 1920, 1080
    x, y = p.grid()
    a = p.photo("sunlit_forest", 1150, 660, x=.9, y=.75, zoom=1.0)
    a = p.mix(a, p.tone(a, (0, "#1a0804"), (.35, "#8a3c10"), (.65, "#f0a23a"), (1, "#fff3cf")), .62)
    a = p.levels(a, .02, .92, .85)
    add("forest", a, 1150, 660)
    add("glade", p.step(p.grid(1150, 660)[1], 100, 300) * 1.0, 1150, 660)
    hole = "M-20 -20H640C850 110 1000 300 1060 500C870 640 400 640 -20 420Z"
    add("panel", f'''<defs>{SILVER}{soft("z", 18)}{soft("y", 60)}{ramp("r", "#5b0f1d", "#8f1628", "#c22a3c")}{ramp("u", "#0b3a63", "#12557f", "#3a1440", "#6a1230")}{ramp("d", ("#04121f", 0), ("#020a14", .85), down=True)}
        {ramp("k", ("#020d1a", .86), ("#0a1326", .7), ("#30060f", .82))}<mask id="m"><path d="M0 0H{W}V{H}H0Z" fill="#fff"/><path d="{hole}" fill="#000"/></mask></defs>
      <g mask="url(#m)"><path d="M0 0H{W}V{H}H0Z" fill="url(#r)"/><path d="M1500 -100C1400 200 1250 420 1060 500L1920 620V-100Z" fill="#e0485a" opacity=".25" filter="url(#y)"/>
        <g opacity=".13" transform="translate(1270 -120)">{mandala(420, "#ffd9d0", 0, 3)}</g>
        <path d="M0 410C480 700 900 640 1130 520C1380 390 1560 250 1920 262V{H}H0Z" fill="#000" opacity=".45" filter="url(#z)"/>
        <path d="M0 410C480 700 900 640 1130 520C1380 390 1560 250 1920 262V{H}H0Z" fill="url(#u)"/>
        <g opacity=".12" transform="translate(900 420)">{mandala(330, "#ffb7c0", 2, 3)}</g>
        <path d="{city(W, 985, 1, 100)}" fill="#020c18" opacity=".5"/><path d="M0 800H{W}V{H}H0Z" fill="url(#d)"/></g>
      <path d="M0 455C440 720 880 690 1140 560C1390 430 1600 300 1920 330" fill="none" stroke="#fff" stroke-width="2" opacity=".35"/>
      <path d="{hole}" fill="none" stroke="#000" stroke-width="26" opacity=".5" filter="url(#z)"/><path d="{hole}" fill="none" stroke="url(#sv)" stroke-width="13"/>
      <path d="M1064 506C1330 420 1540 236 1920 246" fill="none" stroke="url(#sv)" stroke-width="9"/><path d="M1064 520C1340 440 1550 262 1920 274" fill="none" stroke="#ff8f9c" stroke-width="2.5" opacity=".7"/>
      <path d="M0 676H{W}V876H0Z" fill="url(#k)"/><path d="M0 676H{W}M0 876H{W}" stroke="url(#sv)" stroke-width="2.5" opacity=".75"/>''', W, H)
    add("leaf1", leaf("#ffb43a", "#c84a12"), 100, 100)
    add("leaf2", leaf("#e8552c", "#8a1a10"), 100, 100)
    return ["layer forest 0 0 1 0 1 0", "rays 1060 20 900 0.30 1 0.8 0.45", "mist 3 80 520 4 7 0.12 1 0.85 0.6", "leaves leaf1 11 6 0 640 46 0.2", "layer panel 0 0 1 0 1 0",
            "glint 1062 503 1915 246 5 14 2 34 1 0.92 0.9", "glint 40 430 1050 508 5 14 7 30 1 0.95 0.9", "leaves leaf2 5 5 0 1080 40 0.25", "leaves leaf1 9 5 0 1080 52 0.3",
            "dust 4 60 0 1080 12 1 0.8 0.6"]


WIDE = Wide(scene, LABELS="ruqaa", lines_at=(802,), room=1700, number="#ffd48a", shadow="#050008",
            surah_at=Spot(1500, 590, 84, "#ffffff", room=700, above=110), juz_at=Spot(1840, 96, 40, "#ffe3dc", "right", font="body"),
            reciter_at=Spot(1840, 985, 68, "#ffffff", "right", room=900, before="القارئ /"), riwayah_at=Spot(80, 985, 48, "#d7ecff", "left", font="body"))
