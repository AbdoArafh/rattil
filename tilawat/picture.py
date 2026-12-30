"""Photos and painted backgrounds for templates, as arrays of height x width x 3 (or 4 with alpha), from 0 to 1.

The photos are all public domain or CC0. data/photos/sources.json says where each one came from.
"""
import numpy as np
from PIL import Image

from . import text
from .config import ROOT

PHOTOS = ROOT / "tilawat/data/photos"
W, H = 1920, 1080


def pixels(a):
    """Premultiplied RGBA bytes, for the engine. A height x width array is a mask."""
    if a.ndim == 2:
        a = np.repeat(a[..., None], 4, 2)
        a = np.dstack([np.ones_like(a[..., :3]), a[..., 3]])
    alpha = a[..., 3:] if a.shape[2] == 4 else np.ones((*a.shape[:2], 1), a.dtype)
    a = np.clip(a, 0, 1)
    return (np.concatenate([a[..., :3] * alpha, alpha], 2) * 255 + 0.5).clip(0, 255).astype(np.uint8).tobytes()


def photo(name, w=W, h=H, x=0.5, y=0.5, zoom=1.0, flip=False):
    """A photo that fills w x h. x and y say which part to keep, from 0 to 1."""
    im = Image.open(PHOTOS / f"{name}.jpg").convert("RGB")
    if flip:
        im = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    k = max(w / im.width, h / im.height) * zoom
    cw, ch = w / k, h / k
    left, top = max(0, im.width - cw) * x, max(0, im.height - ch) * y
    return np.asarray(im.resize((w, h), Image.Resampling.LANCZOS, (left, top, min(im.width, left + cw), min(im.height, top + ch))), np.float32) / 255


def light(a):
    if a.ndim == 2 or a.shape[2] == 1:
        return a.reshape(a.shape[:2])
    return a[..., :3] @ np.array([0.2126, 0.7152, 0.0722], np.float32)


def colour(c):
    return np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)


def tone(a, *stops, keep=0.0):
    """Repaint by brightness: stops are (brightness, "#colour"). keep is how much of the photo's own colour stays."""
    l, at = light(a), [s[0] for s in stops]
    out = np.stack([np.interp(l, at, [colour(s[1])[k] for s in stops]) for k in range(3)], 2).astype(np.float32)
    return out * (1 - keep) + a[..., :3] * keep if keep else out


def levels(a, black=0.0, white=1.0, gamma=1.0):
    return np.clip((a - black) / (white - black), 0, 1) ** gamma


def step(a, lo, hi):
    u = np.clip((a - lo) / (hi - lo), 0, 1)
    return u * u * (3 - 2 * u)


def blur(a, r):
    """Works on masks and pictures"""
    one = a.ndim == 2
    im = [Image.fromarray((np.clip(c, 0, 1) * 65535).astype(np.uint16).astype(np.float32), "F") for c in ([a] if one else np.moveaxis(a, 2, 0))]
    out = []
    for c in im:  # blur a small copy: wide blurs have no fine detail
        k = max(1, int(r // 4))
        s = c.resize((max(1, c.width // k), max(1, c.height // k)), Image.Resampling.BOX)
        g = np.asarray(s)
        n = int(3 * r / k) + 1
        kern = np.exp(-0.5 * (np.arange(-n, n + 1) * k / r) ** 2)
        kern /= kern.sum()
        for axis in (0, 1):
            pad = [(n, n) if i == axis else (0, 0) for i in (0, 1)]
            g = np.apply_along_axis(lambda v: np.convolve(v, kern, "valid"), axis, np.pad(g, pad, "edge"))
        out.append(np.asarray(Image.fromarray(g.astype(np.float32), "F").resize(c.size, Image.Resampling.BICUBIC)) / 65535)
    return out[0] if one else np.stack(out, 2)


def mix(a, b, m):
    """b over a where the mask m is 1"""
    return a * (1 - m[..., None]) + b * m[..., None] if np.ndim(m) == 2 else a * (1 - m) + b * m


def screen(a, b):
    return 1 - (1 - a) * (1 - np.clip(b, 0, 1))


def svg(body, w=W, h=H):
    """An SVG drawing as height x width x 4, with colours already multiplied by alpha"""
    return np.frombuffer(text.raster(body, w, h), np.uint8).reshape(h, w, 4).astype(np.float32) / 255


def shape(body, w=W, h=H):
    """The mask of an SVG drawing"""
    return svg(body, w, h)[..., 3]


def draw(a, body, opacity=1.0):
    """An SVG drawing over a picture"""
    s = svg(body, a.shape[1], a.shape[0]) * opacity
    return a * (1 - s[..., 3:]) + s[..., :3]


def grid(w=W, h=H):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    return x, y


def vignette(a, amount=0.5, reach=0.75):
    x, y = grid(a.shape[1], a.shape[0])
    d = np.hypot((x / a.shape[1] - .5) * 1.25, y / a.shape[0] - .5)
    return a * (1 - amount * step(d, reach * .45, reach * 1.1))[..., None]


def noise(seed, w=W, h=H, cells=4, octaves=6, stretch=1.0, fall=0.55):
    """Smooth clouds of brightness around 0.5"""
    rng = np.random.default_rng(seed)
    out, amp, total = np.zeros((h, w), np.float32), 1.0, 0.0
    for _ in range(octaves):
        g = Image.fromarray(rng.random((max(2, round(cells * h / w * stretch)) + 3, cells + 3), np.float32), "F")
        out += amp * np.asarray(g.resize((w, h), Image.Resampling.BICUBIC, (1, 1, g.width - 1, g.height - 1)))
        total, amp, cells = total + amp, amp * fall, cells * 2
    return out / total


def endless(a, overlap=500):
    """A layer that can repeat sideways: its right end fades into its left end"""
    u = step(np.arange(overlap, dtype=np.float32), 0, overlap - 1)
    u = u.reshape(1, -1, *([1] * (a.ndim - 2)))
    out = a[:, :-overlap].copy()
    out[:, :overlap] = a[:, :overlap] * u + a[:, -overlap:] * (1 - u)
    return out


def clouds(name, w=2900, h=H, lo=0.3, hi=0.95, tint="#ffffff", fade=(0.0, 0.75), **crop):
    """An endless layer of clouds from a photo of the sky: bright parts show and dark parts are clear"""
    a = step(light(photo(name, w, h, **crop)), lo, hi)
    y = np.arange(h, dtype=np.float32)[:, None] / h
    a = endless(a * (1 - step(y, fade[0] + (fade[1] - fade[0]) * .4, fade[1])))
    return np.dstack([np.broadcast_to(colour(tint), (*a.shape, 3)), a])


def film(a, seed=1, amount=0.02):
    """A little grain, so that smooth areas do not look painted"""
    return a + np.random.default_rng(seed).normal(0, amount, a.shape[:2])[..., None].astype(np.float32)
