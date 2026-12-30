"""Vertical template: a clay wall in the morning, with palm shade moving over it and a small curtained door."""
from .madinah import beams, clay, frond, palm, thatch, uhud
from .vertical import Look

LABELS = "kufi"
LOOK = Look(waiting="#5a3820", said="#2c170a", now="#0f6b45", glow="#fff3cc", inner_glow="#fff8e0", shadow="#f3d6a6", waiting_opacity=0.42,
            middle=800, reciter_y=1330, surah="#4a2412", ayahs="#5a3218", reciter="#4a2412")


def scene(add, seconds):
    W, H = LOOK.size
    trees = palm(110, 330, 215, .05, 100) + palm(985, 330, 240, -.06, 110) + palm(870, 330, 150, .05, 70)
    add("sky", f'<linearGradient id="u" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b87768"/><stop offset="1" stop-color="#eab388"/></linearGradient><g transform="translate(0 222)"><path d="{uhud(W, 108)}" fill="url(#u)"/></g><path d="{trees}" fill="#4a5136"/>', W, 330)
    add("wall", clay(W, H, 6, "#e2bd8e", "#b3834f"), W, H)
    add("roof", f'<g transform="translate(0 50)">{beams(W, 108, 32)}</g>{thatch(W, 92)}', W, 220)
    shade = frond(-60, 90, .62, 1150, .35, .7) + frond(1300, 760, 2.75, 1050, -.4, .7)
    add("shade", f'<filter id="s" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="8"/></filter><path d="{shade}" fill="#4a2c12" opacity=".26" filter="url(#s)"/>', W + 160, 1700)
    add("light", '<radialGradient id="l"><stop offset="0" stop-color="#ffedc4" stop-opacity=".55"/><stop offset="1" stop-color="#ffedc4" stop-opacity="0"/></radialGradient><ellipse cx="540" cy="450" rx="540" ry="450" fill="url(#l)"/>', W, 900)
    return ["gradient 4 0 0.42 0.62 0.68 150 0.72 0.76 0.68 300 1.0 0.80 0.55 1920 0.7 0.5 0.3",
            "layer sky 0 0 1 0 1 0",
            "layer wall 0 310 1 0 1 0",
            "layer shade -80 250 1 34 15 0.2",
            "layer light 0 350 1 0 1 0",
            "layer roof 0 250 1 0 1 0",
            "dust 17 50 400 1900 12 1 0.9 0.62"]
