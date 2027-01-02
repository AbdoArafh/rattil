"""Make a short vertical video from whole ayahs, with each word highlighted as it is recited."""
import importlib
import json
import re
import tempfile
import wave
from pathlib import Path

import numpy as np
import yaml

from . import audio, lines, picture, riwayat, text
from .config import FRAME, LABEL_FONT, OUT_RATE, QURAN_FONT
from .render import chosen, compile_engine, encode, with_sound

LEAD, TAIL = 0.6, 1.4  # seconds of picture before the first word and after the last


def once(said, at):
    """One whole recitation of an ayah that the reciter started again or repeated: the last, or the one right after the Basmala"""
    takes = []
    for i in at:
        if not takes or i != takes[-1][-1] + 1 or said[i]["word"] == 1:
            takes.append([])
        takes[-1].append(i)
    every = {said[i]["word"] for i in at}
    whole = [t for t in takes if {said[i]["word"] for i in t} == every]
    opened = [t for t in whole if t[0] and said[t[0] - 1]["type"] == "quran" and said[t[0] - 1]["ayah"] < 1]
    return (opened or whole or [at])[-1]


def pick(info, ayahs):
    """The words of whole ayahs. Only ayah numbers are accepted, so a short can never start or end inside one."""
    m = re.fullmatch(r"(\d+):(\d+)(?:-(\d+))?", str(ayahs))
    if not m:
        raise SystemExit('ayahs must look like "12:86-87" or "12:101", in quotes')
    s, a, b = int(m[1]), int(m[2]), int(m[3] or m[2])
    all_words = info["words"]
    at = [i for i, w in enumerate(all_words) if w["surah"] == s and a <= w["ayah"] <= b]
    if {all_words[i]["ayah"] for i in at} != set(range(a, b + 1)):
        raise SystemExit(f"{ayahs} is not all in this recording")
    if a == b:
        at = once(all_words, at)
    while a == 1 and at[0] and all_words[at[0] - 1]["surah"] == s and all_words[at[0] - 1]["ayah"] < 1:  # with the Basmala and isti'adha before the surah
        at.insert(0, at[0] - 1)
    words = all_words[at[0]:at[-1] + 1]
    if len(words) != len(at):
        raise SystemExit(f"{ayahs} was not recited in one go")
    before = all_words[at[0] - 1]["end"] if at[0] else 0.0
    after = all_words[at[-1] + 1]["start"] if at[-1] + 1 < len(all_words) else info["duration"]
    if a == b:  # what was a repeat in the recording may be the only time here
        seen, out = (-2, 0), []
        for w in words:
            out.append(dict(w, repeat=(w["ayah"], w["word"]) <= seen))
            seen = max(seen, (w["ayah"], w["word"]))
        words = out
    return (s, a, b), words, before, after


def quietest(db, a, b):
    i = min(max(0, round(a / FRAME)), len(db) - 1)  # the ayahs can be the very first or last sound of the recording
    j = max(round(b / FRAME), i + 1)
    return (i + int(db[i:j].argmin())) * FRAME


def wrap(widths, most, space):
    """Split a page into the fewest lines, as even as possible"""
    best = [(0, 0.0, 0)]
    for j in range(1, len(widths) + 1):
        o = []
        for i in range(j):
            w = sum(widths[i:j]) + space * (j - i - 1)
            if w <= most or j - i == 1:
                o.append((best[i][0] + 1, best[i][1] + (most - w) ** 2, i))
        best.append(min(o))
    out, j = [], len(widths)
    while j:
        out.append((best[j][2], j))
        j = best[j][2]
    return out[::-1]


def load_template(name):
    folder = Path(__file__).parent / "templates"
    names = sorted(p.stem for p in folder.glob("*.py") if "LOOK = " in p.read_text(encoding="utf-8"))
    if name not in names:
        raise SystemExit(f"no vertical template called {name}; there are: {', '.join(names)}")
    return importlib.import_module(f"tilawat.templates.{name}")


