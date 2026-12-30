"""Wide template: Madinah at sunrise, and the verse on the clay wall of a small room, under the shade of palms."""
import math

from ..text import fit, svg_text, title
from .madinah import beams, clay, frond, ground, palm, room, thatch, uhud

LABELS = "kufi"
SIZE = (1920, 1080)
TEXT_SIZE = 96
TEXT_WIDTH = 1560 / TEXT_SIZE  # em
FADE = 0.4
INK, GREEN = "#38200f", "#1d5a3f"


def scene(add):
    W, H = SIZE
    grad = lambda i, a, b: f'<linearGradient id="{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>'
    add("uhud", grad("u", "#a8695e", "#e0a27a") + f'<path d="{uhud(2080, 200)}" fill="url(#u)"/>', 2080, 200)
    far = "".join(palm(x, 230, h, l) for x, h, l in ((60, 150, .05), (190, 120, -.04), (610, 130, .06), (1310, 125, -.05), (1470, 150, .04), (1730, 130, -.03), (1990, 160, -.05)))
    add("far", grad("p", "#6f6a4c", "#a0805a") + f'<path d="{far}" fill="url(#p)"/>', 2080, 230)
    rooms = "".join(room(x, 215, w, h, "url(#w)", lit) for x, w, h, lit in ((40, 190, 128, False), (240, 170, 118, True), (420, 200, 132, False), (1290, 190, 130, False), (1490, 180, 120, True), (1680, 200, 134, False)))
    add("rooms", grad("w", "#d59f6c", "#a8713f") + f'<path d="M0 208H1920V240H0Z" fill="#b98352"/>{rooms}', W, 240)
    near = palm(232, 560, 400, -.22, 200) + palm(1682, 560, 440, .17, 210) + palm(1484, 560, 290, -.10, 135)
    add("palms", grad("k", "#24401f", "#4a3a20") + f'<path transform="translate(20 0)" d="{near}" fill="url(#k)"/>', W + 40, 560)
    add("ground", ground(W, 140), W, 140)
    add("wall", clay(W, 600), W, 600)
    add("roof", f'<g transform="translate(0 50)">{beams(W, 96, 27)}</g>{thatch(W, 92)}', W, 190)
    shade = frond(60, 30, .3, 900, .35, .7) + frond(2040, 60, 2.75, 900, -.4, .7)
    add("shade", f'<filter id="s" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="6"/></filter><path d="{shade}" fill="#4a2c12" opacity=".30" filter="url(#s)"/>', 2080, 600)
    return ["rows 540",
            "gradient 5 0 0.30 0.52 0.60 150 0.62 0.70 0.64 270 0.95 0.76 0.52 380 1.0 0.70 0.42 1080 0.8 0.6 0.4",
            "glow 960 330 620 170 0.30 0.22 0.10 0.06 13",
            "layer uhud -80 178 1 0 1 0",
            "mist 4 200 400 3.4 4 0.34 1.0 0.84 0.62",
            "layer far -80 190 1 0 1 0",
            "mist 9 300 440 3 -5 0.30 1.0 0.86 0.64",
            "layer ground 0 345 1 0 1 0",
            "layer rooms 0 258 1 0 1 0",
            "layer palms -20 -80 1 5 11 0.1",
            f"rows {H}",
            "layer wall 0 480 1 0 1 0",
            "layer shade -80 490 1 26 17 0.3",
            "layer roof 0 438 1 0 1 0",
            "dust 5 46 520 1080 12 1 0.86 0.55"]


def carved(body, color):
    """Dark letters pressed into clay, with a light lower edge"""
    return f'<g transform="translate(0 2.5)" opacity=".75">{body("#f7dcb0")}</g>{body(color)}'


def verse(parts, em):
    """A line of text: parts are (text, is ayah number, left edge in em). Returns svg, width, height, x, y."""
    h, base = 250, 150
    w = math.ceil(em * TEXT_SIZE) + 100

    def body(c):
        return "".join(svg_text(t, 50 + x * TEXT_SIZE, base, TEXT_SIZE, "quran", "left", f'fill="{GREEN if n and c == INK else c}"', n) for t, n, x in parts)
    return carved(body, INK), w, h, SIZE[0] // 2 - w // 2, 800 - base


def surah(name):
    return carved(lambda c: title(name, 400, 170, fit(name, 84, 112), "title", attrs=f'fill="{c}"'), "#4a2412"), 800, 230, 560, -48


def juz(titles):
    return title(" - ".join(titles), 500, 50, 34, "body", attrs='fill="#4a2412"'), 1000, 90, 460, 134


def riwayah(name):
    return carved(lambda c: title(name, 60, 60, 48, "body", "left", f'fill="{c}"'), GREEN), 900, 100, 40, 948


def credit(reciter):
    return carved(lambda c: title(reciter, 840, 80, 72, "title", "right", f'fill="{c}"'), "#4a2412"), 900, 130, 980, 928
