"""Step 4: check the built files. Errors fail the run, warnings are for someone to look at."""
import json

from . import audio, model, quran
from .analyze import clock
from .build import read_plan
from .config import FRAME, LOW_CONFIDENCE, RATE


def verify(folder):
    plan, _ = read_plan(folder)
    info = json.loads((folder / "words.json").read_text(encoding="utf-8"))
    words = info["words"]
    errors, warnings = [], []

    x = audio.load(folder / "quran-only.mp3")
    if abs(len(x) / RATE - info["duration"]) > 0.1:
        errors.append(f"audio is {len(x) / RATE:.2f}s but words.json says {info['duration']}s")

    wanted = [w[:3] for k in plan["keep"] for w in quran.words(k["content"], info["riwayah"])]
    got = [(w["surah"], w["ayah"], w["word"]) for w in words if not w["repeat"]]
    if wanted != got:
        errors.append("the labelled words are not exactly the plan's content, in order")
    for a, b in zip(words, words[1:]):
        if not a["start"] < a["end"] <= b["start"] + 0.011:
            errors.append(f"bad timing at {clock(a['start'])} {a['text']}")

    # Listen to the finished audio again: nothing should be heard outside the labelled words.
    heard = model.decode(model.probabilities(folder / "quran-only.mp3"))
    for i, s in enumerate(info["segments"]):
        inside = [w for w in words if s["start"] <= w["start"] < s["end"]]
        nxt = info["segments"][i + 1]["start"] if i + 1 < len(info["segments"]) else info["duration"]
        for name, a, b, limit in (("before the first word", s["start"], inside[0]["start"] - 0.1, 1),
                                  ("after the last word", s["end"] - 0.25, nxt - 0.1, 1)):
            extra = [c for t, c in heard if a <= t * FRAME < b and quran.letters(c)]
            if len(extra) > limit:
                errors.append(f"unexpected speech {name}, near {clock(a)}: {''.join(extra)}")
        # The last ayah's end should sound like its own words, with nothing after them.
        tail = [w for w in inside if w["start"] >= inside[-1]["end"] - 8]
        t = quran.letters("".join(c for f, c in heard if tail[0]["start"] <= f * FRAME < nxt - 0.1))
        if t[-6:].count("ل") >= 2 and t.endswith(("له", "لله", "اكبر")) and not quran.letters(tail[-1]["text"]).endswith("له"):
            errors.append(f"this may be a takbir at {clock(s['end'])}: {t[-12:]}")

    low = [w for w in words if w["confidence"] is not None and w["confidence"] < LOW_CONFIDENCE]
    if low:
        warnings.append(f"{len(low)} of {len(words)} words have low confidence, so their timing may be off")
    long = [w for w in words if w["end"] - w["start"] > 5]
    for w in long:
        warnings.append(f"long word at {clock(w['start'])}: {w['text']} ({w['end'] - w['start']:.1f}s)")
    prev = None
    for w in words:
        if w["repeat"] and not (prev and prev["repeat"] and prev["word"] and w["word"] and w["word"] > prev["word"]):
            warnings.append(f"repeat at {clock(w['start'])}: {w['surah']}:{w['ayah']} from {w['text']}")
        prev = w
    for m in warnings:
        print("warning:", m)
    for m in errors:
        print("ERROR:", m)
    print("FAILED" if errors else "OK")
    return not errors
