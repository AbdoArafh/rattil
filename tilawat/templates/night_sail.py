"""Vertical template: a lantern-lit ship crossing a calm sea before dawn."""
from .sea import dhow
from .vertical import Look

LABELS = "gulzar"
LOOK = Look(waiting="#dcecf2", said="#ffffff", now="#ffd45e", glow="#ff9a1f", inner_glow="#ffbe4a", shadow="#020d18", word_shadow=0.7,
            middle=640, reciter_y=1400, surah="#ffe0a0", ayahs="#e4f0f2", reciter="#fff4de")
HORIZON = 1260


def scene(add, seconds):
    W, H = LOOK.size
    svg, w, h = dhow(.82)
    add("ship", svg, w, h)
    svg, fw, fh = dhow(.2)
    add("far", svg, fw, fh)
    y = HORIZON - h + 10
    return ["gradient 7 0 0.008 0.030 0.075 400 0.016 0.070 0.140 760 0.040 0.150 0.230 980 0.120 0.270 0.330 1130 0.480 0.420 0.360 1260 1.0 0.640 0.330 1920 0.3 0.3 0.3",
            f"rows {HORIZON}",
            "stars 21 230 0 860 0.95 0.97 1",
            f"glow 400 {HORIZON} 620 190 0.42 0.23 0.07 0.05 13",
            f"mist 6 800 {HORIZON - 30} 3.2 5 0.36 0.98 0.66 0.48",
            f"layer far 800 {HORIZON - fh + 1} 0.7 14 90 0.3",
            f"move ship 60 {y} 420 {y} {seconds:.3f}",
            f"rows {H}",
            f"water {HORIZON} 1.6 40 0.72 0.004 0.020 0.034",
            "mist 14 1190 1360 2.4 8 0.26 1.0 0.74 0.52",
            "dust 17 46 500 1800 12 1 0.86 0.55"]
