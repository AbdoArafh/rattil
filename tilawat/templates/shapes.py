"""Geometric shapes shared by templates, as SVG paths."""
import math


def star(cx, cy, r, k=0.765, n=8, turn=0.0):
    p = []
    for i in range(2 * n):
        a = math.pi * i / n + turn
        q = r if i % 2 == 0 else r * k
        p.append(f"{cx + q * math.cos(a):.1f} {cy + q * math.sin(a):.1f}")
    return "M" + "L".join(p) + "Z"


def girih(step):
    """A tile of eight-point stars joined by crosses"""
    s = step
    d = star(s / 2, s / 2, s * 0.5) + star(s / 2, s / 2, s * 0.30) + star(s / 2, s / 2, s * 0.13, 0.5)
    for cx, cy in ((0, 0), (s, 0), (0, s), (s, s)):
        d += star(cx, cy, s * 0.21) + star(cx, cy, s * 0.1, 0.5)
    return d


def crescent(x, y, r):
    """A finial: rod, bead and crescent, standing on (x, y)"""
    cy = y - r * 4
    return (f"M{x - r * .16} {y}L{x + r * .16} {y}L{x + r * .1} {cy + r}L{x - r * .1} {cy + r}Z"
            f"M{x - r * .4} {y - r}a{r * .4} {r * .4} 0 1 0 {r * .8} 0a{r * .4} {r * .4} 0 1 0 {-r * .8} 0Z"
            f"M{x - r * .55} {cy - r * .8}A{r} {r} 0 1 0 {x + r * .55} {cy - r * .8}A{r * .78} {r * .78} 0 1 1 {x - r * .55} {cy - r * .8}Z")


def dome(x, y, w, h):
    """An onion dome on a drum, with its base centred on (x, y)"""
    a = w / 2
    return (f"M{x - a * .9} {y}V{y - h * .2}H{x - a * .96}V{y - h * .25}H{x - a * .88}"
            f"C{x - a * 1.25} {y - h * .55} {x - a * .75} {y - h * .8} {x - a * .28} {y - h * .9}Q{x - a * .06} {y - h * .95} {x} {y - h * 1.06}"
            f"Q{x + a * .06} {y - h * .95} {x + a * .28} {y - h * .9}C{x + a * .75} {y - h * .8} {x + a * 1.25} {y - h * .55} {x + a * .88} {y - h * .25}"
            f"H{x + a * .96}V{y - h * .2}H{x + a * .9}V{y}Z" + crescent(x, y - h * 1.03, w * .055))


def minaret(x, y, w, h):
    a = w / 2
    d = f"M{x - a} {y}V{y - h * .5}H{x + a}V{y}Z"
    for at, k in ((.5, 1.5), (.74, 1.25)):  # balconies
        t = y - h * at
        d += f"M{x - a * .9} {t + a * .9}L{x - a * k} {t}V{t - a * .55}H{x + a * k}V{t}L{x + a * .9} {t + a * .9}Z"
    d += f"M{x - a * .72} {y - h * .5}V{y - h * .74}H{x + a * .72}V{y - h * .5}Z"
    d += f"M{x - a * .5} {y - h * .74}V{y - h * .86}H{x + a * .5}V{y - h * .74}Z"
    return d + dome(x, y - h * .85, w * .8, h * .11)


def windows(rects):
    return "".join(f"M{x} {y}v{-h * .6:.1f}q0 {-h * .28:.1f} {w / 2} {-h * .4:.1f}q{w / 2} {h * .12:.1f} {w / 2} {h * .4:.1f}v{h * .6:.1f}z" for x, y, w, h in rects)
