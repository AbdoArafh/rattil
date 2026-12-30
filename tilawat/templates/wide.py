"""What the wide photo templates share: the verse, the labels and their places.

A template is a module with WIDE, a Wide made from its colours, places and scene(add). scene draws the background layers with
add(name, svg or array, width, height) and returns the engine operations, bottom to top. It must not depend on the recording.
"""
import math
from dataclasses import dataclass, field
from typing import Callable

from ..text import ink, svg_text, title, width


@dataclass(frozen=True)
class Spot:
    """Where a label goes: x is its middle, left or right edge, y its baseline."""
    x: int
    y: int
    size: int
    colour: str = "#ffffff"
    anchor: str = "middle"  # middle, left or right
    room: int = 700  # longest width
    above: int = 0  # tall names shrink so that they do not reach higher than this over the baseline; 0 means twice the size
    font: str = "title"
    before: str = ""  # a word written before it, such as "the reciter"
    split: float = 0  # put each part (or each word) on its own line, so many sizes apart


@dataclass(frozen=True)
class Wide:
    scene: Callable
    surah_at: Spot
    juz_at: Spot
    reciter_at: Spot
    riwayah_at: Spot
    LABELS: str = "amiri"
    TEXT_SIZE: int = 92
    room: int = 1560  # longest line, in pixels
    middle: int = 960
    lines_at: tuple = (700,)  # baseline of each row of the verse
    text: str = "#ffffff"
    number: str = "#ffe08a"
    shadow: str = "#000000"
    shadow_strength: float = 0.8
    shadow_size: float = 7
    outline: str = ""  # a thin line around the letters
    COMES: str = "wipe"  # how the verse appears: "wipe" from the right, or "show"
    FADE: float = 0.4
    SIZE: tuple = field(default=(1920, 1080))

    @property
    def ROWS(self):
        return len(self.lines_at)

    @property
    def TEXT_WIDTH(self):
        return self.room / self.TEXT_SIZE

    def soft(self, body, colour, size=None, strength=None):
        s = size or self.shadow_size
        return (f'<filter id="h" x="-10%" y="-40%" width="120%" height="180%"><feGaussianBlur stdDeviation="{s}"/></filter>'
                f'<g filter="url(#h)" opacity="{self.shadow_strength if strength is None else strength}" transform="translate(0 3)">{body(self.shadow)}</g>{body(colour)}')

    def verse(self, parts, em, row=0, of=1):
        """A line of text: parts are (text, is ayah number, left edge in em). Returns svg, width, height, x, y."""
        size, h, base = self.TEXT_SIZE, 260, 155
        w = math.ceil(em * size) + 120
        edge = f'stroke="{self.outline}" stroke-width="28" paint-order="stroke" stroke-linejoin="round"' if self.outline else ""

        def body(c):
            return "".join(svg_text(t, 60 + x * size, base, size, "quran", "left", f'fill="{c or (self.number if n else self.text)}" {edge}', n) for t, n, x in parts)
        y = self.lines_at[row] if of == len(self.lines_at) else round(sum(self.lines_at) / len(self.lines_at) - (of - 1) * 75 + row * 150)
        return self.soft(body, ""), w, h, self.middle - w // 2, y - base

    def label(self, spot, parts):
        p, w, h, base = spot, 1500, 420, 230
        parts = [x for x in parts if x]
        if p.before:
            parts[0] = f"{p.before} {parts[0]}"
        if p.split and len(parts) == 1:
            parts = parts[0].split(" ", 1)
        elif not p.split:
            parts = [" - ".join(parts)]
        size = p.size
        for t in parts:
            words = t.split()
            long = sum(width(x, p.size, p.font) for x in words) + .3 * p.size * (len(words) - 1)
            size = min(size, p.size * p.room / long, p.size * (p.above or 2 * p.size) / ink(t.replace(" ", ""), p.size, p.font)[0])
        x = {"middle": w / 2, "left": 60, "right": w - 60}[p.anchor]
        body = lambda c: "".join(title(t, x, base + i * p.split * size, size, p.font, p.anchor, f'fill="{c}"') for i, t in enumerate(parts))
        dark = sum(int(p.colour[i:i + 2], 16) for i in (1, 3, 5)) < 300  # dark names need no shadow
        return body(p.colour) if dark else self.soft(body, p.colour, 5), w, h, round(p.x - x), p.y - base

    def surah(self, name):
        return self.label(self.surah_at, [name])

    def juz(self, titles):
        return self.label(self.juz_at, list(titles))

    def riwayah(self, name):
        return self.label(self.riwayah_at, [name])

    def credit(self, reciter):
        return self.label(self.reciter_at, [reciter])
