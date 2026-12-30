"""Vertical template: a full moon over mountains and still water, with the word being recited lit in gold."""
import math
import random

from .vertical import Look

LABELS = "ruqaa"
LOOK = Look()
HORIZON = 1270


def ridge(seed, w, h, low, high, rough):
    """A mountain line made by repeatedly bending a straight one"""
    r = random.Random(seed)
    pts = [r.uniform(low, high) for _ in range(6)]
    size = (high - low) * 0.5
    while len(pts) < 330:
        out = []
        for a, b in zip(pts, pts[1:]):
            out += [a, (a + b) / 2 + r.uniform(-size, size)]
        pts, size = out + [pts[-1]], size * rough
    step = w / (len(pts) - 1)
    return pts, "M0 %d" % h + "".join(f"L{i * step:.1f} {h - p:.1f}" for i, p in enumerate(pts)) + f"L{w} {h}Z"


def scene(add, seconds):
    W, H = LOOK.size
    for name, seed, h, low, high, a, b in (("far", 4, 420, 130, 330, "#1d3a4c", "#46687a"), ("mid", 9, 330, 60, 230, "#0f2433", "#2c4b5c"), ("near", 23, 220, 15, 110, "#050e17", "#10222f")):
        _, d = ridge(seed, W + 160, h, low, high, 0.5)
        add(name, f'<linearGradient id="a" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient><path d="{d}" fill="url(#a)"/>', W + 160, h)
    r = random.Random(12)
    spots = "".join(f'<ellipse cx="{200 + 150 * q * math.cos(a):.0f}" cy="{200 + 150 * q * math.sin(a):.0f}" rx="{s:.0f}" ry="{s * .8:.0f}" fill="#8f93a0" opacity="{o:.2f}"/>'
                    for q, a, s, o in ((math.sqrt(r.random()) * .85, r.uniform(0, math.tau), r.uniform(8, 46), r.uniform(.12, .34)) for _ in range(34)))
    add("moon", f'''<defs><radialGradient id="m" cx=".42" cy=".38" r=".68"><stop offset="0" stop-color="#fffdf2"/><stop offset=".62" stop-color="#f3ead0"/><stop offset="1" stop-color="#c4b894"/></radialGradient>
        <filter id="b"><feGaussianBlur stdDeviation="7"/></filter><clipPath id="c"><circle cx="200" cy="200" r="150"/></clipPath></defs>
        <circle cx="200" cy="200" r="150" fill="url(#m)"/><g clip-path="url(#c)"><g filter="url(#b)">{spots}</g></g>''', 400, 400)
    return ["gradient 6 0 0.004 0.014 0.035 420 0.010 0.035 0.075 800 0.022 0.070 0.13 1100 0.07 0.15 0.22 1270 0.20 0.28 0.34 1920 0.1 0.15 0.25",
            f"rows {HORIZON}",
            "stars 21 260 0 1000 0.9 0.95 1",
            "glow 540 470 300 300 0.20 0.23 0.23 0.07 9",
            "glow 540 470 720 600 0.04 0.075 0.10 0.10 14",
            "layer moon 340 270 1 0 1 0",
            "mist 31 250 760 3.4 5 0.38 0.22 0.32 0.40",
            f"layer far -80 {HORIZON - 420} 0.85 26 80 0.2",
            "mist 5 980 1260 2.6 6 0.5 0.36 0.47 0.54",
            f"layer mid -80 {HORIZON - 330} 1 44 80 0.2",
            "mist 8 1080 1290 2.2 -7 0.42 0.27 0.37 0.45",
            f"layer near -80 {HORIZON - 220} 1 70 80 0.2",
            f"rows {H}",
            f"water {HORIZON} 2.3 44 0.8 0.004 0.014 0.024",
            "mist 14 1180 1390 2.4 9 0.34 0.36 0.47 0.54",
            "dust 17 46 500 1800 13 1 0.92 0.7"]
