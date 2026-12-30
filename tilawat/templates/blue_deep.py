"""Vertical template: the bottom of a clear sea, with sunbeams and bubbles."""

from .. import picture as p
from .vertical import Look

LABELS = "kufi"
LOOK = Look(now="#fff0a6", glow="#5ff0ff", inner_glow="#d5ffff", shadow="#00222c", word_shadow=.5, surah="#ffffff", ayahs="#d6fbff")
W, H = LOOK.size


def scene(add, seconds):
    x, y = p.grid(W, H)
    a = p.photo("underwater", W, H, x=.55, y=0)
    a = p.mix(a, p.tone(a, (0, "#001822"), (.4, "#025e75"), (.7, "#25b6bf"), (1, "#f0ffff")), .6)
    a = a * (1 - .55 * p.step(y, 200, 1500) - .55 * p.step(y, 520, 200))[..., None]
    add("back", p.film(a, amount=.01), W, H)
    add("all", p.step(y, 1700, 100), W, H)
    b = '<radialGradient id="q"><stop offset="0" stop-color="#dff" stop-opacity=".05"/><stop offset=".78" stop-color="#cff" stop-opacity=".18"/><stop offset=".95" stop-color="#fff" stop-opacity=".75"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
    add("bubble", f'<defs>{b}</defs><circle cx="30" cy="30" r="28" fill="url(#q)"/><ellipse cx="20" cy="17" rx="7" ry="4" fill="#fff" opacity=".85" transform="rotate(-35 20 17)"/>', 60, 60)
    return ["layer back 0 0 1 0 1 0", "shimmer 6 all 0.9 260 2400 11", "rays 600 -200 1900 0.4 0.55 0.95 0.95", "ripple all 7 210 9", f"bubbles bubble 5 26 {H} 0 85", "dust 9 90 0 1920 22 0.75 1 1"]
