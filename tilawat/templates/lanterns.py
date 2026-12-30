"""Vertical template: brass lanterns hanging in the dark, swinging a little, with warm light."""

from .. import picture as p
from .ornament import GOLD
from .shapes import girih, star
from .vertical import Look

LABELS = "ruqaa"
LOOK = Look(now="#ffe9a8", glow="#ff9d1c", inner_glow="#ffc860", shadow="#0a0402", said_glow=.3, middle=1050, reciter_y=1370, surah="#ffe2a8", ayahs="#e9d2b4", surah_y=590)
W, H = LOOK.size


def scene(add, seconds):
    x, y = p.grid(W, H)
    a = p.tone((.5 + .5 * (p.noise(3, W, H, cells=4, octaves=7) - .5))[..., None], (0, "#0a0506"), (1, "#3a1c14"))
    a = p.draw(a * .8, f'<defs><pattern id="p" width="180" height="180" patternUnits="userSpaceOnUse"><path d="{girih(180)}" fill="none" stroke="#ffb35a" stroke-width="1.6"/></pattern></defs><rect width="{W}" height="{H}" fill="url(#p)" opacity=".10"/>')
    add("back", p.film(p.vignette(a, .5)), W, H)
    lamp = f'''<defs>{GOLD}<radialGradient id="l" cx=".5" cy=".55" r=".6"><stop offset="0" stop-color="#fffbe0"/><stop offset=".35" stop-color="#ffd070"/><stop offset="1" stop-color="#b4500c"/></radialGradient><pattern id="n" width="26" height="26" patternUnits="userSpaceOnUse"><path d="{star(13, 13, 11)}" fill="none" stroke="#5a3006" stroke-width="3"/></pattern></defs>
      <path d="M130 0V150" stroke="url(#g)" stroke-width="5"/><circle cx="130" cy="158" r="13" fill="none" stroke="url(#g)" stroke-width="6"/>
      <path d="M130 170C150 196 186 206 196 246H64C74 206 110 196 130 170Z" fill="url(#g)"/><rect x="54" y="244" width="152" height="16" rx="5" fill="url(#g)"/>
      <path d="M62 260H198L216 330L186 440H74L44 330Z" fill="url(#l)"/><path d="M62 260H198L216 330L186 440H74L44 330Z" fill="url(#n)"/>
      <path d="M62 260L44 330L74 440M198 260L216 330L186 440M106 260L98 330L110 440M154 260L162 330L150 440M44 330H216" fill="none" stroke="url(#g)" stroke-width="6"/>
      <rect x="66" y="438" width="128" height="15" rx="5" fill="url(#g)"/><path d="M84 453H176C168 476 146 484 130 506C114 484 92 476 84 453Z" fill="url(#g)"/><circle cx="130" cy="516" r="9" fill="url(#g)"/>'''
    ops = ["layer back 0 0 1 0 1 0"]
    for i, (cx, top, k) in enumerate(((210, -60, .8), (540, -20, 1.05), (880, -110, .8))):
        w, h = round(260 * k), round(530 * k)
        add(f"lamp{i}", f'<g transform="scale({k})">{lamp}</g>', w, h)
        ops += [f"glow {cx} {top + round(345 * k)} {round(420 * k)} {round(400 * k)} 0.22 0.10 0.025 0.12 {3 + i}", f"layer lamp{i} {cx - w // 2} {top} 1 7 {5 + i} {.3 * i}", f"glow {cx} {top + round(345 * k)} {round(120 * k)} {round(120 * k)} 0.30 0.19 0.08 0.2 {2.3 + i * .7}"]
    return ops + ["dust 5 100 300 1800 14 1 0.75 0.4"]
