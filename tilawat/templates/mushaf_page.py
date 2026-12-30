"""Vertical template: a page of an old mushaf, where the word being recited turns blue."""
import numpy as np

from .. import picture as p
from .ornament import GOLD, cartouche, mandala, ring, scroll, soft
from .shapes import girih
from .vertical import Look

LABELS = "amiri"
LOOK = Look(waiting="#6a5a44", said="#1b130a", now="#0b4fb3", glow="#8fc0ff", inner_glow="#cfe4ff", shadow="#fff8e6", waiting_opacity=0.62, waiting_shadow=0.3,
            surah="#ffeab8", ayahs="#5b431c", reciter="#123a78", surah_y=200, ayahs_gap=124, middle=850, reciter_y=1276)
W, H = LOOK.size


def scene(add, seconds):
    x, y = p.grid(W, H)
    paper = .82 + .20 * (p.noise(3, W, H, cells=4, octaves=8, fall=.62) - .5)
    edge = np.minimum(np.minimum(x, W - x), np.minimum(y, H - y))
    a = p.tone((paper - .12 * np.exp(-edge / 80))[..., None], (0, "#7a5a2e"), (.6, "#dcc391"), (.85, "#f8ecce"), (1, "#fffaec"))
    add("back", p.film(a, amount=.012), W, H)
    o, i, b = 30, 100, 1560
    vine = lambda tx, ty, n, turn="": f'<g transform="translate({tx} {ty}){turn}">{scroll(n, i - o - 18, "url(#g)", 2.4)}</g>'
    corner = lambda cx, cy: f'<g transform="translate({cx - 66} {cy - 66})"><path d="{ring(66, 66, 65)}" fill="#0f2f63" stroke="url(#g)" stroke-width="4"/>{mandala(66, "#f4d27c", 2, 1.2)}</g>'
    frame = f"M{o} {o}H{W - o}V{b}H{o}ZM{i} {i}V{b - 70}H{W - i}V{i}Z"
    add("frame", f'''<defs>{GOLD}{soft("z", 8)}<pattern id="p" width="60" height="60" patternUnits="userSpaceOnUse"><path d="{girih(60)}" fill="none" stroke="#5f8fd0"/></pattern></defs>
      <path d="{frame}" fill="#6b4a1a" opacity=".45" filter="url(#z)"/><path d="{frame}" fill="#133a78"/><path d="{frame}" fill="url(#p)" opacity=".35"/>
      {vine(o + 80, o + 9, W - 2 * o - 160)}{vine(o + 80, b - 61, W - 2 * o - 160)}{vine(i - 9, o + 80, b - o - 160, " rotate(90)")}{vine(W - o - 9, o + 80, b - o - 160, " rotate(90)")}
      <path d="M{o} {o}H{W - o}V{b}H{o}ZM{i} {i}H{W - i}V{b - 70}H{i}Z" fill="none" stroke="url(#g)" stroke-width="6"/><path d="M{i + 13} {i + 13}H{W - i - 13}V{b - 83}H{i + 13}Z" fill="none" stroke="#b4842e" stroke-width="2"/>
      {"".join(corner(cx, cy) for cx in (66, W - 66) for cy in (66, b - 36))}
      <path d="{cartouche(130, 218, 820, 104, 60)}" fill="#133a78" stroke="url(#g)" stroke-width="5"/>
      <g transform="translate(290 1225)">{scroll(500, 40, "#b4842e", 2)}</g>''', W, H)
    return ["layer back 0 0 1 0 1 0", "layer frame 0 0 1 0 1 0", f"glint {W - 40} {o + 2} 40 {o + 2} 5 11 1 26 1 0.9 0.6", f"glint 40 {b - 2} {W - 40} {b - 2} 5 11 7 26 1 0.9 0.6", "shimmer 5 frame 0.35 400 600 6"]
