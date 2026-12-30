"""Vertical template: the sun rising over desert dunes, with soft rays and drifting sand."""
import math

from .vertical import Look

LABELS = "ruqaa"
LOOK = Look(waiting="#ffe9dc", said="#ffffff", now="#ffd23d", glow="#ff7a00", inner_glow="#ffb52e", shadow="#1c0716",
            waiting_opacity=0.6, word_shadow=0.85, middle=790, surah="#ffe0a8", ayahs="#ffeadd", reciter="#fff1e0")
SUN = (390, 1190)


def dune(w, h, crest, fill, rim):
    """A smooth dune from its crest: a list of (x, height above the bottom)"""
    pts = [(x, h - y) for x, y in crest]
    d = f"M{pts[0][0]} {pts[0][1]}"
    for (a, b), (c, e) in zip(pts, pts[1:]):
        m = (a + c) / 2
        d += f"C{m} {b} {m} {e} {c} {e}"
    return f'<path d="{d}L{w} {h}L0 {h}Z" fill="{fill}"/><path d="{d}" fill="none" stroke="{rim}" stroke-width="3" opacity=".75"/>'


def scene(add, seconds):
    W, H = LOOK.size
    w = W + 160
    grad = lambda i, a, b: f'<linearGradient id="{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>'
    add("sun", '''<radialGradient id="s"><stop offset="0" stop-color="#fffbe6"/><stop offset=".9" stop-color="#fff0bd"/><stop offset="1" stop-color="#ffe39a"/></radialGradient>
        <circle cx="130" cy="130" r="105" fill="url(#s)"/>''', 260, 260)
    add("far", grad("a", "#c56a4c", "#8a4040") + dune(w, 420, [(0, 280), (260, 345), (520, 255), (800, 360), (1060, 280), (w, 325)], "url(#a)", "#ffc98a"), w, 420)
    add("mid", grad("a", "#8a3f3a", "#4a1f2c") + dune(w, 560, [(0, 470), (330, 330), (640, 425), (930, 310), (w, 490)], "url(#a)", "#ff9f62"), w, 560)
    lines = "".join(f'<path d="M{-40 + i * 9} {250 + i * 27}C{300 + i * 6} {170 + i * 30} {620 - i * 5} {330 + i * 25} {w} {215 + i * 30}" fill="none" stroke="#ff9a66" stroke-width="2" opacity="{.13 * math.exp(-i / 9):.3f}"/>' for i in range(18))
    add("near", grad("a", "#4e2030", "#14070f") + grad("b", "#6b2d34", "#1d0a14")
        + dune(w, 660, [(0, 390), (420, 460), (860, 600), (w, 520)], "url(#a)", "#e0764c")
        + '<path d="M860 60C760 150 900 230 700 330C520 420 640 540 420 660L0 660L0 270C210 270 210 200 420 200C640 200 640 60 860 60Z" fill="url(#b)" opacity=".8"/>' + lines, w, 660)
    x, y = SUN
    return ["gradient 6 0 0.050 0.030 0.095 420 0.120 0.055 0.150 800 0.205 0.080 0.165 1010 0.400 0.160 0.185 1220 0.900 0.500 0.270 1920 0.5 0.3 0.2",
            "rows 1700",
            "stars 33 90 0 520 1 0.9 0.85",
            f"glow {x} {y} 600 250 0.30 0.16 0.05 0.05 11",
            f"glow {x} {y} 230 170 0.34 0.24 0.12 0.05 7",
            "mist 12 560 1000 4.6 5 0.42 0.38 0.16 0.21",
            f"move sun {x - 130} {y - 40} {x - 130} {y - 175} {seconds:.3f}",
            "mist 41 1000 1200 3.4 -6 0.45 0.96 0.58 0.38",
            f"rays {x} {y - 60} 1200 0.22 1 0.68 0.42",
            "layer far -80 1140 1 14 80 0.2",
            "mist 7 1150 1370 3 7 0.35 0.95 0.55 0.38",
            "layer mid -80 1180 1 26 80 0.2",
            "mist 19 1230 1470 2.6 -9 0.24 0.80 0.40 0.32",
            f"rows {H}",
            "layer near -80 1260 1 44 80 0.2",
            "dust 29 70 1000 1920 22 1 0.72 0.42"]
