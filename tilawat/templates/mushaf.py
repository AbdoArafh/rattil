"""Wide template for very small files: like a surah heading in a printed mushaf. Only the text changes, and all colours are flat."""
import math

from ..text import ink, svg_text, title, width
from .shapes import girih, star

LABELS = "amiri"
SIZE = (1920, 1080)
TEXT_SIZE = 102
TEXT_WIDTH = 1470 / TEXT_SIZE  # em
FADE = 0.2  # fades are half of the file size
CRF = 0  # lossless
KEYFRAMES = 750  # one complete picture every 30 seconds, since the page never changes
SOUND = "96k"  # one channel

GREEN, LINE, DEEP, GOLD, PALE, PAPER, INK = "#0f3f36", "#17503f", "#0a2f29", "#cfa349", "#f3e2b3", "#fbf5e4", "#1d1a14"


def cartouche(cx, cy, w, h, tip):
    """A long panel with a pointed, curved end on each side"""
    x, y, k = w / 2, h / 2, h * 0.24
    return (f"M{cx - x} {cy - y}H{cx + x}C{cx + x} {cy - y + k} {cx + x + tip * .35} {cy - k * .5} {cx + x + tip} {cy}"
            f"C{cx + x + tip * .35} {cy + k * .5} {cx + x} {cy + y - k} {cx + x} {cy + y}H{cx - x}"
            f"C{cx - x} {cy + y - k} {cx - x - tip * .35} {cy + k * .5} {cx - x - tip} {cy}C{cx - x - tip * .35} {cy - k * .5} {cx - x} {cy - y + k} {cx - x} {cy - y}Z")


def scene(add):
    W, H = SIZE
    medal = lambda x, y, r: (f'<path d="{star(x, y, r)}" fill="{DEEP}" stroke="{GOLD}" stroke-width="4"/><path d="{star(x, y, r * .68)}" fill="{GOLD}"/>'
                             f'<path d="{star(x, y, r * .5, 0.6)}" fill="{DEEP}"/><circle cx="{x}" cy="{y}" r="{r * .16}" fill="{PALE}"/>')
    corner = "".join(f'<g transform="translate({x} {y})">{medal(0, 0, 44)}</g>' for x in (64, W - 64) for y in (64, H - 64))
    add("page", f'''<defs><pattern id="p" width="180" height="180" patternUnits="userSpaceOnUse" x="60" y="0"><path d="{girih(180)}" fill="none" stroke="{LINE}" stroke-width="2.5"/></pattern></defs>
      <path d="M0 0H{W}V{H}H0Z" fill="{GREEN}"/><path d="M0 0H{W}V{H}H0Z" fill="url(#p)"/>
      <path d="M64 64H{W - 64}V{H - 64}H64Z" fill="none" stroke="{GOLD}" stroke-width="5"/><path d="M80 80H{W - 80}V{H - 80}H80Z" fill="none" stroke="{GOLD}" stroke-width="2"/>{corner}
      <path d="M81 400H{W - 81}V720H81Z" fill="{DEEP}"/><path d="M81 400H{W - 81}M81 720H{W - 81}" stroke="{GOLD}" stroke-width="4"/><path d="M81 412H{W - 81}M81 708H{W - 81}" stroke="{GOLD}" stroke-width="1.5"/>
      <path d="{cartouche(960, 560, 1530, 250, 105)}" fill="{GOLD}"/><path d="{cartouche(960, 560, 1522, 238, 98)}" fill="{PAPER}"/>
      <path d="{cartouche(960, 560, 1504, 218, 84)}" fill="none" stroke="{GOLD}" stroke-width="2.5"/>
      <path d="{cartouche(960, 196, 560, 136, 70)}" fill="{GOLD}"/><path d="{cartouche(960, 196, 552, 126, 64)}" fill="{DEEP}"/>''', W, H)
    return ["flat", "layer page 0 0 1 0 1 0"]


def verse(parts, em):
    """A line of text: parts are (text, is ayah number, left edge in em). Returns svg, width, height, x, y."""
    h, base = 250, 148
    w = math.ceil(em * TEXT_SIZE) + 80
    body = "".join(svg_text(t, 40 + x * TEXT_SIZE, base, TEXT_SIZE, "quran", "left", f'fill="{"#8a6212" if n else INK}"', n) for t, n, x in parts)
    return body, w, h, SIZE[0] // 2 - w // 2, 594 - base


def surah(name):
    up, down = ink(name, 84, "title")
    k = min(1, 100 / (up + down))  # tall names are made smaller and centred, to stay inside the plate
    y = 104 if up < 72 and down < 20 else 77 + k * (up - down) / 2
    return title(name, 300, round(y), 84 * k, "title", attrs=f'fill="{PALE}"'), 600, 150, 660, 118


def juz(titles):
    line = " - ".join(titles)
    return title(line, 500, 50, 40, "body", attrs=f'fill="{PALE}"'), 1000, 80, 460, 292


def riwayah(name):
    return title(name, 400, 46, 38, "body", attrs=f'fill="{PALE}"'), 800, 70, 560, 928


def credit(reciter):
    size = min(72, 72 * 1100 / width(reciter, 72, "title"))
    return title("القارئ", 600, 50, 36, "body", attrs=f'fill="{GOLD}"') + title(reciter, 600, 132, size, attrs=f'fill="{PALE}"'), 1200, 180, 360, 760
