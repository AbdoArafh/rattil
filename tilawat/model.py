"""Letter probabilities for a whole recording, 50 per second, cached by audio and model."""
import hashlib
import http.client
import json
import os
import sys
import time
import urllib.request
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from . import audio, small
from .config import CACHE, CHUNK_MAX, CHUNK_MIN, FILES, HOP, MODELS, MODEL_REV, SMALL_PARTS, SMALL_SIZE, SPEECH, WORKERS
from .progress import report, track

_model = None


class Download:
    """A file on the internet that is read like an open one. Goes on from the same place when the connection drops."""

    def __init__(self, url, before=0, whole=0):
        """For one part of a bigger file, `before` is what the parts before it hold, and `whole` is the size of all"""
        self.url, self.done, self.size, self.sha, self.answer = url, 0, 0, hashlib.sha256(), None
        self.before, self.whole, self.began = before, whole, time.monotonic()

    def some(self, most):
        for wait in (1, 3, 10, 30, None):
            try:
                if self.answer is None:
                    ask = urllib.request.Request(self.url, headers={"Range": f"bytes={self.done}-"} if self.done else {})
                    self.answer = urllib.request.urlopen(ask, timeout=60)
                    if self.done and self.answer.status != 206:
                        raise SystemExit("the download stopped and cannot go on from there: run this again")
                    self.size = self.size or int(self.answer.headers.get("Content-Length") or 0)
                block = self.answer.read(most)
                if block or self.done >= self.size:
                    break
            except (OSError, http.client.HTTPException) as e:
                if wait is None or getattr(e, "code", 500) < 500:
                    raise
            self.answer = None
            time.sleep(wait or 0)
        self.done += len(block)
        self.sha.update(block)
        if (whole := self.whole or self.size) > 2e6:
            done, speed = self.before + self.done, self.done / max(0.1, time.monotonic() - self.began)
            left = (whole - done) / max(1, speed)
            report("download", done, whole, f"{done / 1e6:.0f} of {whole / 1e6:.0f} MB, {speed / 1e6:.1f} MB/s, {left // 60:.0f}:{left % 60:02.0f} left")
        return block

    def read(self, n):
        out = bytearray()
        while len(out) < n:
            block = self.some(min(n - len(out), 1 << 20))
            if not block:
                raise SystemExit("the download ended too early: run this again")
            out += block
        return bytes(out)

    def check(self, digest):
        if self.sha.hexdigest() != digest:
            raise SystemExit(f"{self.url}: checksum mismatch")


def fetch(speech=True):
    MODELS.mkdir(exist_ok=True)
    unused = {small.NAME, "model.safetensors"} - ({small.NAME if SPEECH == "small" else "model.safetensors"} if speech else set())
    for name, (url, digest) in FILES.items():
        path = MODELS / name
        if name in unused or path.exists() and audio.sha256(path) == digest:
            continue
        print("downloading", name, flush=True)
        part = path.with_name(name + ".part")
        for urls in ([url], SMALL_PARTS) if name == small.NAME else ([url],):
            try:
                with open(part, "wb") as f:
                    for u in urls:
                        source = Download(u, f.tell(), SMALL_SIZE if len(urls) > 1 else 0)
                        while block := source.some(1 << 20):
                            f.write(block)
                break
            except OSError as e:
                error = e
        else:
            part.unlink(missing_ok=True)
            print(f"{name} could not be downloaded: {error}", file=sys.stderr)
            raise SystemExit(3 if name == small.NAME else 1)  # 3: setup.sh then makes it from the original
        if audio.sha256(part) != digest:
            part.unlink()
            raise SystemExit(f"{name}: checksum mismatch. Run this again")
        part.replace(path)


def make_small():
    """For the release only. The 1.26 GB of the original are read from the internet without touching the disk."""
    MODELS.mkdir(exist_ok=True)
    url, digest = FILES["model.safetensors"]
    source = Download(url)
    small.make(source, lambda: source.check(digest))
    if audio.sha256(MODELS / small.NAME) != FILES[small.NAME][1]:
        raise SystemExit("this is not the file in config.py: if that is intended, change NAME in small.py, and the address and sha256 in config.py")


def vocab():
    return json.loads((MODELS / "vocab.json").read_text(encoding="utf-8"))


def chunks(db):
    """Split at pauses where possible, so words are not cut in half."""
    quiet = audio.quiet_level(db)
    db = np.convolve(db, np.ones(5) / 5, "same")
    lo, hi = CHUNK_MIN * 50, CHUNK_MAX * 50
    cuts = [0]
    while len(db) - cuts[-1] > hi:
        start = cuts[-1] + lo
        window = db[start:cuts[-1] + hi]
        silent = np.where(window < quiet)[0]
        if len(silent):
            a = b = start + int(silent[0])
            while b < len(db) and db[b] < quiet:
                b += 1
            b = min(b, cuts[-1] + hi)
            cuts.append((a + b) // 2)
        else:
            cuts.append(start + int(window.argmin()))
    cuts.append(len(db))
    return [(a, b) for a, b in zip(cuts, cuts[1:]) if (db[a:b] >= quiet).any()]


def _init():
    global _model
    if SPEECH == "small":
        import onnxruntime
        options = onnxruntime.SessionOptions()
        options.intra_op_num_threads = 1
        _model = onnxruntime.InferenceSession(MODELS / small.NAME, options, providers=["CPUExecutionProvider"])
        return
    os.environ["HF_HUB_OFFLINE"] = "1"
    import torch
    from transformers import Wav2Vec2ForCTC
    torch.set_num_threads(1)
    _model = Wav2Vec2ForCTC.from_pretrained(MODELS).eval()


def _infer(x):
    x = (x - x.mean()) / (x.std() + 1e-7)
    if SPEECH == "small":
        y = _model.run(None, {"x": x[None]})[0][0]
        return y - np.logaddexp.reduce(y, 1, keepdims=True)
    import torch
    with torch.inference_mode():
        return _model(torch.from_numpy(x.copy())[None]).logits[0].log_softmax(-1).numpy()


def probabilities(path):
    kind = small.NAME.removesuffix(".onnx") if SPEECH == "small" else MODEL_REV[:8]
    key = CACHE / f"{audio.sha256(path)[:16]}-{kind}-{CHUNK_MIN}-{CHUNK_MAX}.npy"
    if key.exists():
        return np.load(key)
    x = audio.load(path)
    db = audio.loudness(x)
    out = np.full((len(db), len(vocab())), -12.0, np.float32)
    out[:, 0] = 0  # blank
    parts = chunks(db)
    with ProcessPoolExecutor(WORKERS, initializer=_init) as pool:
        res = pool.map(_infer, [x[a * HOP:b * HOP + 80] for a, b in parts])
        for (a, b), r in zip(parts, track("listen", res, len(parts))):
            r = r[:b - a]
            out[a:a + len(r)] = r
    CACHE.mkdir(exist_ok=True)
    np.save(key, out)
    return out


def decode(prob):
    """Best-guess letters: [(frame, character)]"""
    names = {i: c for c, i in vocab().items()}
    best = prob.argmax(1)
    return [(t, " " if names[c] == "|" else names[c]) for t, c in enumerate(best) if c > 3 and (t == 0 or best[t - 1] != c)]
