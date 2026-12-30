"""Shared drawings of al-Masjid al-Haram: the Kaaba, the arcades around it and its marble floor. No writing on the kiswa, only ornament."""
import math

from .shapes import dome

GOLD = ('<linearGradient id="g" x1="0" y1="0" x2="1" y2="0.2"><stop offset="0" stop-color="#8f6420"/><stop offset=".2" stop-color="#dcb04c"/>'
        '<stop offset=".4" stop-color="#fbe7a4"/><stop offset=".6" stop-color="#cf9a37"/><stop offset=".8" stop-color="#efd078"/><stop offset="1" stop-color="#99691f"/></linearGradient>')


class Face:
    """One wall in perspective: at(u, v) is a point on it, u along the wall from the near corner and v up, both from 0 to 1"""

    def __init__(self, foot, top, far_foot, far_top):
        self.p = foot, top, far_foot, far_top
        self.k = (far_foot[1] - far_top[1]) / (foot[1] - top[1])  # how much smaller the far end looks

    def at(self, u, v):
        a, b, c, d = self.p
        t = u / ((1 - u) * self.k + u)
        return tuple((1 - v) * ((1 - t) * a[i] + t * c[i]) + v * ((1 - t) * b[i] + t * d[i]) for i in (0, 1))

    def path(self, points):
        return "M" + "L".join("%.1f %.1f" % self.at(u, v) for u, v in points)

    def quad(self, u0, v0, u1, v1):
        return self.path([(u0, v0), (u1, v0), (u1, v1), (u0, v1)]) + "Z"

    def ring(self, u, v, r, n=20):
        return self.path([(u + r * math.cos(math.tau * i / n), v + r * math.sin(math.tau * i / n)) for i in range(n)]) + "Z"

    def lamp(self, u, v, r, k=1.0):
        """The lamp-shaped medallion under the belt: a round body, pointed above and below"""
        q = [(0, 1.45), (.3, 1.05), (.42, .8), (.85, .5), (.95, 0), (.8, -.55), (.4, -.85), (0, -1.2), (-.4, -.85), (-.8, -.55), (-.95, 0), (-.85, .5), (-.42, .8), (-.3, 1.05)]
        return self.path([(u + r * k * x, v + r * k * y) for x, y in q]) + "Z"

    def plate(self, u0, v0, u1, v1, cut):
        """A panel with pointed ends"""
        m = (v0 + v1) / 2
        return self.path([(u0, m), (u0 + cut, v1), (u1 - cut, v1), (u1, m), (u1 - cut, v0), (u0 + cut, v0)]) + "Z"

    def stitch(self, u0, v0, u1, v1, waves=3):
        """Dense embroidered scrolls that fill a panel. Ornament only, never letters."""
        d, h, m = "", (v1 - v0) / 2, (v0 + v1) / 2
        n = max(8, int((u1 - u0) * 170))
        turns = max(1, round((u1 - u0) / (h * 2.1)))
        for w in range(waves):
            d += self.path([(u0 + (u1 - u0) * i / n, m + h * .86 * math.sin(math.tau * (turns * i / n + w / waves)) * (1 if w % 2 else .8)) for i in range(n + 1)])
        for i in range(2 * turns):
            u = u0 + (u1 - u0) * (i + .5) / (2 * turns)
            d += self.ring(u, m + h * (.42 if i % 2 else -.42), h * .26, 8) + self.path([(u, m - h * .8), (u, m + h * .8)])
        return d


