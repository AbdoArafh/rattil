"""Step 3: follow plan.yaml. Writes quran-only.mp3, words.json and ayahs.srt."""
import json
import math

import numpy as np
import yaml

from . import audio, model, quran
from .align import align
from .config import END_PAUSE, FADE_IN, FADE_OUT, FRAME, JOIN_PAUSE, MODEL, MODEL_REV, OUT_RATE, SPEECH
from .progress import report


def read_plan(folder):
    plan = yaml.safe_load((folder / "plan.yaml").read_text(encoding="utf-8"))
    src = folder / "original.mp3"
    if audio.sha256(src) != plan["original_sha256"]:
        raise SystemExit("plan.yaml was written for a different original.mp3")
    end = 0
    for k in plan["keep"]:
        if not end <= k["from"] < k["to"]:
            raise SystemExit("plan.yaml: keep ranges must be in order and not overlap")
        end = k["to"]
    return plan, src


def room_tone(db, after, length):
    """Start time of the first quiet stretch after a point, or the quietest one anywhere."""
    n = math.ceil(length / FRAME)
    peak = np.lib.stride_tricks.sliding_window_view(db, n).max(1)
    later = np.where(peak[int(after / FRAME):] < audio.quiet_level(db) - 5)[0]
    return (int(after / FRAME) + int(later[0]) if len(later) else int(peak.argmin())) * FRAME


def piece(x, a, b, fade_in, fade_out):
    y = x[round(a * OUT_RATE):round(b * OUT_RATE)].copy()
    n, m = int(fade_in * OUT_RATE), int(fade_out * OUT_RATE)
    y[:n] *= np.linspace(0, 1, n)
    y[-m:] *= np.linspace(1, 0, m)
    return y


def find_words(plan, prob):
    """Aligned words for each kept range, with the plan's corrections added."""
    out = []
    for k in plan["keep"]:
        words = quran.words(k["content"], plan.get("riwayah", "hafs"))
        report("words", len(out), len(plan["keep"]))
        if "ameen" in k:  # its place is known. The speech model does not hear it well, and would put it over the next words
            i, a, b = words.index(quran.AMEEN), k["ameen"]["from"], k["ameen"]["to"]
            found = align(prob, k["from"], a, words[:i]) + [{"index": i, "start": a, "end": b, "confidence": None}]
            found += [dict(f, index=f["index"] + i + 1) for f in align(prob, b, k["to"], words[i + 1:])]
        else:
            found = align(prob, k["from"], k["to"], words)
        for c in plan.get("corrections") or []:
            if not k["from"] <= c["from"] < k["to"]:
                continue
            s, a, n = map(int, c["insert"].split(":"))
            i = next((i for i, w in enumerate(words) if w[:3] == (s, a, n)), None)
            if i is None:
                raise SystemExit(f"correction {c['insert']} is not in this range's content")
            found = [f for f in found if not c["from"] <= f["start"] < c["to"]]  # it takes the place of a wrong label
            found.append({"index": i, "start": c["from"], "end": c["to"], "confidence": None})
        found.sort(key=lambda f: f["start"])
        out.append((words, found))
    report("words", 1)
    return out


def label(words, found, keep, offset, db, quiet):
    out, seen = [], -1
    for j, f in enumerate(found):
        s, a, n, text, _ = words[f["index"]]
        start = max(keep["from"], f["start"] - 2 * FRAME)
        limit = found[j + 1]["start"] - 2 * FRAME if j + 1 < len(found) else keep["to"]
        i = math.ceil(f["end"] / FRAME - 1e-6)
        while i * FRAME < limit and (db[i:i + 8] >= quiet).any():  # hold a long sound until it stops
            i += 1
        end = min(limit, max(f["end"], i * FRAME))
        out.append({"text": text, "type": "quran" if s else "ameen", "surah": s, "ayah": a, "word": n,
                    "start": round(start + offset, 2), "end": round(end + offset, 2),
                    "source_start": round(start, 2), "source_end": round(end, 2),
                    "confidence": f["confidence"], "repeat": f["index"] <= seen})
        seen = max(seen, f["index"])
    return out


def srt(words):
    def stamp(t):
        ms = round(t * 1000)
        return "%02d:%02d:%02d,%03d" % (ms // 3600000, ms // 60000 % 60, ms // 1000 % 60, ms % 1000)
    groups = []
    for w in words:
        if groups and (groups[-1][-1]["surah"], groups[-1][-1]["ayah"]) == (w["surah"], w["ayah"]):
            groups[-1].append(w)
        else:
            groups.append([w])
    return "\n".join("%d\n%s --> %s\n%s\n" % (
        i, stamp(g[0]["start"]), stamp(g[-1]["end"]),
        " ".join(w["text"] for w in g) + (f" ({g[0]['ayah']})" if (g[0]["ayah"] or 0) > 0 else "")) for i, g in enumerate(groups, 1))


def build(folder):
    plan, src = read_plan(folder)
    db = audio.loudness(audio.load(src))
    quiet = audio.quiet_level(db)
    aligned = find_words(plan, model.probabilities(src))
    x = audio.load(src, OUT_RATE).copy()
    parts, segments, words, at = [], [], [], 0
    for s in plan.get("soften") or []:  # a knock on the microphone, not the recitation
        a, b, ramp = round(s["from"] * OUT_RATE), round(s["to"] * OUT_RATE), 0.015 * OUT_RATE
        edge = np.minimum(1, np.minimum(np.arange(b - a), np.arange(b - a)[::-1]) / ramp)
        x[a:b] *= 10 ** (s["db"] * edge / 20)
    for i, (k, (known, found)) in enumerate(zip(plan["keep"], aligned)):
        last = i + 1 == len(plan["keep"])
        lap = k.get("crossfade", 0)  # joins straight onto the range before, over its echo, instead of after a pause
        lap_next = 0 if last else plan["keep"][i + 1].get("crossfade", 0)
        body = piece(x, k["from"], k["to"], lap or FADE_IN, lap_next or FADE_OUT)
        n = int(lap * OUT_RATE)
        if "echo" in k:  # a little of the room's own echo from another place, to make the join longer
            tail = piece(x, k["echo"]["from"], k["echo"]["to"], lap, lap)
            parts[-1][-n:] += tail[:n]
            parts.append(tail[n:])
            at += len(tail) - n
        offset = (at - n) / OUT_RATE - k["from"]
        if n:
            parts[-1][-n:] += body[:n]
            body = body[n:]
        parts.append(body)
        at += len(body)
        if not lap_next:
            pause = END_PAUSE if last else JOIN_PAUSE
            t = room_tone(db, k["to"], pause)
            parts.append(piece(x, t, t + pause, 0.05, 0.05))
            at += len(parts[-1])
        segments.append({"source_start": k["from"], "source_end": k["to"],
                         "start": round(k["from"] + offset, 2), "end": round(k["to"] + offset, 2)})
        words += label(known, found, k, offset, db, quiet)
    audio.save_mp3(folder / "quran-only.mp3", np.concatenate(parts))
    info = {"original_sha256": plan["original_sha256"], "riwayah": plan.get("riwayah", "hafs"), "model": f"{MODEL}@{MODEL_REV}" + (" small" if SPEECH == "small" else ""),
            "duration": round(at / OUT_RATE, 2), "segments": segments, "words": words}
    (folder / "words.json").write_text(json.dumps(info, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (folder / "ayahs.srt").write_text(srt(words), encoding="utf-8")
    print("built %d:%05.2f," % divmod(at / OUT_RATE, 60), len(words), "words")
