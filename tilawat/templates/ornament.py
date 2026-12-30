"""Ornaments shared by the wide templates, as SVG."""
import math

from .shapes import dome, minaret, star

TAU = math.tau
f1 = lambda v: f"{v:.1f}"


def ramp(name, *stops, down=False):
    """A linear gradient: stops are "#colour" or ("#colour", opacity), spread evenly"""
    s = [(c, 1) if isinstance(c, str) else c for c in stops]
    return (f'<linearGradient id="{name}" x1="0" y1="0" x2="{0 if down else 1}" y2="{1 if down else 0}">'
            + "".join(f'<stop offset="{i / (len(s) - 1):.3f}" stop-color="{c}" stop-opacity="{o}"/>' for i, (c, o) in enumerate(s)) + "</linearGradient>")


GOLD = ramp("g", "#8a5a14", "#e0b24a", "#fff0b8", "#cf9a34", "#f5da86", "#94641a")
SILVER = ramp("sv", "#7c87a0", "#e9edf8", "#a9b2c8", "#ffffff", "#8791aa")
SOFT = '<filter id="{0}" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="{1}"/></filter>'


def soft(name, size):
    return SOFT.format(name, size)


def petal(cx, cy, r0, r1, a, wide):
    """A pointed petal from r0 to r1 at angle a"""
    c, s, m = math.cos(a), math.sin(a), (r0 + r1) / 2
    p = lambda r, t: f"{cx + r * c - t * s:.1f} {cy + r * s + t * c:.1f}"
    return f"M{p(r0, 0)}Q{p(m, wide)} {p(r1, 0)}Q{p(m, -wide)} {p(r0, 0)}Z"


def ring(cx, cy, r):
    return f"M{cx - r:.1f} {cy:.1f}a{r:.1f} {r:.1f} 0 1 0 {2 * r:.1f} 0a{r:.1f} {r:.1f} 0 1 0 {-2 * r:.1f} 0Z"


def scallops(cx, cy, r, n, out):
    """A ring of small arches"""
    d = ""
    for i in range(n):
        a, b = TAU * i / n, TAU * (i + 1) / n
        m = (a + b) / 2
        d += (f"M{cx + r * math.cos(a):.1f} {cy + r * math.sin(a):.1f}Q{cx + (r + out) * math.cos(a + .1 * (b - a)):.1f} {cy + (r + out) * math.sin(a + .1 * (b - a)):.1f} "
              f"{cx + (r + out) * math.cos(m):.1f} {cy + (r + out) * math.sin(m):.1f}Q{cx + (r + out) * math.cos(b - .1 * (b - a)):.1f} {cy + (r + out) * math.sin(b - .1 * (b - a)):.1f} "
              f"{cx + r * math.cos(b):.1f} {cy + r * math.sin(b):.1f}")
    return d


def mandala(r, colour="url(#g)", kind=0, line=2.2):
    """A lace wheel in a square of 2r"""
    lines, fills = [], []
    n = (24, 16, 20)[kind % 3]
    for k in ((.98, .9, .62, .56, .3, .12), (.97, .74, .68, .42, .2), (.98, .84, .78, .5, .36, .16))[kind % 3]:
        lines.append(ring(r, r, r * k))
    a0, a1, b0, b1 = ((.62, .9, .3, .56), (.74, .97, .42, .68), (.5, .78, .16, .36))[kind % 3]
    for i in range(n):
        a = TAU * i / n
        lines.append(petal(r, r, r * a0, r * a1, a, r * .085))
        fills.append(petal(r, r, r * (a0 + .06), r * (a1 - .06), a, r * .035))
        lines.append(petal(r, r, r * b0, r * b1, a + TAU / n / 2, r * .05))
        q = a + TAU / n / 2
        fills.append(ring(r + r * (a1 - .045) * math.cos(q), r + r * (a1 - .045) * math.sin(q), r * .017))
    lines.append(scallops(r, r, r * ((.9, .68, .78)[kind % 3]), n * 2, r * .06))
    fills.append(star(r, r, r * .1, .5, 8))
    if kind % 3 != 1:
        lines.append(scallops(r, r, r * .36, 12, r * .08))
    return f'<g fill="none" stroke="{colour}" stroke-width="{line}"><path d="{"".join(lines)}"/></g><path fill="{colour}" d="{"".join(fills)}"/>'


