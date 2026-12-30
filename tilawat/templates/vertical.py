"""What every vertical template shares: text layout, word highlighting, labels and the areas apps cover with buttons.

A template is a module with LOOK, a Look with its colours, and scene(add, seconds), which draws the background layers with
add(name, svg, width, height) and returns the engine operations, bottom to top. It must not depend on the passage.
"""
import math
from dataclasses import dataclass

from ..lines import DIGITS, surah_title
from ..text import svg_text, title, width


@dataclass(frozen=True)
class Look:
    waiting: str = "#dfe8f5"  # words not recited yet
    said: str = "#ffffff"
    now: str = "#ffd66b"  # the word being recited, with its two glows
    glow: str = "#ff9d1c"
    inner_glow: str = "#ffc04a"
    shadow: str = "#020814"
    waiting_opacity: float = 0.5
    waiting_shadow: float = 0.55
    said_glow: float = 0.0  # light around recited words too, for dark backgrounds
    word_shadow: float = 0.0  # shadow behind recited words, for bright backgrounds
    surah: str = "#ffe3a0"
    ayahs: str = "#e6eefb"
    reciter: str = "#f4f7ff"
    riwayah: str = ""  # colours for the names at the bottom, if they need their own
    names_shadow: str = ""
    text_size: int = 118
    width: int = 860  # the longest line
    middle: int = 900  # height of the middle of the text
    surah_y: int = 70
    ayahs_gap: int = 106  # from the surah to the ayah numbers
    reciter_y: int = 1330
    size: tuple = (1080, 1920)
    fps: int = 30
    fade: float = 0.35
    max_lines: int = 3

    @property
    def line_width(self):  # in em
        return self.width / self.text_size

    def word(self, parts, em, left, row, kind):
        """One word at a place on the page. left is in em from the middle, row counts lines from the middle one."""
        pad, size = 60, self.text_size
        w, h, base = math.ceil(em * size) + 2 * pad, 330, 195
        fill = {"waiting": self.waiting, "said": self.said, "now": self.now}[kind]

        def body(c):
            return "".join(svg_text(t, pad + x * size, base, size, "quran", "left", f'fill="{c or fill}"', n) for t, n, x in parts)

        def blur(s):
            return f'<filter id="b{s}" x="-30%" y="-60%" width="160%" height="220%"><feGaussianBlur stdDeviation="{s}"/></filter>'

        dark = f'<g filter="url(#b9)" opacity="{self.word_shadow}">{body(self.shadow)}</g>' if self.word_shadow else ""
        if kind == "waiting":
            svg = f'{blur(9)}<g filter="url(#b9)" opacity="{self.waiting_shadow}">{body(self.shadow)}</g><g opacity="{self.waiting_opacity}">{body("")}</g>'
        elif kind == "said":
            light = f'{blur(15)}<g filter="url(#b15)" opacity="{min(1, self.said_glow)}">{body(self.glow) * (2 if self.said_glow > 1 else 1)}</g>' if self.said_glow else ""
            svg = (blur(9) + dark if dark else "") + light + body("")
        else:
            svg = f'{blur(13)}{blur(5)}{blur(9) + dark if dark else ""}<g filter="url(#b13)" opacity=".85">{body(self.glow)}</g><g filter="url(#b5)" opacity=".5">{body(self.inner_glow)}</g>{body("")}'
        return svg, w, h, round(self.size[0] / 2 + left * size) - pad, round(self.middle + row * 196) + 38 - base

    def labels(self, ref, reciter, riwayah):
        """Fixed text, kept clear of the buttons that apps draw on the right and at the bottom"""
        s, a, b = ref
        num = lambda n: str(n).translate(DIGITS)
        where = f"الآية {num(a)}" if a == b else f"الآيتان {num(a)} - {num(b)}" if b - a == 1 else f"الآيات {num(a)} - {num(b)}"
        glow = '<filter id="h" x="-10%" y="-40%" width="120%" height="180%"><feGaussianBlur stdDeviation="8"/></filter>'

        def soft(text, color, base, size, font, h, y, shadow=""):
            size = min(size, size * 740 / width(text, size, font))  # long names shrink to fit
            body = lambda c: title(text, 400, base, size, font, attrs=f'fill="{c}"')
            return f'{glow}<g filter="url(#h)" opacity=".8">{body(shadow or self.shadow) * (3 if shadow else 1)}</g>{body(color)}', 800, h, 140, y

        out = [("surah", soft(surah_title(s), self.surah, 90, 62, "title", 130, self.surah_y)), ("ayahs", soft(where, self.ayahs, 50, 34, "body", 90, self.surah_y + self.ayahs_gap))]
        if reciter:
            out.append(("reciter", soft(reciter, self.reciter, 80, 48, "title", 130, self.reciter_y, self.names_shadow)))
        out.append(("riwayah", soft(riwayah, self.riwayah or self.ayahs, 50, 34, "body", 90, self.reciter_y + (118 if reciter else 30), self.names_shadow)))
        return out
