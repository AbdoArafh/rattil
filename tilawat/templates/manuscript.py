"""Wide template: a page of cream paper with a blue and gold illuminated border, like an old mushaf. The light one."""
import numpy as np

from .. import picture as p
from .ornament import GOLD, mandala, petal, ring, scroll, soft
from .shapes import girih
from .wide import Spot, Wide


def scene(add):
    W, H = 1920, 1080
    x, y = p.grid()
    paper = .80 + .20 * (p.noise(3, cells=5, octaves=8, fall=.62) - .5) + .03 * (p.noise(8, cells=260, octaves=2, stretch=.3) - .5)
    edge = np.minimum(np.minimum(x, W - x), np.minimum(y, H - y))
    a = p.tone((paper - .12 * np.exp(-edge / 90))[..., None], (0, "#7a5a2e"), (.6, "#dcc391"), (.85, "#f8ecce"), (1, "#fffaec"))
    add("back", p.film(a, amount=.012), W, H)
    o, i = 34, 128
    vine = lambda tx, ty, n, turn="": f'<g transform="translate({tx} {ty}){turn}">{scroll(n, i - o - 22, "url(#g)", 2.6)}</g>'
    corner = lambda cx, cy: f'<g transform="translate({cx - 84} {cy - 84})"><path d="{ring(84, 84, 82)}" fill="#0f2f63" stroke="url(#g)" stroke-width="5"/>{mandala(84, "#f4d27c", 2, 1.4)}</g>'
    frame = f"M{o} {o}H{W - o}V{H - o}H{o}ZM{i} {i}V{H - i}H{W - i}V{i}Z"
    ray = "".join(petal(960 + sx * 832, cy, 0, 54 if k % 2 else 34, 3.1416 if sx > 0 else 0, 9) for sx in (-1, 1) for k, cy in enumerate(range(190, 900, 50)))
    add("frame", f'''<defs>{GOLD}{soft("z", 9)}<pattern id="p" width="72" height="72" patternUnits="userSpaceOnUse"><path d="{girih(72)}" fill="none" stroke="#5f8fd0" stroke-width="1"/></pattern></defs>
      <path d="{frame}" fill="#6b4a1a" opacity=".45" filter="url(#z)"/><path d="{frame}" fill="#133a78"/><path d="{frame}" fill="url(#p)" opacity=".35"/>
      {vine(o + 90, o + 11, W - 2 * o - 180)}{vine(o + 90, H - i + 11, W - 2 * o - 180)}{vine(i - 11, o + 90, H - 2 * o - 180, " rotate(90)")}{vine(W - o - 11, o + 90, H - 2 * o - 180, " rotate(90)")}
      <path d="M{o} {o}H{W - o}V{H - o}H{o}ZM{i} {i}H{W - i}V{H - i}H{i}Z" fill="none" stroke="url(#g)" stroke-width="7"/><path d="M{i + 15} {i + 15}H{W - i - 15}V{H - i - 15}H{i + 15}Z" fill="none" stroke="#b4842e" stroke-width="2"/>
      <path d="{ray}" fill="#133a78" opacity=".55"/>{"".join(corner(cx, cy) for cx in (81, W - 81) for cy in (81, H - 81))}
      <path d="M560 180H1360q34 0 34 34q38 12 38 44q0 32 -38 44q0 34 -34 34H560q-34 0 -34 -34q-38 -12 -38 -44q0 -32 38 -44q0 -34 34 -34Z" fill="#133a78" stroke="url(#g)" stroke-width="6"/><path d="M576 196H1344q30 0 34 32q34 10 34 30q0 20 -34 30q-4 32 -34 32H576q-30 0 -34 -32q-34 -10 -34 -30q0 -20 34 -30q4 -32 34 -32Z" fill="none" stroke="#f4d27c" stroke-width="1.6"/>
      <g transform="translate(560 715)">{scroll(800, 46, "#b4842e", 2)}</g>''', W, H)
    return ["layer back 0 0 1 0 1 0", "layer frame 0 0 1 0 1 0", f"glint {W - 40} {o + 3} 40 {o + 3} 7 18 2 30 1 0.9 0.6", f"glint 40 {H - o - 3} {W - 40} {H - o - 3} 7 18 11 30 1 0.9 0.6",
            "glint 1390 182 530 182 4 18 7 24 1 0.9 0.6", "shimmer 5 frame 0.35 500 700 6"]


WIDE = Wide(scene, LABELS="amiri", TEXT_SIZE=96, lines_at=(590,), room=1500, text="#1b120a", number="#a06a12", shadow="#fff6dc", shadow_strength=.6, COMES="show",
            surah_at=Spot(960, 284, 84, "#ffe9b4", room=720, above=80), juz_at=Spot(960, 420, 38, "#6b4a1a", font="body"),
            reciter_at=Spot(960, 846, 62, "#133a78", room=900), riwayah_at=Spot(960, 906, 36, "#6b4a1a", font="body"))
