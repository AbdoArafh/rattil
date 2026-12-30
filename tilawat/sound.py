"""Cleaning the sound of a finished recitation: the wind, the hum and some of the echo of the room.

SOUNDS lists the choices. The timing never changes, so words.json stays right for all of them.
"""
import multiprocessing
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import wave
from concurrent.futures import ProcessPoolExecutor, wait
from pathlib import Path

import numpy as np

from . import audio
from .config import CACHE, DEEP_FILTER, MODELS, OUT_RATE, WORKERS
from .progress import report

SOUNDS = {"original": None, "clean": 12, "strong": 18}  # name: how many dB of noise may be taken away
RATE = 48000  # what DeepFilterNet works at
VERSION = 1  # change when the cleaning changes, so that old results are not used
BLOCK, OVERLAP = 60 * RATE, 2 * RATE
_done = None  # how much the worker processes have done, for the progress


def spectra(x, n=2048, hop=512):
    w = np.sqrt(np.hanning(n + 1)[:-1])
    x = np.pad(x, (n, n + hop))
    count = (len(x) - n) // hop + 1
    return np.fft.rfft(np.lib.stride_tricks.sliding_window_view(x, n)[::hop][:count] * w, axis=1)


def signal(spec, length, n=2048, hop=512):
    w = np.sqrt(np.hanning(n + 1)[:-1])
    frames = np.fft.irfft(spec, n, axis=1) * w
    out = np.zeros(len(frames) * hop + n)
    weight = np.zeros_like(out)
    for i, f in enumerate(frames):
        out[i * hop:i * hop + n] += f
        weight[i * hop:i * hop + n] += w * w
    return (out / np.maximum(weight, 1e-3))[n:n + length]


def _share(counter):
    global _done
    _done = counter


def dry(x, taps=24, delay=3, rounds=3):
    """Take away the late echo: the part of each frequency that the sound before it predicts (weighted prediction error)"""
    y = spectra(x).T
    out = y.copy()
    frames = y.shape[1]
    for b in range(y.shape[0]):
        if _done and b % 25 == 0:
            with _done.get_lock():
                _done.value += 25
        past = np.zeros((taps, frames), complex)
        for t in range(taps):
            past[t, delay + t:] = y[b, :frames - delay - t]
        for _ in range(rounds):
            power = np.convolve(abs(out[b]) ** 2, np.ones(3) / 3, "same")
            power = np.maximum(power, 1e-4 * power.max() + 1e-12)
            r = (past / power) @ past.conj().T
            v = (past / power) @ y[b].conj()
            g = np.linalg.solve(r + 1e-6 * np.trace(r).real / taps * np.eye(taps), v)
            out[b] = y[b] - g.conj() @ past
    return signal(out.T, len(x))


def sample(folder, seconds=20):
    """A short part of the recitation in every sound, to compare: cache/<...>.mp3 for each name"""
    path = folder / "quran-only.mp3"
    out = {k: CACHE / f"{audio.sha256(path)[:16]}-sample-{k}-{VERSION}.mp3" for k in SOUNDS}
    if all(p.exists() for p in out.values()):
        return out
    CACHE.mkdir(exist_ok=True)
    long = len(audio.load(path)) / 16000
    at = min(long * 0.6, max(0, long - seconds))
    subprocess.run([audio.FFMPEG, "-v", "error", "-y", "-ss", str(at), "-t", str(seconds), "-i", str(path), "-b:a", "192k", str(out["original"])], check=True)
    for k in SOUNDS:
        if SOUNDS[k]:
            shutil.copyfile(cleaned(out["original"], k), out[k])
    return out


def loud(path):
    r = subprocess.run([audio.FFMPEG, "-i", str(path), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True)
    return float(re.findall(r"I:\s+(\S+) LUFS", r.stderr)[-1])


def tool():
    name = DEEP_FILTER.get((sys.platform, platform.machine()))
    if not name or not (MODELS / name).exists():
        raise SystemExit("the noise remover is not installed: run ./setup.sh, or choose the original sound")
    (MODELS / name).chmod(0o755)
    return MODELS / name


def cleaned(path, kind):
    """The file to use as the sound: path itself, or a cleaned copy in the cache"""
    if kind not in SOUNDS:
        raise SystemExit(f"no sound called {kind}; there are: {', '.join(SOUNDS)}")
    if not SOUNDS[kind]:
        return path
    out = CACHE / f"{audio.sha256(path)[:16]}-{kind}-{VERSION}.mp3"
    if out.exists():
        return out
    CACHE.mkdir(exist_ok=True)
    filter_ = tool()
    p = subprocess.run([audio.FFMPEG, "-v", "error", "-i", str(path), "-af", "volume=0.8,highpass=f=95:poles=2,highpass=f=95:poles=2",
                        "-ac", "1", "-ar", str(RATE), "-f", "f32le", "-"], capture_output=True, check=True)
    x = np.frombuffer(p.stdout, "<f4").astype(float)
    starts = list(range(0, len(x), BLOCK))
    y, counter = np.zeros(len(x)), multiprocessing.Value("i", 0)
    with tempfile.TemporaryDirectory() as t, ProcessPoolExecutor(WORKERS, initializer=_share, initargs=(counter,)) as pool:
        blocks = [pool.submit(dry, x[max(0, s - OVERLAP):s + BLOCK + OVERLAP]) for s in starts]
        while wait(blocks, timeout=0.5).not_done:
            report("echo", counter.value, len(starts) * 1025)
        report("echo", 1)
        for s, z in zip(starts, (b.result() for b in blocks)):
            a, w = max(0, s - OVERLAP), np.ones(len(z))
            if s:
                w[:2 * OVERLAP] = np.linspace(0, 1, 2 * OVERLAP)[:len(z)]
            if s + BLOCK < len(x):
                k = len(z) - (min(len(x), s + BLOCK + OVERLAP) - (s + BLOCK - OVERLAP))
                w[k:] = np.linspace(1, 0, 2 * OVERLAP)[:len(z) - k]
            y[a:a + len(z)] += z * w
        t = Path(t)
        with wave.open(str(t / "in.wav"), "wb") as f:
            f.setparams((1, 2, RATE, 0, "NONE", ""))
            f.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())
        report("noise", 0)
        subprocess.run([str(filter_), "-D", "-a", str(SOUNDS[kind]), "-o", str(t / "out"), str(t / "in.wav")], check=True, capture_output=True)
        report("noise", 0.8)
        subprocess.run([audio.FFMPEG, "-v", "error", "-y", "-i", str(t / "out/in.wav"), "-af", "equalizer=f=3500:t=o:w=2:g=3", str(t / "bright.wav")], check=True)
        gain = loud(path) - loud(t / "bright.wav")
        part = out.with_suffix(".part.mp3")
        subprocess.run([audio.FFMPEG, "-v", "error", "-y", "-i", str(t / "bright.wav"), "-af", f"volume={gain}dB,alimiter=limit=0.9:level=0",
                        "-ar", str(OUT_RATE), "-ac", "1", "-b:a", "192k", str(part)], check=True)
        part.replace(out)
        report("noise", 1)
    return out
