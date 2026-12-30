"""Step 5: make a video from a built recording, using video.yaml. Text comes from Python, the moving scene from the C++ engine."""
import importlib
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import yaml

from . import audio, lines, picture, riwayat, sound, text
from .config import CACHE, LABEL_FONT, QURAN_FONT, ROOT, VIDEO_CRF, VIDEO_FPS
from .progress import report

ENGINE = CACHE / "render"


def compile_engine():
    src = ROOT / "engine/render.cpp"
    if not ENGINE.exists() or ENGINE.stat().st_mtime < src.stat().st_mtime:
        CACHE.mkdir(exist_ok=True)
        subprocess.run([os.environ.get("CXX") or shutil.which("g++") or "c++", "-O3", "-std=c++17", "-pthread", "-ffp-contract=off", str(src), "-o", str(ENGINE)], check=True)


def layout(words):
    """[(text, is ayah number, left edge)] and total width, in em"""
    r = lines.runs(words)
    total = lines.line_width(words)
    x, out = total, []
    for t, n in r:
        x -= text.outline(t, "quran", n)[1]
        out.append((t, n, x))
        x -= lines.space(words[0])
    return out, total


def pages(chunks, rows):
    """For each line of text, its screen and its row there. A screen never mixes two surahs."""
    page, row = [], []
    for n, words in enumerate(chunks):
        new = n == 0 or row[-1] + 1 == rows or words[0]["surah"] != chunks[n - 1][0]["surah"]
        page.append(page[-1] + new if n else 0)
        row.append(0 if new else row[-1] + 1)
    return page, row


def compose(folder, tmp, template=None, font=None, labels=None):
    cfg = yaml.safe_load((folder / "video.yaml").read_text(encoding="utf-8"))
    info = json.loads((folder / "words.json").read_text(encoding="utf-8"))
    riwayah = info.get("riwayah", "hafs")
    lines.dress(info["words"], font or cfg.get("font", QURAN_FONT), riwayah)
    T = importlib.import_module(f"tilawat.templates.{template or cfg['template']}")
    T = getattr(T, "WIDE", T)
    text.use_labels(labels or cfg.get("labels") or getattr(T, "LABELS", LABEL_FONT))
    out = ["size %d %d %d" % (*T.SIZE, VIDEO_FPS)]

    def add(name, svg, w, h):
        path = tmp / f"{name}.rgba"
        path.write_bytes(text.raster(svg, w, h) if isinstance(svg, str) else picture.pixels(svg))
        out.append(f"image {name} {w} {h} {path}")

    ops = T.scene(add)

    def show(name, art, spans, op="show"):
        svg, w, h, x, y = art
        add(name, svg, w, h)
        for a, b in spans:
            ops.append(f"{op} {name} {x} {y} {a:.3f} {b:.3f} {T.FADE}")

    end = info["duration"]
    chunks, shown = lines.schedule(info, T.TEXT_WIDTH)
    page, row = pages(chunks, getattr(T, "ROWS", 1))
    screens = []
    for n, a, _ in shown:  # each screen stays until the next one is due
        k = None if n is None else page[n]
        if not screens or screens[-1][0] != k:
            screens.append((k, a))
    times = {}
    for i, (k, a) in enumerate(screens):
        nxt = screens[i + 1][1] if i + 1 < len(screens) else end
        if k is not None:
            times.setdefault(k, []).append((max(0, a - T.FADE), nxt - T.FADE / 2 if i + 1 < len(screens) else end))
    for n, words in enumerate(chunks):
        place = (row[n], page.count(page[n])) if hasattr(T, "ROWS") else ()
        show(f"line{n}", T.verse(*layout(words), *place), times[page[n]], getattr(T, "COMES", "show"))
    for i, (s, a, b) in enumerate(lines.spans(info, lambda s, a: s)):
        show(f"surah{i}", T.surah(lines.surah_title(s)), [(max(0, a - 1), end + 1 if b >= info["words"][-1]["end"] else b - 1)])
    last = info["words"][-1]["end"]
    for i, (k, a, b) in enumerate(lines.spans(info, lambda s, a: None if s == 1 else lines.juz_title(s, a, riwayah))):
        if k:
            show(f"juz{i}", T.juz(k), [(max(0, a - 1), end + 1 if b >= last else b - 1)])
    for name, art in (("riwayah", T.riwayah(riwayat.TITLES[riwayah])), ("credit", T.credit(cfg["reciter"]) if cfg.get("reciter") else None)):
        if art:
            svg, w, h, x, y = art
            add(name, svg, w, h)
            ops.append(f"layer {name} {x} {y} 1 0 1 0")
    path = tmp / "scene.txt"
    path.write_text("\n".join(out + ops) + "\n", encoding="utf-8")
    return path, T, end


def encode(scene, size, fps, first, count, out, args):
    engine = subprocess.Popen([str(ENGINE), str(scene), str(first), str(count)], stdout=subprocess.PIPE)
    coder = subprocess.Popen([audio.FFMPEG, "-v", "error", "-nostats", "-progress", "pipe:1", "-y", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-s", "%dx%d" % size, "-r", str(fps),
                    "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-i", "-", *args,
                    "-map_metadata", "-1", "-fflags", "+bitexact", str(out)], stdin=engine.stdout, stdout=subprocess.PIPE, text=True)
    engine.stdout.close()
    for line in coder.stdout:
        if line.startswith("frame=") and count > 1:
            report("render", int(line[6:]), count)
    if coder.wait() or engine.wait():
        raise SystemExit("the video engine failed")
    print("wrote", out)


def with_sound(path, *cut, crf=VIDEO_CRF, keyframes=None, sound="192k"):
    video = ["-preset", "medium", "-g", str(keyframes)] if keyframes else ["-preset", "faster"]
    return [*cut, "-i", str(path), "-map", "0:v", "-map", "1:a", "-c:v", "libx264", *video, "-crf", str(crf),
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", sound, "-movflags", "+faststart"]


def chosen(folder, kind=None):
    """The sound to use in the videos of a recording: `sound` in video.yaml, or the original"""
    cfg = yaml.safe_load((folder / "video.yaml").read_text(encoding="utf-8")) if (folder / "video.yaml").exists() else {}
    return sound.cleaned(folder / "quran-only.mp3", kind or cfg.get("sound", "original"))


def render(folder, start=0.0, stop=None, still=None, template=None, crf=None, font=None, labels=None, kind=None):
    compile_engine()
    out = folder / "videos"
    out.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as t:
        scene, T, end = compose(folder, Path(t), template, font, labels)
        tag = "".join(f"-{x}" for x in (template, font, labels) if x) + (f"-crf{crf}" if crf is not None else "")
        stop = min(stop or end, end)
        if still is not None:
            encode(scene, T.SIZE, VIDEO_FPS, round(still * VIDEO_FPS), 1, out / f"still{tag}-{still:g}.png", ["-frames:v", "1"])
            return
        name = f"full{tag}.mp4" if start == 0 and stop == end else f"sample{tag}-{start:g}-{stop:g}.mp4"
        args = with_sound(chosen(folder, kind), "-ss", str(start), "-t", str(stop - start), crf=getattr(T, "CRF", VIDEO_CRF) if crf is None else crf,
                          keyframes=getattr(T, "KEYFRAMES", None), sound=getattr(T, "SOUND", "192k"))
        encode(scene, T.SIZE, VIDEO_FPS, round(start * VIDEO_FPS), round((stop - start) * VIDEO_FPS), out / name, args)