def chain(x0, x1, y, size=17, step=46, colour="url(#g)"):
    """A thin line of linked diamonds"""
    d, dots, x, i = "", "", x0, 0
    while x <= x1:
        s = size if i % 2 == 0 else size * .55
        for k in (1, .5):
            d += f"M{x - s * k:.1f} {y}L{x:.1f} {y - s * k:.1f}L{x + s * k:.1f} {y}L{x:.1f} {y + s * k:.1f}Z"
        dots += ring(x + step / 2, y, 2.4)
        x, i = x + step, i + 1
    return f'<path d="{d}M{x0} {y}H{x1}" fill="none" stroke="{colour}" stroke-width="1.8"/><path d="{dots}" fill="{colour}"/>'


def scroll(w, h, colour, width=3.0, n=None, turn=1):
    """A running vine with curls and leaves"""
    n = n or max(2, round(w / (h * 1.5)))
    s, m = w / n, h / 2
    stem, leaves = f"M0 {m}", ""
    for i in range(n):
        x, u = i * s, (1 if i % 2 else -1) * turn
        stem += f"C{x + s * .3:.1f} {m + u * h * .55:.1f} {x + s * .7:.1f} {m + u * h * .55:.1f} {x + s:.1f} {m}"
        cx, cy = x + s * .5, m - u * h * .06
        stem += f"M{x + s * .22:.1f} {m + u * h * .3:.1f}C{x + s * .2:.1f} {m - u * h * .4:.1f} {x + s * .8:.1f} {m - u * h * .45:.1f} {x + s * .72:.1f} {m + u * h * .02:.1f}S{cx - s * .12:.1f} {m + u * h * .15:.1f} {cx:.1f} {cy:.1f}"
        for a, r in ((-2.4, .3), (-1.57, .36), (-.74, .3)):
            leaves += petal(cx, cy, 2, h * r, a * u * -1 if u > 0 else a, h * .09)
        leaves += petal(x + s * .97, m, 2, h * .34, 1.57 * u, h * .08) + ring(cx, cy, h * .05)
    return f'<path d="{stem}" fill="none" stroke="{colour}" stroke-width="{width}" stroke-linecap="round"/><path d="{leaves}" fill="{colour}"/>'


def cartouche(x, y, w, h, tip):
    """A long bar with stepped, pointed ends"""
    r = x + w
    return (f"M{x + tip} {y}H{r - tip}q{tip * .12} {h * .16} {tip * .35} {h * .18}q{tip * .1} {h * .22} {tip * .65} {h * .32}q{-tip * .55} {h * .1} {-tip * .65} {h * .32}q{-tip * .23} {h * .02} {-tip * .35} {h * .18}"
            f"H{x + tip}q{-tip * .12} {-h * .16} {-tip * .35} {-h * .18}q{-tip * .1} {-h * .22} {-tip * .65} {-h * .32}q{tip * .55} {-h * .1} {tip * .65} {-h * .32}q{tip * .23} {-h * .02} {tip * .35} {-h * .18}Z")


def city(w, base, seed=0, deep=0):
    """A row of domes and minarets standing on base, with the ground filled down to `deep` below it"""
    d = f"M0 {base}V{base + deep}H{w}V{base}Z" if deep else ""
    x, i = 40, seed
    while x < w:
        k = i % 7
        if k in (0, 4):
            d += minaret(x, base + 2, 26, 190 + 50 * (i % 3))
            x += 95
        elif k in (2, 5):
            d += dome(x + 90, base + 2, 190, 150 + 14 * (i % 4))
            x += 215
        else:
            d += dome(x + 42, base + 2, 92, 78 + 9 * (i % 5)) + f"M{x - 20} {base + 2}V{base - 26}H{x + 110}V{base + 2}Z"
            x += 118
        i += 1
    return d


def bloom(cx, cy, r, colour, n=8, line=2):
    """An open flower seen from above"""
    d = "".join(petal(cx, cy, r * .16, r, TAU * i / n, r * .34) for i in range(n)) + "".join(petal(cx, cy, r * .12, r * .6, TAU * (i + .5) / n, r * .2) for i in range(n))
    return f'<path d="{d}" fill="{colour}" fill-opacity=".35" stroke="{colour}" stroke-width="{line}"/>'
