"""Wide template: a violet dusk over mosques, with the verse on a dark silk band edged in gold."""
import math

from ..text import svg_text, title
from .shapes import dome, girih, minaret, star, windows

LABELS = "ruqaa"
SIZE = (1920, 1080)
TEXT_SIZE = 92
TEXT_WIDTH = 1560 / TEXT_SIZE  # em
FADE = 0.4

GOLD = ('<linearGradient id="g" x1="0" y1="0" x2="1" y2="0.25"><stop offset="0" stop-color="#9a6a1c"/><stop offset=".18" stop-color="#e2b850"/>'
        '<stop offset=".36" stop-color="#fbe9a6"/><stop offset=".55" stop-color="#d6a23a"/><stop offset=".78" stop-color="#f3d67c"/><stop offset="1" stop-color="#a87722"/></linearGradient>')


def rosette(r):
    out = []
    for k, n, q in ((0.985, 48, 0.985), (0.9, 24, 0.93), (0.74, 16, 0.8), (0.56, 16, 0.72), (0.38, 8, 0.72), (0.2, 8, 0.6)):
        out.append(f'<path d="{star(r, r, r * k, q, n)}"/>')
    for k in (0.93, 0.79, 0.6, 0.42):
        out.append(f'<circle cx="{r}" cy="{r}" r="{r * k:.1f}"/>')
    for i in range(16):
        a = math.tau * i / 16
        x, y = r + r * 0.68 * math.cos(a), r + r * 0.68 * math.sin(a)
        out.append(f'<path d="{star(x, y, r * 0.075, 0.6, 8, a)}"/>')
        b, c = a + math.tau * 5 / 16, 0.59 * r
        out.append(f'<path d="M{r + c * math.cos(a):.1f} {r + c * math.sin(a):.1f}L{r + c * math.cos(b):.1f} {r + c * math.sin(b):.1f}"/>')
    return f'<g fill="none" stroke="#f0cf7a" stroke-width="2">{"".join(out)}</g>'


