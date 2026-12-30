"""Wide template: a ship on a calm sea before dawn, with the verse in a gilded, illuminated panel."""
import math

from ..text import fit, svg_text, title
from .sea import GOLD, dhow, medallion, vine

LABELS = "gulzar"
SIZE = (1920, 1080)
TEXT_SIZE = 92
TEXT_WIDTH = 1430 / TEXT_SIZE  # em
FADE = 0.4
HORIZON = 455


def scene(add):
    W, H = SIZE
    svg, w, h = dhow(.56)
    add("ship", svg, w, h)
    svg, fw, fh = dhow(.17)
    add("far", svg, fw, fh)
    x, y, pw, ph, b = 110, 512, 1700, 316, 50
    strip = lambda tx, ty, n, turn="": f'<g transform="translate({tx} {ty}){turn}">{vine(n, b)}</g>'
    add("panel", f'''<defs>{GOLD}<filter id="z" x="-5%" y="-20%" width="110%" height="140%"><feGaussianBlur stdDeviation="16"/></filter></defs>
      <path d="M{x} {y + 8}h{pw}v{ph}h{-pw}z" fill="#000" opacity=".6" filter="url(#z)"/><path d="M{x} {y}h{pw}v{ph}h{-pw}z" fill="#061726"/>
      <path d="M{x} {y}h{pw}v{ph}h{-pw}z" fill="none" stroke="url(#g)" stroke-width="7"/><path d="M{x + b + 6} {y + b + 6}h{pw - 2 * b - 12}v{ph - 2 * b - 12}h{12 + 2 * b - pw}z" fill="#0b2238" stroke="url(#g)" stroke-width="4"/>
      <path d="M{x + b + 14} {y + b + 14}h{pw - 2 * b - 28}v{ph - 2 * b - 28}h{28 + 2 * b - pw}z" fill="none" stroke="url(#g)" stroke-width="1.5" opacity=".7"/>
      {strip(x + b, y + 3, pw - 2 * b)}{strip(x + b, y + ph - b - 3, pw - 2 * b)}{strip(x + b + 3, y + b, ph - 2 * b, " rotate(90)")}{strip(x + pw - 3, y + b, ph - 2 * b, " rotate(90)")}
      {"".join(f'<g transform="translate({cx - 46} {cy - 46})">{medallion(46)}</g>' for cx in (x + 28, x + pw - 28) for cy in (y + 28, y + ph - 28))}''', W, H)
    return ["gradient 6 0 0.012 0.045 0.105 140 0.030 0.110 0.200 270 0.090 0.240 0.320 370 0.420 0.420 0.380 455 0.980 0.640 0.340 1080 0.3 0.3 0.3",
            f"rows {HORIZON}",
            "stars 15 130 0 250 0.95 0.97 1",
            f"glow 1480 {HORIZON} 520 110 0.50 0.27 0.08 0.05 13",
            "mist 6 190 430 3.4 5 0.36 0.98 0.66 0.48",
            f"layer far 330 {HORIZON - fh + 1} 0.75 24 140 0.4",
            f"layer ship 1290 {HORIZON - h + 6} 1 70 170 0.05",
            f"rows {H}",
            f"water {HORIZON} 1.15 30 0.72 0.004 0.020 0.034",
            "layer panel 0 0 1 0 1 0",
            "dust 5 50 60 1080 10 1 0.84 0.5"]


SHADOW = '<filter id="h" x="-5%" y="-30%" width="110%" height="170%"><feGaussianBlur stdDeviation="7"/></filter>'


def shadowed(body):
    return f'<defs>{SHADOW}{GOLD}</defs><g filter="url(#h)" opacity=".85" transform="translate(0 3)">{body("#020a14")}</g>{body("")}'


def verse(parts, em):
    """A line of text: parts are (text, is ayah number, left edge in em). Returns svg, width, height, x, y."""
    h, base = 240, 145
    w = math.ceil(em * TEXT_SIZE) + 120

    def body(c):
        return "".join(svg_text(t, 60 + x * TEXT_SIZE, base, TEXT_SIZE, "quran", "left", f'fill="{c or ("#f2cf74" if n else "#fffaf0")}"', n) for t, n, x in parts)
    return shadowed(body), w, h, SIZE[0] // 2 - w // 2, 700 - base


def surah(name):
    return shadowed(lambda c: title(name, 400, 150, fit(name, 100, 128), "title", attrs=f'fill="{c or "url(#g)"}"')), 800, 230, 300, -10


def juz(titles):
    return shadowed(lambda c: title(" - ".join(titles), 500, 50, 36, "body", attrs=f'fill="{c or "#f6e8c8"}"')), 1000, 90, 200, 172


def riwayah(name):
    return shadowed(lambda c: title(name, 60, 60, 48, "body", "left", f'fill="{c or "#f2dba0"}"')), 900, 100, 50, 926


def credit(reciter):
    return shadowed(lambda c: title(reciter, 840, 80, 74, "title", "right", f'fill="{c or "url(#g)"}"')), 900, 130, 970, 906