def kaaba():
    """(svg, width, height): seen at night from the corner of the Black Stone, with the door on the right.
    Drawn after photos on Wikimedia Commons: "Kaabaالكعبة المشرفة،صلاة الفجر" and "The Kaaba in Mecca, Saudi Arabia" by AishaAbdel
    (CC BY-SA 4.0), and "Al Kaba" by Al Badr Massa (CC0). Places and sizes on the walls were measured in them."""
    near, top = (256, 574), (256, 40)
    left, right = Face(near, top, (28, 548), (30, 124)), Face(near, top, (606, 544), (603, 134))
    out, gold, pale = [], 'stroke="url(#g)" fill="none"', 'stroke="#ece6d6" fill="none"'
    add = out.append
    fill = lambda d, c="url(#g)", o=1: add(f'<path d="{d}" fill="{c}" opacity="{o}"/>')
    line = lambda d, w, c=gold: add(f'<path d="{d}" {c} stroke-width="{w}" stroke-linejoin="round"/>')

    def panel(f, u0, v0, u1, v1):
        fill(f.quad(u0, v0, u1, v1))
        fill(f.quad(u0 + .005, v0 + .005, u1 - .005, v1 - .005), "#15100a")
        line(f.stitch(u0 + .014, v0 + .009, u1 - .014, v1 - .009), 1.1)

    def lamp(f, u, v, r):
        fill(f.lamp(u, v, r))
        fill(f.lamp(u, v, r, .78), "#15100a")
        fill(f.lamp(u, v, r, .5))
        line(f.path([(u - r * .5, v), (u, v + r * .55), (u + r * .5, v), (u, v - r * .5), (u - r * .5, v)]), 1.2, 'stroke="#15100a" fill="none"')

    for f, cloth in ((left, "url(#l)"), (right, "url(#r)")):
        fill(f.quad(0, 0, 1, 1), cloth)
        fill(f.quad(0, .72, 1, 1), "url(#u)")  # the light of the minarets on the upper cloth
        seams = "".join(f.path([(i / 12, .03), (i / 12, 1)]) for i in range(1, 12))
        weave = "".join(f.path([(j / 48, v + (.012 if j % 2 else 0)) for j in range(49)]) for v in [i / 40 for i in range(1, 40)])
        add(f'<path d="{seams}" fill="none" stroke="#000" stroke-width="1.2" opacity=".35"/><path d="{weave}" fill="none" stroke="#fff" stroke-width=".9" opacity=".045"/>')
        fill(f.quad(0, .632, 1, .718))  # the belt: four long panels on each wall
        fill(f.quad(0, .637, 1, .713), "#15100a")
        line(f.path([(0, .644), (1, .644)]) + f.path([(0, .706), (1, .706)]), 1.6)
        for i in range(4):
            u0, u1 = i / 4 + .006, (i + 1) / 4 - .006
            line(f.plate(u0, .649, u1, .701, .022), 1.8)
            line(f.stitch(u0 + .02, .653, u1 - .02, .697), 1.1)
        for u in (.25, .5, .75):
            line(f.ring(u, .675, .010, 10), 1.6)
        panel(f, 0, .533, .05, .602)  # the square that turns the corner
        fill(f.ring(.012, .567, .022))
        panel(f, .965, .535, 1, .60)
    for u in (.148, .554, .925):
        lamp(left, u, .567, .021)
    panel(left, .236, .535, .472, .600)
    panel(left, .633, .535, .862, .600)
    for u in (.092, .452, .930):
        lamp(right, u, .567, .021)
    panel(right, .497, .535, .893, .600)
    for v in (.490, .405, .320, .235, .150):  # the lamps down the corner, half on each wall
        for f in (left, right):
            pts = [(max(0, u), w) for u, w in ((0, 1.4), (.45, .85), (.9, .4), (.95, -.1), (.7, -.65), (0, -1.15))]
            half = lambda k: f.path([(.019 * k * u, v + .021 * k * w) for u, w in pts]) + "Z"
            fill(half(1))
            fill(half(.72), "#15100a")
            fill(half(.45))

    # the curtain of the door
    d, a, b, lo, hi = right, .128, .408, .078, .612
    fill(d.path([(a, lo), (b + .008, lo), (b, hi), (a, hi)]) + "Z")
    fill(d.path([(a + .005, lo + .005), (b + .003, lo + .005), (b - .005, hi - .005), (a + .005, hi - .005)]) + "Z", "#17110b")
    c = (a + b) / 2
    for u0, u1 in ((a + .010, a + .036), (b - .036, b - .010)):  # the side borders
        line(d.quad(u0, lo + .012, u1, hi - .012), 1.4)
        u = (u0 + u1) / 2
        for i in range(6):
            v = lo + .03 + i * (hi - lo - .06) / 5
            fill(d.ring(u, v, .0105, 12))
            fill(d.ring(u, v, .006, 10), "#17110b")
            if i < 5:
                line(d.path([(u + .009 * math.sin(math.tau * 2 * q / 16), v + .016 + .062 * q / 16) for q in range(17)]) + d.path([(u - .009 * math.sin(math.tau * 2 * q / 16), v + .016 + .062 * q / 16) for q in range(17)]), 1.3)
    p, q = a + .044, b - .044
    for v0, v1 in ((.575, .600), (.545, .570), (.432, .452), (.322, .340)):
        line(d.quad(p, v0, q, v1), 1.3)
        line(d.stitch(p + .006, v0 + .003, q - .006, v1 - .003), .9)
    line(d.quad(p, .460, q, .537), 1.3)
    for i in range(4):
        u = p + (q - p) * (i + .5) / 4
        fill(d.lamp(u, .496, .021), "#cfa548")
        fill(d.lamp(u, .496, .0165), "#17110b")
        line(d.lamp(u, .496, .012), 1.5, pale)
        fill(d.lamp(u, .496, .006), "#ece6d6")
    fill(d.quad(p, .348, q, .425))
    fill(d.plate(p + .002, .351, q - .002, .422, .02), "#17110b")
    line(d.plate(p + .008, .355, q - .008, .418, .02), 1.6, pale)
    line(d.stitch(p + .024, .360, q - .024, .413, 4), 1.1, pale)
    for u, side in ((p + .035, 0), (q - .035, 1)):
        x0, x1 = (p, c - .004) if not side else (c + .004, q)
        line(d.quad(x0, .235, x1, .314), 1.3)
        fill(d.ring(u, .274, .032))
        fill(d.ring(u, .274, .028), "#17110b")
        line(d.ring(u, .274, .023), 2, pale)
        line("".join(d.path([(u, .274), (u + .021 * math.cos(math.tau * i / 10), .274 + .021 * math.sin(math.tau * i / 10))]) for i in range(10)), 1.4, pale)
        fill(d.ring(u, .274, .009))
        for v0, v1 in ((.196, .228), (.160, .190), (.124, .154), (.086, .117)):
            line(d.quad(x0, v0, x1, v1), 1.3)
            line(d.stitch(x0 + .005, v0 + .004, x1 - .005, v1 - .004), .9)
    # the curtain is drawn open in a tall triangle, with the golden door behind it
    base = .046
    fill(d.path([(c, .345), (c - .075, lo - .003), (c - .062, lo - .003), (c - .062, base), (c + .062, base), (c + .062, lo - .003), (c + .075, lo - .003)]) + "Z", "url(#d)")
    line(d.path([(c, .345), (c, base)]), 2, 'stroke="#6b4410" fill="none"')
    for v in (.10, .155, .21):
        w = .075 * (.345 - v) / (.345 - lo)
        line(d.path([(c - w, v), (c + w, v)]), 1.5, 'stroke="#8a5c1a" fill="none"')
    line(d.path([(c - .016, .128), (c + .016, .128)]), 3, 'stroke="#2a1a08" fill="none"')
    line(d.path([(c - .075, lo - .003), (c, .345), (c + .075, lo - .003)]), 2)
    fill(d.quad(c - .074, base - .010, c + .074, base), "#e4bd62")

    # the sloping marble at the foot, with the rings that hold the cloth, and the silver frame of the Black Stone
    (x0, y0), (x1, y1), (x2, y2) = left.at(1, .035), left.at(0, .035), right.at(1, .035)
    f0, f1, f2 = left.at(1, 0), left.at(0, 0), right.at(1, 0)
    add(f'<path d="M{x0:.1f} {y0:.1f}L{x1} {y1:.1f}V{f1[1] + 9}L{f0[0] - 9:.1f} {f0[1] + 6}Z" fill="#a9a196"/><path d="M{x2:.1f} {y2:.1f}L{x1} {y1:.1f}V{f1[1] + 9}L{f2[0] + 9:.1f} {f2[1] + 6}Z" fill="#dcd3c3"/>')
    for f in (left, right):
        for i in range(1, 14):
            x, y = f.at(i / 14, .031)
            add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2" fill="#e4bd62"/>')
    x, y = near[0], right.at(0, .088)[1]
    add(f'<ellipse cx="{x}" cy="{y:.1f}" rx="10" ry="13" fill="#d5d8de"/><ellipse cx="{x}" cy="{y:.1f}" rx="5.5" ry="8" fill="#191315"/>')
    defs = (f'<defs>{GOLD}<linearGradient id="l" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#17161b"/><stop offset="1" stop-color="#0b0a0e"/></linearGradient>'
            '<linearGradient id="r" x1="0" y1="0" x2="1" y2="0.2"><stop offset="0" stop-color="#1d1b20"/><stop offset=".6" stop-color="#151318"/><stop offset="1" stop-color="#0e0d11"/></linearGradient>'
            '<linearGradient id="u" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8f8b96" stop-opacity=".26"/><stop offset="1" stop-color="#8f8b96" stop-opacity="0"/></linearGradient>'
            '<linearGradient id="d" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a1a0a"/><stop offset=".35" stop-color="#a8701f"/><stop offset=".75" stop-color="#dda543"/><stop offset="1" stop-color="#c48a2e"/></linearGradient></defs>')
    return defs + "".join(out), 632, 590