def skyline(items, w, h, base):
    d = f"M0 {base}H{w}V{h}H0Z"
    for kind, x, *size in items:
        if kind == "d":
            d += dome(x, base + 2, *size)
        elif kind == "m":
            d += minaret(x, base + 2, *size)
        else:  # a hall with a crenellated roof
            ww, hh = size
            d += f"M{x - ww / 2} {base + 2}V{base - hh}H{x + ww / 2}V{base + 2}Z"
            n = int(ww // 22)
            for i in range(n):
                cx = x - ww / 2 + (i + .5) * ww / n
                d += f"M{cx - 7} {base - hh + 1}V{base - hh - 8}L{cx} {base - hh - 17}L{cx + 7} {base - hh - 8}V{base - hh + 1}Z"
    return d


def scene(add):
    """Draw the artwork with add(name, svg, width, height) and return the drawing operations."""
    W, H = SIZE
    far = skyline([("m", 210, 26, 300), ("d", 330, 170, 150), ("h", 330, 330, 60), ("m", 470, 24, 250), ("d", 720, 110, 95), ("h", 760, 300, 40),
                   ("m", 1010, 24, 280), ("d", 1160, 210, 185), ("h", 1160, 420, 70), ("m", 1330, 26, 320), ("d", 1560, 120, 110), ("h", 1580, 280, 45),
                   ("m", 1760, 24, 260), ("d", 1900, 160, 140)], 2080, 460, 360)
    near = skyline([("m", 120, 40, 400), ("h", 400, 520, 95), ("d", 400, 290, 262), ("d", 215, 110, 170), ("d", 585, 110, 170), ("m", 690, 40, 430),
                    ("h", 900, 300, 60), ("d", 860, 90, 115), ("d", 985, 90, 115), ("m", 1500, 42, 450), ("h", 1760, 460, 90), ("d", 1760, 250, 225),
                    ("d", 1600, 95, 150), ("d", 1920, 95, 150), ("m", 2010, 40, 400)], 2080, 620, 500)
    lit = windows([(x, 478, 16, 42) for x in list(range(180, 640, 44)) + list(range(1560, 1980, 44))])
    add("far", f'<linearGradient id="f" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5a2a68"/><stop offset="1" stop-color="#9a5070"/></linearGradient><path fill="url(#f)" d="{far}"/>', 2080, 460)
    add("near", f'<linearGradient id="n" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2c1038"/><stop offset="1" stop-color="#451a4a"/></linearGradient><path fill="url(#n)" d="{near}"/><path fill="#ffce7a" opacity=".55" d="{lit}"/>', 2080, 620)
    add("rosette", rosette(520), 1040, 1040)

    m = 24  # room for the silk to ripple
    top = "C420 548 1060 604 1920 318"
    low = "C560 868 1320 880 1920 716"
    pattern = (f'<pattern id="p" width="150" height="150" patternUnits="userSpaceOnUse"><path d="{girih(150)}" fill="none" stroke="#6b4208" stroke-width="1.6"/></pattern>'
               f'<pattern id="q" width="110" height="110" patternUnits="userSpaceOnUse"><path d="{girih(110)}" fill="none" stroke="#e9b7ff" stroke-width="1.2"/></pattern>')
    add("silk", f'''<g transform="translate(0 {m})"><defs>{GOLD}{pattern}
      <linearGradient id="b" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#2a0a35"/><stop offset=".5" stop-color="#4a1557"/><stop offset="1" stop-color="#2a0a35"/></linearGradient>
      <linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity=".5"/><stop offset=".45" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#1c0510" stop-opacity=".55"/></linearGradient>
      <filter id="z" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="14"/></filter></defs>
      <path d="M0 412{top}V740{"C1320 890 560 880 0 730"}Z" fill="#12021a" opacity=".55" filter="url(#z)"/>
      <path d="M1010 516C1330 506 1600 372 1920 196V330C1600 440 1330 528 1010 516Z" fill="url(#g)"/>
      <path d="M0 716{low}V{H + m}H0Z" fill="url(#g)"/><path d="M0 716{low}V{H + m}H0Z" fill="url(#p)" opacity=".34"/><path d="M0 716{low}V{H + m}H0Z" fill="url(#s)"/>
      <path d="M0 424{top}V716C1320 880 560 868 0 716Z" fill="url(#b)"/><path d="M0 424{top}V716C1320 880 560 868 0 716Z" fill="url(#q)" opacity=".055"/>
      <path d="M0 424{top}" fill="none" stroke="url(#g)" stroke-width="7"/><path d="M0 438C420 562 1060 618 1920 332" fill="none" stroke="url(#g)" stroke-width="1.6" opacity=".7"/>
      <path d="M0 716{low}" fill="none" stroke="#fff0bd" stroke-width="4"/><path d="M0 702C560 854 1320 866 1920 702" fill="none" stroke="url(#g)" stroke-width="1.6" opacity=".7"/></g>''', W, H + 2 * m)
    return ["rows 570",  # the silk is opaque below here
            "gradient 5 0 0.055 0.02 0.11 230 0.15 0.05 0.235 420 0.36 0.13 0.36 560 0.72 0.33 0.36 1080 0.5 0.2 0.3",
            "stars 7 170 0 380 1 0.93 0.85",
            "spin rosette 960 300 0.13 0.9",
            "glow 960 540 900 210 0.34 0.17 0.06 0.12 17",
            "glow 1500 180 150 150 0.10 0.07 0.10 0.15 11",
            "layer far -80 165 0.8 36 90 0.1",
            "mist 3 300 640 2.6 5 0.42 0.78 0.44 0.5",
            "layer near -80 20 1 70 90 0.1",
            "mist 11 380 700 3.4 -8 0.34 0.62 0.32 0.46",
            f"rows {H}",
            "silk silk 7 1500 13 0.3 20",
            "dust 5 90 60 1080 16 1 0.8 0.42"]


SHADOW = '<filter id="h" x="-5%" y="-30%" width="110%" height="170%"><feGaussianBlur stdDeviation="7"/></filter>'


def shadowed(body):
    return f'<defs>{SHADOW}{GOLD}</defs><g filter="url(#h)" opacity=".75" transform="translate(0 4)">{body("#0c0212")}</g>{body("")}'


def verse(parts, width):
    """A line of text: parts are (text, is ayah number, left edge in em). Returns svg, width, height, x, y."""
    h, base = 240, 145
    def body(c):
        return "".join(svg_text(t, 60 + x * TEXT_SIZE, base, TEXT_SIZE, "quran", "left", f'fill="{c or ("#f4d47c" if n else "#fffaf0")}"', n) for t, n, x in parts)
    w = math.ceil(width * TEXT_SIZE) + 120
    return shadowed(body), w, h, SIZE[0] // 2 - w // 2, 665 - base + 20


def surah(name):
    return shadowed(lambda c: title(name, 400, 120, 104, "title", attrs=f'fill="{c or "url(#g)"}"')), 800, 200, 560, 40


def juz(titles):
    return shadowed(lambda c: "".join(title(t, 400, y, s, "body", attrs=f'fill="{c or "#f3e3f7"}"') for t, y, s in zip(titles, (50, 104), (42, 34)))), 800, 140, 560, 205


def riwayah(name):
    return title(name, 40, 60, 46, "body", "left", 'fill="#2d0a38"'), 900, 100, 60, 948


def credit(reciter):
    return "".join((title("القارئ", 860, 60, 36, "body", "right", 'fill="#4a2408"'), title(reciter, 860, 136, 72, "title", "right", 'fill="#2d0a38"'))), 900, 190, 920, 868
