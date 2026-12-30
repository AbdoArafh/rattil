"""Vertical template: a glass card with a progress line, like a music player, over misty mountains."""

import numpy as np

from .. import picture as p
from .ornament import ramp
from .vertical import Look

LOOK = Look(now="#ffe08a", glow="#ffb347", inner_glow="#ffd38a", shadow="#0a0d18", text_size=100, width=790, middle=800, surah_y=330, reciter_y=1100, surah="#ffffff", ayahs="#dbe2f0")
W, H = LOOK.size


def scene(add, seconds):
    x, y = p.grid(W, H)
    a = p.photo("misty_ridge", W, H, x=.36, y=.5)
    a = p.tone(p.levels(a, 0, .95, 1.1), (0, "#070a14"), (.3, "#262c42"), (.7, "#8d96ad"), (1, "#dfe5ee"), keep=.25)
    card = p.shape('<rect x="80" y="300" width="920" height="1130" rx="64" fill="#fff"/>', W, H)
    a = a * (1 - .30 * p.blur(card, 40))[..., None]
    glass = p.blur(a, 34) * .42 + p.colour("#141a2c") * .34
    a = p.mix(a, glass, card)
    a = p.draw(a, f'''<defs>{ramp("e", ("#ffffff", .75), ("#ffffff", .10), ("#ffffff", .35), down=True)}</defs><rect x="81" y="301" width="918" height="1128" rx="63" fill="none" stroke="url(#e)" stroke-width="2.5"/>
      <path d="M160 1346H920" stroke="#fff" stroke-opacity=".28" stroke-width="8" stroke-linecap="round"/>''')
    add("back", p.film(p.vignette(a, .3)), W, H)
    add("out", 1 - card, W, H)
    fog = p.clouds("misty_ridge", 2400, H, .5, 1, "#e8edf6", (.75, 1), y=.8)
    fog[..., 3] *= p.step(np.arange(H, dtype=np.float32), 0, 700)[:, None]
    add("fog", fog, fog.shape[1], H)
    return ["layer back 0 0 1 0 1 0", "drift fog 0 16 0.35 out", f"bar 920 160 1346 8 1 1 1 {seconds:.2f}"]
