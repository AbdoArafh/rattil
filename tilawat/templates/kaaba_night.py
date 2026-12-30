"""Vertical template: the Kaaba at night on its white marble floor, with the arcades lit around it."""
from .makkah import floor, haram, kaaba
from .vertical import Look

LABELS = "amiri"
LOOK = Look(waiting="#e9e2d6", said="#ffffff", now="#ffd45e", glow="#ff9a1f", inner_glow="#ffbe4a", shadow="#04050c", word_shadow=0.6,
            middle=570, reciter_y=1420, surah="#ffe0a0", ayahs="#efe4d0", reciter="#fff4de")
HORIZON = 1290


def scene(add, seconds):
    W, H = LOOK.size
    towers = [(110, 38, 290), (1050, 38, 290)]
    add("haram", haram(1160, 700, 260, towers), 1160, 700)
    add("floor", floor(W, H - HORIZON + 74, 540, 44, 0.2, ("#efe4cf", "#97908f", "#12131f")), W, H - HORIZON + 74)
    svg, w, h = kaaba()
    k = 0.92
    w, h = int(w * k), int(h * k)
    add("kaaba", f'<g transform="scale({k})">{svg}</g>', w, h)
    return ["gradient 6 0 0.008 0.012 0.036 500 0.020 0.030 0.080 800 0.050 0.052 0.115 1000 0.150 0.105 0.130 1290 0.42 0.27 0.18 1920 0.2 0.15 0.14",
            f"rows {HORIZON}",
            "stars 21 230 0 900 0.95 0.95 1",
            f"glow 540 {HORIZON - 60} 800 200 0.36 0.23 0.10 0.05 13",
            f"layer haram -40 {HORIZON - 772} 1 0 1 0",
            f"mist 5 850 {HORIZON - 70} 3 4 0.26 0.85 0.68 0.48",
            f"rows {H}",
            f"layer floor 0 {HORIZON - 74} 1 0 1 0",
            f"glow 540 {HORIZON} 620 90 0.16 0.12 0.06 0.05 9",
            f"layer kaaba {540 - w // 2} {HORIZON - h + 14} 1 0 1 0",
            "dust 17 46 300 1800 13 1 0.86 0.55"]
