"""Wide template: the Kaaba at night, with the verse on its black silk between two bands of gold."""
import math

from ..text import fit, svg_text, title
from .makkah import GOLD, floor, haram, kaaba
from .shapes import girih, star

LABELS = "amiri"
SIZE = (1920, 1080)
TEXT_SIZE = 92
TEXT_WIDTH = 1600 / TEXT_SIZE  # em
FADE = 0.4


def belt(y, h):
    """A gold-embroidered band: long panels between stars"""
    out = [f'<path d="M0 {y}H1920V{y + h}H0Z" fill="url(#g)"/><path d="M0 {y + 7}H1920V{y + h - 7}H0Z" fill="#0e0b08"/>']
    m, step = y + h / 2, 320
    for i in range(7):
        x = i * step
        k = h * .3
        out.append(f'<path d="M{x + 60} {m}l{k} {-k}H{x + step - 60 - k}l{k} {k}l{-k} {k}H{x + 60 + k}Z" fill="url(#p)" stroke="url(#g)" stroke-width="3"/>'
                   f'<path d="{star(x, m, h * .36)}" fill="url(#g)"/><path d="{star(x, m, h * .22)}" fill="#0e0b08"/><path d="{star(x, m, h * .13, .5)}" fill="url(#g)"/>')
    return "".join(out)


def scene(add):
    W, H = SIZE
    towers = [(150, 36, 262), (285, 36, 262), (1715, 36, 262), (1850, 36, 262)]
    add("haram", haram(2000, 500, 165, towers), 2000, 500)
    add("floor", floor(W, 260, 960, 45), W, 260)
    svg, w, h = kaaba()
    k = 0.54
    add("kaaba", f'<g transform="scale({k})">{svg}</g>', int(w * k), int(h * k))
    m = 20  # room for the silk to move
    top = "M0 500C480 560 1440 560 1920 500"
    add("silk", f'''<g transform="translate(0 {m})"><defs>{GOLD}
      <pattern id="p" width="46" height="46" patternUnits="userSpaceOnUse"><path d="{girih(46)}" fill="none" stroke="#d9ad4b" stroke-width="1.4"/></pattern>
      <pattern id="q" width="120" height="120" patternUnits="userSpaceOnUse"><path d="M0 30L30 0L60 30L90 0L120 30M0 60L30 30L60 60L90 30L120 60M0 90L30 60L60 90L90 60L120 90M0 120L30 90L60 120L90 90L120 120" fill="none" stroke="#fff" stroke-width="2"/></pattern>
      <linearGradient id="b" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#0a090b"/><stop offset=".22" stop-color="#1b191d"/><stop offset=".4" stop-color="#0f0e11"/><stop offset=".62" stop-color="#1e1b20"/><stop offset=".8" stop-color="#100f12"/><stop offset="1" stop-color="#0a090b"/></linearGradient>
      <filter id="z" x="-5%" y="-10%" width="110%" height="130%"><feGaussianBlur stdDeviation="14"/></filter></defs>
      <path d="{top}V700H0Z" fill="#000" opacity=".6" filter="url(#z)"/><path d="{top}V{H + m}H0Z" fill="url(#b)"/><path d="{top}V{H + m}H0Z" fill="url(#q)" opacity=".045"/>
      <path d="{top}" fill="none" stroke="url(#g)" stroke-width="9"/>{belt(815, 92)}</g>''', W, H + 2 * m)
    return ["rows 590",  # the silk is opaque below here
            "gradient 5 0 0.010 0.016 0.045 170 0.025 0.040 0.095 300 0.075 0.075 0.140 400 0.30 0.20 0.17 1080 0.3 0.2 0.15",
            "stars 11 150 0 260 0.95 0.95 1",
            "glow 960 390 1100 130 0.34 0.22 0.09 0.05 13",
            "layer haram -40 -65 1 0 1 0",
            "mist 5 200 440 3.2 4 0.22 0.85 0.68 0.48",
            "layer floor 0 420 1 0 1 0",
            "glow 960 470 520 60 0.16 0.13 0.08 0.05 9",
            f"layer kaaba {960 - int(w * k) // 2} {534 - int(h * k)} 1 0 1 0",
            f"rows {H}",
            "silk silk 5 1700 15 0.35 22",
            "dust 5 60 120 1080 13 1 0.82 0.45"]


SHADOW = '<filter id="h" x="-5%" y="-30%" width="110%" height="170%"><feGaussianBlur stdDeviation="7"/></filter>'


def shadowed(body):
    return f'<defs>{SHADOW}{GOLD}</defs><g filter="url(#h)" opacity=".8" transform="translate(0 3)">{body("#000")}</g>{body("")}'


def verse(parts, width):
    """A line of text: parts are (text, is ayah number, left edge in em). Returns svg, width, height, x, y."""
    h, base = 240, 145

    def body(c):
        return "".join(svg_text(t, 60 + x * TEXT_SIZE, base, TEXT_SIZE, "quran", "left", f'fill="{c or ("#f0cb6c" if n else "#fffaf0")}"', n) for t, n, x in parts)
    w = math.ceil(width * TEXT_SIZE) + 120
    return shadowed(body), w, h, SIZE[0] // 2 - w // 2, 712 - base


def surah(name):
    return shadowed(lambda c: title(name, 400, 150, fit(name, 88, 125), "title", attrs=f'fill="{c or "url(#g)"}"')), 800, 230, 560, -30


def juz(titles):
    return shadowed(lambda c: title(" - ".join(titles), 500, 50, 34, "body", attrs=f'fill="{c or "#f4e6c8"}"')), 1000, 90, 460, 152


def riwayah(name):
    return shadowed(lambda c: title(name, 60, 60, 46, "body", "left", f'fill="{c or "#f0d694"}"')), 900, 100, 40, 945


def credit(reciter):
    return shadowed(lambda c: title(reciter, 840, 80, 70, "title", "right", f'fill="{c or "url(#g)"}"')), 900, 130, 980, 928