def arch(x, y, w, h):
    """A pointed arch opening with its foot at y, centred on x"""
    a, s = w / 2, h - w * .62
    return f"M{x - a:.1f} {y}V{y - s:.1f}C{x - a:.1f} {y - s - w * .36:.1f} {x - a * .45:.1f} {y - h * .97:.1f} {x} {y - h:.1f}C{x + a * .45:.1f} {y - h * .97:.1f} {x + a:.1f} {y - s - w * .36:.1f} {x + a:.1f} {y - s:.1f}V{y}Z"


def tower(x, y, w, h):
    """A white minaret with two balconies and a slim lantern, standing on (x, y)"""
    a, up = w / 2, lambda f: y - h * f
    d = f"M{x - a} {y}L{x - a * .92} {up(.30)}H{x + a * .92}L{x + a} {y}Z"
    d += f"M{x - a * .74} {up(.30)}L{x - a * .62} {up(.74)}H{x + a * .62}L{x + a * .74} {up(.30)}Z"
    rails = ""
    for f, k in ((.30, 1.5), (.74, 1.22)):
        t = up(f)
        d += f"M{x - a * .9} {t + a * .8}L{x - a * k} {t}V{t - a * .5}H{x + a * k}V{t}L{x + a * .9} {t + a * .8}Z"
        d += "".join(f"M{x + a * k * q - 1.5} {t - a * .5}v{-a * .9}h3v{a * .9}z" for q in (-.8, -.4, 0, .4, .8)) + f"M{x - a * k} {t - a * 1.4}h{2 * a * k}l{-a * .3} {-a * .4}h{-2 * a * k + a * .6}z"
        rails += f"M{x - a * k} {t - a * .28}h{2 * a * k}v{a * .1}h{-2 * a * k}zM{x - a * k * .8} {t - a * .5}h{a * k * 1.6}v{-a * .8}h{-a * k * 1.6}z"
    d += f"M{x - a * .42} {up(.74) - a * 1.7}V{up(.87)}H{x + a * .42}V{up(.74) - a * 1.7}Z"
    return d + dome(x, up(.865), w * .56, h * .085), rails