def short(path, still=None, template=None, font=None, labels=None, kind=None):
    folder = path.parent.parent
    cfg = yaml.safe_load(path.read_text(encoding="utf-8"))
    info = json.loads((folder / "words.json").read_text(encoding="utf-8"))
    T = load_template(template or cfg["template"])
    look = T.LOOK
    name = path.stem + "".join(f"-{x}" for x in (template, font, labels) if x)
    riwayah = info.get("riwayah", "hafs")
    lines.dress(info["words"], font or cfg.get("font", QURAN_FONT), riwayah)
    text.use_labels(labels or cfg.get("labels") or getattr(T, "LABELS", LABEL_FONT))
    ref, words, before, after = pick(info, cfg["ayahs"])
    first, last = words[0]["start"], words[-1]["end"]

    # Cut the sound at the quietest moments around the ayahs, away from the words next to them.
    x = audio.load(folder / "quran-only.mp3" if still is not None else chosen(folder, kind), OUT_RATE)
    db = audio.loudness(audio.load(folder / "quran-only.mp3"))
    a = quietest(db, max(before - 0.1, first - 0.5), first + 0.04)
    b = quietest(db, last - 0.1, min(after, last + 0.6))
    shift = LEAD - a
    end = b + shift + TAIL
    body = x[round(a * OUT_RATE):round(b * OUT_RATE)].copy()
    n, m = int(0.03 * OUT_RATE), int(0.15 * OUT_RATE)
    body[:n] *= np.linspace(0, 1, n)
    body[-m:] *= np.linspace(1, 0, m)
    sound = np.concatenate([np.zeros(round(LEAD * OUT_RATE)), body, np.zeros(round(TAIL * OUT_RATE))])

    clip = {"duration": end, "words": [dict(w, start=w["start"] + shift, end=w["end"] + shift) for w in words]}
    clip["words"][0]["start"] = max(clip["words"][0]["start"], LEAD)
    pages, shown = lines.schedule(clip, look.line_width, cfg.get("phrases") or {})
    for p, s, _ in shown:
        print("%5.1f" % s, " ".join(f"{w['text']}[{w['word']}]" for w in pages[p]))
    compile_engine()
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        head = ["size %d %d %d" % (*look.size, look.fps)]

        def add(name, svg, w, h):
            (tmp / f"{name}.rgba").write_bytes(text.raster(svg, w, h) if isinstance(svg, str) else picture.pixels(svg))
            head.append(f"image {name} {w} {h} {tmp / name}.rgba")

        ops = T.scene(add, end)
        for label, art in look.labels(ref, cfg.get("reciter"), riwayat.TITLES[riwayah]):
            svg, w, h, x0, y0 = art
            add(label, svg, w, h)
            ops.append(f"layer {label} {x0} {y0} 1 0 1 0")
        visits = []  # (page, from, until)
        for i, (p, s, _) in enumerate(shown):
            stop = shown[i + 1][1] - look.fade / 2 if i + 1 < len(shown) else end + 1
            visits.append((p, max(0, s - look.fade), stop))
        for p, page in enumerate(pages):
            sizes = [lines.word_width(w) for w in page]
            space = lines.space(page[0])
            rows = wrap(sizes, look.line_width, space)
            if len(rows) > look.max_lines:
                raise SystemExit(f"a screen needs {len(rows)} lines; add a phrase break in ayah {page[0]['ayah']}")
            k = 0
            for r, (i, j) in enumerate(rows):
                x_em = (sum(sizes[i:j]) + space * (j - i - 1)) / 2
                for q in range(i, j):
                    w = page[q]
                    x_em -= sizes[q]
                    parts = [(w["shape"], False, sizes[q] - text.outline(w["shape"])[1])]
                    if w["last"] and w["mark"]:
                        parts.append((w["mark"], True, 0.0))
                    for kind in ("waiting", "said", "now"):
                        svg, iw, ih, ix, iy = look.word(parts, sizes[q], x_em, r - (len(rows) - 1) / 2, kind)
                        img = f"p{p}w{k}{kind}"
                        add(img, svg, iw, ih)
                        for v, s, e in visits:
                            if v != p:
                                continue
                            times = [c for c in clip["words"] if (c["surah"], c["ayah"], c["word"]) == (w["surah"], w["ayah"], w["word"]) and s <= c["start"] < e]
                            if kind == "waiting":
                                ops.append(f"show {img} {ix} {iy} {s:.3f} {e:.3f} {look.fade}")
                            for c in times:
                                # a word stays "said" until the page ends or the reciter goes back before it
                                back = [d["start"] for d in clip["words"] if c["start"] < d["start"] < e and (d["surah"], d["ayah"], d["word"]) <= (w["surah"], w["ayah"], w["word"])]
                                stop = min(back + [e])
                                if kind == "said":
                                    ops.append(f"show {img} {ix} {iy} {c['start'] - 0.06:.3f} {stop:.3f} {min(look.fade, 0.18)}")
                                if kind == "now":
                                    ops.append(f"show {img} {ix} {iy} {c['start'] - 0.06:.3f} {min(c['end'] + 0.12, stop):.3f} 0.14")
                    x_em -= space
                    k += 1
        ops.append(f"fade 0.5 {end - 0.9:.3f} {end:.3f}")
        scene = tmp / "scene.txt"
        scene.write_text("\n".join(head + ops) + "\n", encoding="utf-8")
        out = folder / "videos"
        out.mkdir(exist_ok=True)
        if still is not None:
            encode(scene, look.size, look.fps, round(still * look.fps), 1, out / f"{name}-{still:g}.png", ["-frames:v", "1"])
            return
        with wave.open(str(tmp / "sound.wav"), "wb") as f:
            f.setparams((1, 2, OUT_RATE, 0, "NONE", ""))
            f.writeframes((np.clip(sound, -1, 1) * 32767).astype("<i2").tobytes())
        encode(scene, look.size, look.fps, 0, round(end * look.fps), out / f"{name}.mp4", with_sound(tmp / "sound.wav"))
        print(f"{end:.1f} seconds, starting with {words[0]['text']} ({ref[0]}:{ref[1]}) and ending with {words[-1]['text']} ({ref[0]}:{ref[2]})")
