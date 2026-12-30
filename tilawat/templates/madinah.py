"""Shared drawings of old Madinah: clay rooms with roofs of palm trunks, hair curtains, palms and mount Uhud.
An artist's impression after the descriptions of the Prophet's chambers, not a reconstruction."""
import math
import random


def clay(w, h, seed=3, top="#d9b184", bottom="#b98a5c"):
    """A plastered mud wall, lit from above, with straw and fine cracks"""
    r = random.Random(seed)
    straw = "".join(f"M{(x := r.uniform(0, w)):.0f} {(y := r.uniform(0, h)):.0f}l{r.uniform(-16, 16):.0f} {r.uniform(-7, 7):.0f}" for _ in range(int(w * h / 5200)))
    cracks = ""
    for _ in range(int(w * h / 190000)):
        x, y = r.uniform(0, w), r.uniform(0, h)
        cracks += f"M{x:.0f} {y:.0f}"
        for _ in range(7):
            cracks += f"l{r.uniform(-14, 26):.0f} {r.uniform(4, 26):.0f}"
    return f'''<defs><linearGradient id="c" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient>
      <filter id="n" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.009 0.014" numOctaves="5" seed="{seed}"/><feColorMatrix values="0 0 0 0 0.36  0 0 0 0 0.20  0 0 0 0 0.09  1.5 0 0 0 -0.55"/></filter>
      <filter id="m" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.25" numOctaves="2" seed="{seed + 1}"/><feColorMatrix values="0 0 0 0 0.25  0 0 0 0 0.13  0 0 0 0 0.05  0.9 0 0 0 -0.36"/></filter></defs>
      <path d="M0 0H{w}V{h}H0Z" fill="url(#c)"/><rect width="{w}" height="{h}" filter="url(#n)" opacity=".5"/><rect width="{w}" height="{h}" filter="url(#m)" opacity=".5"/>
      <path d="{straw}" stroke="#f0d3a2" stroke-width="2" opacity=".45" stroke-linecap="round"/><path d="{cracks}" fill="none" stroke="#6b4323" stroke-width="1.6" opacity=".35"/>'''