def haram(w, h, wall_h, towers):
    """The mosque around the Kaaba at night: the low stone portico with its small white domes, the tall white arches behind it
    and pairs of white minarets. towers are (x, width, height). After the same photos."""
    y = h - wall_h
    body, rails = map("".join, zip(*(tower(x, y + 14, a, b) for x, a, b in towers)))
    halo = "".join(f'<ellipse cx="{x}" cy="{y - b * f:.0f}" rx="{a * 2.1}" ry="{a * 2.1}" fill="url(#o)"/>' for x, a, b in towers for f in (.27, .70))
    low = wall_h * .43  # height of the portico
    big, small = wall_h * .82, wall_h * .30
    foot = h - low + 4
    upper = "".join(arch((i + .5) * big, foot, big * .74, wall_h * .36) for i in range(math.ceil(w / big)))
    rim = "".join(arch((i + .5) * big, foot, big * .82, wall_h * .40) for i in range(math.ceil(w / big)))
    lattice = "".join(f"M{i * big + big * .22:.1f} {y + wall_h * .095:.1f}h{big * .56:.1f}v{wall_h * .032:.1f}h{-big * .56:.1f}z" for i in range(math.ceil(w / big)))
    n = math.ceil(w / small)
    tents = "".join(f"M{(i + .5) * small - small * .47:.1f} {h - low + 2:.1f}v{-small * .14:.1f}l{small * .47:.1f} {-small * .24:.1f}l{small * .47:.1f} {small * .24:.1f}v{small * .14:.1f}z" for i in range(n))
    t = small / 5
    teeth = "".join(f"M{i * t:.1f} {h - low + 1:.1f}l{t * .5:.1f} {-t * .85:.1f}l{t * .5:.1f} {t * .85:.1f}z" for i in range(math.ceil(w / t)))
    doors = "".join(arch((i + .5) * small, h, small * .70, low * .72) for i in range(n))
    edge = "".join(arch((i + .5) * small, h, small * .84, low * .80) for i in range(n))
    beads = "".join(f'<circle cx="{i * small:.1f}" cy="{h - low * .80:.1f}" r="{small * .055:.1f}"/>' for i in range(1, n))
    lamps = "".join(f'<circle cx="{(i + .5) * big + dx * big:.1f}" cy="{foot - wall_h * dy:.1f}" r="{wall_h * .008:.1f}"/>' for i in range(math.ceil(w / big)) for dx, dy in ((-.2, .1), (-.08, .2), (.06, .16), (.2, .11), (0, .27)))
    flood = "".join(f'<ellipse cx="{(i + .5) * big * 2:.0f}" cy="{y + 4}" rx="{wall_h * .34:.0f}" ry="{wall_h * .2:.0f}" fill="url(#o)"/>' for i in range(math.ceil(w / big / 2)))
    return f'''<defs><linearGradient id="t" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#cfc9c4"/><stop offset="1" stop-color="#fff6e2"/></linearGradient>
        <linearGradient id="w" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e9dcc2"/><stop offset=".5" stop-color="#b9a88c"/><stop offset="1" stop-color="#8c7c67"/></linearGradient>
        <linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b98a45"/><stop offset="1" stop-color="#8a6230"/></linearGradient>
        <linearGradient id="i" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4b3a26"/><stop offset="1" stop-color="#d8ab62"/></linearGradient>
        <linearGradient id="j" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2c2a30"/><stop offset="1" stop-color="#6e6252"/></linearGradient>
        <radialGradient id="o"><stop offset="0" stop-color="#fff3d2" stop-opacity=".3"/><stop offset="1" stop-color="#fff0c8" stop-opacity="0"/></radialGradient></defs>
        {halo}<path d="{body}" fill="url(#t)"/><path d="{rails}" fill="#6f6250" opacity=".55"/>
        <path d="M0 {y}H{w}V{h}H0Z" fill="url(#w)"/><path d="M0 {y - wall_h * .035:.1f}H{w}M0 {y - wall_h * .017:.1f}H{w}" stroke="#d9ceb8" stroke-width="1.6"/><path d="M0 {y + wall_h * .165:.1f}H{w}" stroke="#7d6f5b" stroke-width="2.5" opacity=".7"/>
        <path d="{lattice}" fill="#75684f" opacity=".75"/><path d="{rim}" fill="#efe3ca" opacity=".55"/><path d="{upper}" fill="url(#j)"/><g fill="#fff4cf">{lamps}</g>{flood}
        <path d="{tents}" fill="#fbf4e6"/><path d="{teeth}M0 {h - low:.1f}H{w}V{h}H0Z" fill="url(#s)"/><path d="{edge}" fill="#dcb26a"/><path d="{doors}" fill="url(#i)"/><g fill="#e8d3a4" stroke="#6b4a22" stroke-width="1.5">{beads}</g>'''


def floor(w, h, cx, cy, squash=0.16, colors=("#efe6d6", "#b9b2b0", "#565a6c")):
    """White marble with rings around the Kaaba"""
    rings = "".join(f'<ellipse cx="{cx}" cy="{cy}" rx="{r}" ry="{r * squash:.0f}"/>' for r in range(380, 2600, 95))
    rays = "".join(f"M{cx + 380 * math.cos(a):.0f} {cy + 380 * squash * math.sin(a):.0f}L{cx + 2600 * math.cos(a):.0f} {cy + 2600 * squash * math.sin(a):.0f}" for a in (math.tau * i / 72 for i in range(72)))
    return (f'<defs><linearGradient id="f" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{colors[0]}"/><stop offset=".35" stop-color="{colors[1]}"/><stop offset="1" stop-color="{colors[2]}"/></linearGradient></defs>'
            f'<path d="M0 0H{w}V{h}H0Z" fill="url(#f)"/><g fill="none" stroke="#5a5260" stroke-width="2" opacity=".4">{rings}<path d="{rays}"/></g>')
