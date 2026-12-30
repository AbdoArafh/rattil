"""Step 1: describe a recording so a plan can be written. Writes analysis.json and prints it as a table."""
import json
from collections import Counter, defaultdict
from difflib import SequenceMatcher

import numpy as np

from . import audio, model, quran
from .config import FRAME

PRAYER = ["الله أكبر", "سمع الله لمن حمده", "ربنا ولك الحمد", "السلام عليكم ورحمة الله", "آمين"]


def clock(t):
    return "%d:%05.2f" % divmod(t, 60)


def index():
    """Every 4-letter run in the Quran -> where it occurs, and the ayah at each position."""
    text, where = [], []
    for (s, a), words in quran.plain().items():
        t = quran.letters("".join(words))
        text.append(t)
        where += [(s, a)] * len(t)
    text = "".join(text)
    grams = defaultdict(list)
    for i in range(len(text) - 3):
        grams[text[i:i + 4]].append(i)
    return grams, where


def locate(t, grams, where):
    """Likely ayah for some letters: matching runs should all point to nearly the same place."""
    votes = Counter()
    for i in range(len(t) - 3):
        for p in {(p - i) // 12 for p in grams.get(t[i:i + 4], ())}:
            votes[p] += 1
    both = Counter({p: votes[p] + votes[p + 1] for p in votes})
    top = both.most_common(4)
    if not top or top[0][1] < 5:
        return None
    p, n = top[0]
    rival = max((m for q, m in top[1:] if abs(q - p) > 3), default=0)
    if n < rival * 1.4:
        return None
    return where[min(max(p * 12 + 12 + len(t) // 2, 0), len(where) - 1)]


def analyze(folder):
    src = folder / "original.mp3"
    db = audio.loudness(audio.load(src))
    quiet = audio.quiet_level(db)
    prob = model.probabilities(src)
    letters = model.decode(prob)
    grams, where = index()

    loud = np.where(db >= quiet)[0]
    phrases = []
    for i in loud:  # join sounds separated by less than 0.4 s
        if phrases and i - phrases[-1][1] <= 20:
            phrases[-1][1] = int(i)
        else:
            phrases.append([int(i), int(i)])
    rows = []
    for a, b in phrases:
        if b - a < 15:
            continue
        got = [(t, c) for t, c in letters if a <= t <= b + 5]
        text = "".join(c for _, c in got).strip()
        bare = quran.letters(text)
        ayahs = [locate(bare[i:i + 60], grams, where) for i in range(0, max(len(bare) - 20, 1), 40)]
        row = {"start": round(a * FRAME, 2), "end": round((b + 1) * FRAME, 2), "text": text,
               "ayahs": ["%d:%d" % x for x in dict.fromkeys(x for x in ayahs if x)]}
        # Rough words as heard, each with the quietest moment just before it: the place to cut.
        heard = []
        for t, c in got:
            if c == " ":
                heard.append(None)
            elif not heard or heard[-1] is None or t - heard[-1]["last"] > 40:
                low = max(a - 10, next((h["last"] for h in reversed(heard) if h), 0), t - 100, 0)
                cut = low + int(db[low:t + 1].argmin())
                heard = [h for h in heard if h] + [{"at": round(t * FRAME, 2), "cut_before": round(cut * FRAME, 2), "level": round(float(db[cut] - quiet), 1), "text": c, "last": t}]
            else:
                heard[-1]["text"] += c
                heard[-1]["last"] = t
        row["words"] = [{k: v for k, v in h.items() if k != "last"} for h in heard if h]
        sim = max(PRAYER, key=lambda p: SequenceMatcher(None, quran.letters(p), bare).ratio())
        if SequenceMatcher(None, quran.letters(sim), bare).ratio() > 0.6:
            row["maybe"] = sim
        rows.append(row)
    out = {"original_sha256": audio.sha256(src), "duration": round(len(db) * FRAME, 2), "phrases": rows}
    (folder / "analysis.json").write_text(json.dumps(out, ensure_ascii=False) + "\n", encoding="utf-8")
    for r in rows:
        print(clock(r["start"]), clock(r["end"]), " ".join(r["ayahs"]) or "-", r.get("maybe", ""), "|", r["text"][:90])
