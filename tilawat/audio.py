import hashlib
import os
import shutil
import subprocess

import numpy as np

from .config import HOP, OUT_RATE, BITRATE, QUIET_ABOVE_FLOOR, RATE


def find_ffmpeg():
    """FFMPEG=..., else the one from pip if it is installed (setup.sh does that only when the computer has no good one), else the computer's"""
    if os.environ.get("FFMPEG"):
        return os.environ["FFMPEG"]
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        return shutil.which("ffmpeg") or "ffmpeg"


FFMPEG = find_ffmpeg()


def load(path, rate=RATE):
    p = subprocess.run([FFMPEG, "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(rate), "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.float32)


def save_mp3(path, x):
    subprocess.run([FFMPEG, "-v", "error", "-y", "-f", "f32le", "-ar", str(OUT_RATE), "-ac", "1", "-i", "-",
                    "-map_metadata", "-1", "-fflags", "+bitexact", "-flags:a", "+bitexact", "-b:a", BITRATE, str(path)],
                   input=x.astype(np.float32).tobytes(), check=True)


def loudness(x):
    """dB per model frame"""
    n = len(x) // HOP
    return 20 * np.log10(np.sqrt((x[:n * HOP].reshape(n, HOP) ** 2).mean(1)) + 1e-6)


def quiet_level(db):
    real = db[db > -80]  # ignore digital silence
    if not len(real):
        return -80.0
    return float(np.percentile(real, 5)) + QUIET_ABOVE_FLOOR


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()
