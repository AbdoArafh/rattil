"""Shared drawings of a wooden ship at sea, and gilded ornament for frames."""
import math

from .shapes import star

GOLD = ('<linearGradient id="g" x1="0" y1="0" x2="1" y2="0.3"><stop offset="0" stop-color="#8d611d"/><stop offset=".2" stop-color="#e0b552"/>'
        '<stop offset=".42" stop-color="#fdeaa9"/><stop offset=".62" stop-color="#cc9635"/><stop offset=".82" stop-color="#f0d17a"/><stop offset="1" stop-color="#96681f"/></linearGradient>')


def dhow(k=1.0):
    """(svg, width, height): a ship with two lateen sails, its waterline at the bottom edge"""
    planks = "".join(f'<path d="M{70 + i * 14} {470 + i * 15}Q300 {512 + i * 13} {560 - i * 12} {462 + i * 15}" fill="none" stroke="#2a150c" stroke-width="2" opacity=".6"/>' for i in range(4))
    seams = "".join(f"M{250 + (t - .5) * 30:.0f} {58 + 330 * t:.0f}L{505 - (1 - t) * 210:.0f} {410 - (1 - t) * 240:.0f}" for t in (.3, .5, .7, .88))
    lamp = lambda x, y, r: f'<circle cx="{x}" cy="{y}" r="{r * 5}" fill="url(#o)"/><circle cx="{x}" cy="{y}" r="{r}" fill="#fff0b8"/>'
    svg = f'''<defs><linearGradient id="v" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff0cf"/><stop offset=".5" stop-color="#e9bd86"/><stop offset="1" stop-color="#9c6248"/></linearGradient>
      <linearGradient id="h" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7a4526"/><stop offset="1" stop-color="#2b150d"/></linearGradient>
      <radialGradient id="o"><stop offset="0" stop-color="#ffcf6b" stop-opacity=".75"/><stop offset="1" stop-color="#ffb54a" stop-opacity="0"/></radialGradient></defs>
      <g stroke="#2a150c" stroke-linecap="round"><path d="M282 470L302 96" stroke-width="10"/><path d="M448 468L460 236" stroke-width="8"/>
      <path d="M170 418L352 20" stroke-width="7"/><path d="M392 440L520 190" stroke-width="6"/><path d="M302 100L70 462M302 100L562 452M460 238L566 452" stroke-width="1.6" opacity=".8"/></g>
      <path d="M352 24C330 170 262 320 172 414C300 428 420 424 508 412C470 260 420 130 352 24Z" fill="url(#v)"/><path d="{seams}" fill="none" stroke="#8a5638" stroke-width="2" opacity=".45"/>
      <path d="M520 194C508 290 460 390 394 438C470 446 540 442 590 430C580 340 560 260 520 194Z" fill="url(#v)" opacity=".94"/>
      <path d="M40 438C60 520 110 560 170 572H470C530 560 570 510 612 418C560 448 520 456 470 458H150C100 456 70 450 40 438Z" fill="url(#h)"/>
      <path d="M40 438C70 450 100 456 150 458H470C520 456 560 448 612 418" fill="none" stroke="#d99b5a" stroke-width="5"/>{planks}
      <path d="M545 430V396H596V424" fill="#5a301b" stroke="#d99b5a" stroke-width="3"/>{lamp(570, 384, 6)}{lamp(60, 424, 5)}'''
    return f'<g transform="scale({k})">{svg}</g>', math.ceil(660 * k), math.ceil(566 * k)


def vine(w, h):
    """A gilded band of curling stems, buds and stars, w wide and centred on h / 2"""
    m, n = h / 2, max(2, round(w / (h * 1.5)))
    s = w / n
    d, buds = f"M0 {m}", ""
    for i in range(n):
        u = -1 if i % 2 else 1
        x = i * s
        d += f"C{x + s * .3:.1f} {m - u * h * .62:.1f} {x + s * .7:.1f} {m - u * h * .62:.1f} {x + s:.1f} {m}"
        cx, cy = x + s / 2, m + u * h * .06
        d += f"M{x + s * .16:.1f} {m - u * h * .24:.1f}C{x + s * .2:.1f} {m + u * h * .34:.1f} {cx + s * .2:.1f} {m + u * h * .3:.1f} {cx + s * .1:.1f} {cy - u * h * .06:.1f}M{x + s:.1f} {m}"
        buds += f"M{cx - s * .07:.1f} {cy:.1f}q{s * .07:.1f} {-h * .2:.1f} {s * .14:.1f} 0q{-s * .07:.1f} {h * .2:.1f} {-s * .14:.1f} 0z" + star(x, m, h * .13, .5)
        for a in (.3, .72):
            lx, ly = x + s * a, m - u * h * .40
            buds += f"M{lx:.1f} {ly:.1f}q{s * .06:.1f} {-u * h * .12:.1f} {s * .11:.1f} {u * h * .03:.1f}q{-s * .06:.1f} {u * h * .09:.1f} {-s * .11:.1f} {-u * h * .03:.1f}z"
    return f'<path d="{d}" fill="none" stroke="url(#g)" stroke-width="{h * .055:.1f}" stroke-linecap="round"/><path d="{buds}" fill="url(#g)"/>'


def medallion(r):
    """A gilded round flower of stars, centred on (r, r)"""
    petals = "".join(f'<g transform="rotate({i * 360 / 16} {r} {r})"><path d="M{r} {r * .06}C{r * 1.17} {r * .22} {r * 1.12} {r * .38} {r} {r * .47}C{r * .88} {r * .38} {r * .83} {r * .22} {r} {r * .06}Z" fill="{"#123c55" if i % 2 else "#7a1f2b"}" stroke="url(#g)" stroke-width="{r * .022}"/></g>' for i in range(16))
    return (f'<circle cx="{r}" cy="{r}" r="{r * .97}" fill="#071a2c" stroke="url(#g)" stroke-width="{r * .03}"/>{petals}<path d="{star(r, r, r * .5, .8, 16)}" fill="url(#g)"/>'
            f'<path d="{star(r, r, r * .40, .76)}" fill="#071a2c"/><path d="{star(r, r, r * .28, .6)}" fill="url(#g)"/><circle cx="{r}" cy="{r}" r="{r * .08}" fill="#7a1f2b"/>')
