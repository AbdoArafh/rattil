"""Arabic text as vector outlines, shaped by HarfBuzz so joins and marks come out as the font intends."""
import io
from functools import cache

import numpy as np
import resvg_py
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from PIL import Image

from . import quran, riwayat
from .config import LABEL_FONT, MODELS

LABELS = {  # fonts for the surah, reciter, riwayah and juz; a number is the weight in a variable font
    "amiri": {"title": "Amiri-Bold.ttf", "body": "Amiri-Regular.ttf"},                # naskh, as in printed books
    "ruqaa": {"title": "ArefRuqaa-Bold.ttf", "body": "ArefRuqaa-Regular.ttf"},
    "kufi": {"title": ("ReemKufi.ttf", 600), "body": ("ReemKufi.ttf", 500)},          # after the first mushafs
    "gulzar": {"title": "Gulzar-Regular.ttf", "body": "Gulzar-Regular.ttf"},          # nastaliq, as in illuminated manuscripts
}
FONTS = {"quran": riwayat.FONTS["hafs"], **LABELS[LABEL_FONT]}
AYAH_FRAME = "\u06dd"  # the newer fonts put the number that follows inside a frame
MADINA_SCALE = 0.84  # drawn letters are taller than the Hafs font's at the same size


@cache
def font(name):
    file, weight = FONTS[name] if isinstance(FONTS[name], tuple) else (FONTS[name], None)
    f = hb.Font(hb.Face(hb.Blob.from_file_path(str(MODELS / file))))
    if weight:
        f.set_variations({"wght": weight})
    return f


@cache
def page_font(name):
    f = TTFont(io.BytesIO(quran.madina_files()[f"fonts-woff2/{name}_W.woff2"]))
    f.flavor = None
    out = io.BytesIO()
    f.save(out)
    return hb.Font(hb.Face(hb.Blob(out.getvalue())))


@cache
def outline(text, name="quran", ltr=False):
    """(SVG path in font units with y down, width in em). text is a string, or a quran.Drawn from the Madina mushaf."""
    drawn = isinstance(text, quran.Drawn)
    f = page_font(text.font) if drawn else font(name)
    if drawn:
        glyphs = [f.get_nominal_glyph(c) for c in reversed(text.codes)]  # left to right
        placed = [(g, f.get_glyph_h_advance(g), 0, 0) for g in glyphs if g]
        missing = len(placed) < len(glyphs)
    else:
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        buf.direction = "ltr" if ltr and text[0] != AYAH_FRAME else "rtl"
        buf.script, buf.language = "arab", "ar"
        hb.shape(f, buf)
        placed = [(i.codepoint, p.x_advance, p.x_offset, p.y_offset) for i, p in zip(buf.glyph_infos, buf.glyph_positions)]
        missing = any(g == 0 for g, *_ in placed)
    if missing:
        raise ValueError(f"the {name} font is missing a character in {text!r}")
    path, x = [], 0
    pen = hb.DrawFuncs()
    at = [0, 0]
    pt = lambda a, b: f"{at[0] + a:.0f} {-(at[1] + b):.0f}"
    pen.set_move_to_func(lambda a, b, d: path.append("M" + pt(a, b)))
    pen.set_line_to_func(lambda a, b, d: path.append("L" + pt(a, b)))
    pen.set_quadratic_to_func(lambda a, b, c, e, d: path.append("Q" + pt(a, b) + " " + pt(c, e)))
    pen.set_cubic_to_func(lambda a, b, c, e, g, h, d: path.append("C" + pt(a, b) + " " + pt(c, e) + " " + pt(g, h)))
    pen.set_close_path_func(lambda d: path.append("Z"))
    for glyph, advance, dx, dy in placed:
        at[:] = [x + dx, dy]
        f.draw_glyph(glyph, pen, None)
        x += advance
    return "".join(path), x * unit(text, name)


def unit(text, name="quran"):
    """How many em one font unit is"""
    return MADINA_SCALE / page_font(text.font).face.upem if isinstance(text, quran.Drawn) else 1 / font(name).face.upem


def width(text, size, name="quran", ltr=False):
    return outline(text, name, ltr)[1] * size


def use_labels(name):
    """Choose the font of everything except the Quran text"""
    if name not in LABELS:
        raise SystemExit(f"labels must be one of: {', '.join(LABELS)}")
    FONTS.update(LABELS[name])
    font.cache_clear()
    outline.cache_clear()


def title(text, x, y, size, name="title", anchor="middle", attrs='fill="#fff"', gap=0.3):
    """Ordinary Arabic, placed word by word so numbers keep their digit order and words stay apart."""
    words = text.split()
    ltr = [w[0] in "٠١٢٣٤٥٦٧٨٩" for w in words]
    total = sum(width(w, size, name, n) for w, n in zip(words, ltr)) + gap * size * (len(words) - 1)
    right = x + total * {"middle": 0.5, "left": 1, "right": 0}[anchor]
    out = []
    for w, n in zip(words, ltr):
        out.append(svg_text(w, right, y, size, name, "right", "", n))
        right -= width(w, size, name, n) + gap * size
    return f"<g {attrs}>" + "".join(out) + "</g>"


def ink(text, size, name="title"):
    """How far the drawn letters go above and below the baseline"""
    w, h = int(width(text, size, name) * 2) + 200, int(size * 6)
    rows = np.frombuffer(raster(title(text, w / 2, h / 2, size, name), w, h), np.uint8).reshape(h, w, 4)[..., 3].any(1).nonzero()[0]
    return h // 2 - int(rows[0]), int(rows[-1]) + 1 - h // 2


def fit(text, size, above):
    """The size, made smaller if the letters would go more than `above` over the baseline"""
    return min(size, size * above / ink(text, size)[0])


def svg_text(text, x, y, size, name="quran", anchor="middle", attrs='fill="#fff"', ltr=False):
    """x is the middle, left or right edge of the text; y is the baseline."""
    d, w = outline(text, name, ltr)
    left = x - w * size * {"middle": 0.5, "left": 0, "right": 1}[anchor]
    k = size * unit(text, name)
    return f'<path transform="translate({left:.2f} {y}) scale({k:.6f})" d="{d}" {attrs}/>'


def raster(svg, w, h):
    """Premultiplied RGBA bytes"""
    doc = f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{svg}</svg>'
    im = np.asarray(Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=doc)))).convert("RGBA")).astype(np.uint16)
    im[..., :3] = (im[..., :3] * im[..., 3:] + 127) // 255
    return im.astype(np.uint8).tobytes()