def beams(w, step, r, seed=5):
    """The ends of palm trunks that carry a roof, with their shadows on the wall below, 5 r high"""
    g, out = random.Random(seed), []
    shade = "".join(f"M{x - r * .8:.0f} {r * 2.2}h{r * 1.6}l{r * .7:.0f} {r * 2.4}h{-r * 1.5}z" for x in range(step // 2, w + step, step))
    for x in range(step // 2, w + step, step):
        q = r * g.uniform(.86, 1.06)
        y = r * 1.35 + g.uniform(-2, 2)
        rings = "".join(f'<circle cx="{x + g.uniform(-1, 1):.1f}" cy="{y:.1f}" r="{q * k:.1f}"/>' for k in (.78, .55, .32))
        out.append(f'<circle cx="{x}" cy="{y:.1f}" r="{q:.1f}" fill="#8a5f3a"/><circle cx="{x}" cy="{y:.1f}" r="{q:.1f}" fill="url(#k)"/><g fill="none" stroke="#4d2f18" stroke-width="2" opacity=".6">{rings}</g>')
    return f'<defs><radialGradient id="k" cx=".4" cy=".3" r=".9"><stop offset="0" stop-color="#e0ae74" stop-opacity=".75"/><stop offset="1" stop-color="#3a200e" stop-opacity=".7"/></radialGradient></defs><path d="{shade}" fill="#5b3416" opacity=".33"/>' + "".join(out)


def thatch(w, h, seed=8):
    """The edge of a roof of palm leaves and clay, with leaves hanging over it"""
    g = random.Random(seed)
    leaves = "".join(f"M{(x := g.uniform(-20, w + 20)):.0f} {h * g.uniform(.1, .5):.0f}q{(d := g.uniform(-22, 22)):.0f} {h * .3:.0f} {d * 1.6:.0f} {h * g.uniform(.4, .62):.0f}" for _ in range(w // 5))
    return f'<path d="M0 {h * .2}Q{w * .25} {h * .12} {w * .5} {h * .2}T{w} {h * .17}V{h * .72}H0Z" fill="#7d5a35"/><path d="{leaves}" fill="none" stroke="#a5814c" stroke-width="3" opacity=".9"/><path d="M0 {h * .2}Q{w * .25} {h * .12} {w * .5} {h * .2}T{w} {h * .17}" fill="none" stroke="#e8c48c" stroke-width="4" opacity=".7"/>'


def frond(x, y, angle, size, bend, thick=1.0):
    """One palm leaf: a curved stem with leaflets on both sides"""
    d, n = "", max(9, min(24 if thick == 1 else 15, int(size / 11)))
    px, py = x, y
    t = size * .026 * thick  # half the width of a leaflet
    for i in range(1, n + 1):
        a = angle + bend * i / n
        px, py = px + size / n * math.cos(a), py + size / n * math.sin(a)
        k = size * .30 * math.sin(math.pi * min(1, i / n * .92 + .08)) ** .7
        for side in (-1, 1):
            b = a + side * .85
            ex, ey = px + k * math.cos(b), py + k * math.sin(b) + k * .25
            mx, my = px + k * .55 * math.cos(b), py + k * .5 * math.sin(b)
            nx, ny = side * t * math.cos(a), side * t * math.sin(a)  # drawn the same way round, so overlaps stay filled
            d += f"M{px - nx:.1f} {py - ny:.1f}Q{mx - nx:.1f} {my - ny:.1f} {ex:.1f} {ey:.1f}Q{mx + nx:.1f} {my + ny:.1f} {px + nx:.1f} {py + ny:.1f}Z"
    return d


def palm(x, y, h, lean=0.0, size=None):
    """A date palm with its foot at (x, y)"""
    s = size or h * .42
    tx, ty, w = x + lean * h, y - h, h * .035
    d = f"M{x - w} {y}Q{x - w * .6 + lean * h * .3} {y - h * .5} {tx - w * .55} {ty}H{tx + w * .55}Q{x + w * .8 + lean * h * .3} {y - h * .5} {x + w} {y}Z"
    for a, b in ((-3.0, -1.0), (-2.7, -.9), (-2.35, -.75), (-1.95, -.5), (-1.55, .15), (-1.2, .5), (-.8, .75), (-.45, .9), (-.12, 1.0), (.25, .9), (-3.4, -.9)):
        d += frond(tx, ty, a, s, b)
    return d


def uhud(w, h, seed=7):
    """The long broken line of mount Uhud"""
    r = random.Random(seed)
    pts = [.12, .42, .62, .55, .8, .7, .92, .74, .82, .58, .66, .4, .46, .2, .1]
    size = .09
    while len(pts) < 220:
        out = []
        for a, b in zip(pts, pts[1:]):
            out += [a, (a + b) / 2 + r.uniform(-size, size)]
        pts, size = out + [pts[-1]], size * .52
    step = w / (len(pts) - 1)
    return f"M0 {h}" + "".join(f"L{i * step:.1f} {h - p * h:.1f}" for i, p in enumerate(pts)) + f"L{w} {h}Z"


def ground(w, h):
    """Sand between the rooms and the mountain"""
    return (f'<defs><linearGradient id="d" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e2ab78"/><stop offset="1" stop-color="#b57f4d"/></linearGradient></defs>'
            f'<path d="M0 14Q{w * .3} 0 {w * .55} 12T{w} 8V{h}H0Z" fill="url(#d)"/><path d="M0 {h * .4}Q{w * .35} {h * .28} {w * .6} {h * .42}T{w} {h * .36}M0 {h * .65}Q{w * .3} {h * .74} {w * .6} {h * .62}T{w} {h * .7}" fill="none" stroke="#fbd3a0" stroke-width="2" opacity=".5"/>')


def room(x, y, w, h, wall, lit=False):
    """A small clay room with its foot at y, palm-trunk ends under its roof and a curtain in the door"""
    n = max(3, int(w // 22))
    ends = "".join(f'<circle cx="{x + (i + .5) * w / n:.1f}" cy="{y - h * .86:.1f}" r="{h * .035:.1f}"/>' for i in range(n))
    dw, dh, dx = h * .36, h * .62, x + w * .5 - h * .18
    folds = "".join(f"M{dx + dw * k:.1f} {y - dh}q{dw * .04:.1f} {dh * .5:.1f} 0 {dh}" for k in (.2, .4, .6, .8))
    glow = f'<path d="M{dx + dw * .8:.1f} {y}V{y - dh}H{dx + dw}V{y}Z" fill="#ffcf7e"/>' if lit else ""
    return (f'<path d="M{x} {y}L{x + w * .012} {y - h}H{x + w * .988}L{x + w} {y}Z" fill="{wall}"/><path d="M{x - 5} {y - h}H{x + w + 5}V{y - h * .92}H{x - 5}Z" fill="#6e4a2b"/>'
            f'<path d="M{x} {y - h - 3}H{x + w}" stroke="#ffd9a0" stroke-width="3" opacity=".6"/><g fill="#4e3018">{ends}</g>'
            f'<path d="M{dx - 5} {y}V{y - dh - 6}H{dx + dw + 5}V{y}Z" fill="#4e3018"/><path d="M{dx} {y}V{y - dh}H{dx + dw}V{y}Z" fill="#241a18"/><path d="{folds}" fill="none" stroke="#5b4a44" stroke-width="2.5"/>{glow}')
