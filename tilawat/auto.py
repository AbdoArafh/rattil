"""Work out what is in a recording and suggest what to keep. Writes review.json, which a person checks; plan.yaml is made from it.

The letters heard are lined up with the whole recitation at once: al-Fatiha, the words said while moving in prayer, and the parts of the
Quran that the recording seems to contain. Anything that fits none of them is left as "unknown".
"""
import json
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from functools import cache

import numpy as np
import yaml

from . import audio, model, quran, riwayat
from .align import align
from .config import FRAME
from .progress import report

PRAYER = {"takbir": "الله أكبر", "samia": "سمع الله لمن حمده", "hamd": "ربنا ولك الحمد", "salam": "السلام عليكم ورحمة الله",
          "taawwudh": "أعوذ بالله من الشيطان الرجيم", "tashahhud": "التحيات لله والصلوات والطيبات السلام عليك أيها النبي ورحمة الله وبركاته السلام علينا وعلى عباد الله الصالحين "
          "أشهد أن لا إله إلا الله وأشهد أن محمدا عبده ورسوله", "salah": "اللهم صل على محمد وعلى آل محمد كما صليت على إبراهيم وعلى آل إبراهيم إنك حميد مجيد"}
HIT, MISS, EXTRA, SKIP = 2.0, -1.5, -1.2, -1.0  # scores for a letter that fits, does not fit, was only heard, or was not heard
JUMP, JUMP_AFTER_PAUSE = 16.0, 9.0  # the price of going somewhere else in the text
KNOWN = 0.62  # part of its letters that must be heard for an ayah to count as recited
KNOWN_NEXT = 0.35  # the same for an ayah right before or after one that counts
SURE = 0.80


@cache
def text(riwayah):
    """[((surah, ayah), bare letters)] of the whole Quran"""
    if riwayah != "warsh":  # al-Duri has the Hafs numbers and nearly the same letters
        return [(k, quran.letters("".join(w))) for k, w in quran.plain().items()]
    counts = [s["ayah_count"] for s in riwayat.warsh_text()[0]["surahs"]]
    return [((s, a), quran.letters("".join(w[4] for w in riwayat.warsh(s, a)))) for s, n in enumerate(counts, 1) for a in range(1, n + 1)]


def regions(heard, ayahs):
    """Stretches of the Quran (as numbers of ayahs) that the letters may come from"""
    grams, starts, at = defaultdict(list), [], 0
    for _, t in ayahs:
        starts.append(at)
        at += len(t)
    whole = "".join(t for _, t in ayahs)
    for i in range(len(whole) - 4):
        grams[whole[i:i + 5]].append(i)
    found = Counter()
    for i in range(0, max(1, len(heard) - 40), 30):
        votes = Counter()
        for j in range(i, min(i + 80, len(heard) - 4)):
            for p in {(p - (j - i)) // 40 for p in grams.get(heard[j:j + 5], ())}:
                votes[p] += 1
        both = Counter({p: votes[p] + votes[p + 1] for p in votes})
        top = both.most_common(3)
        for p, n in top:
            if n >= 12 and n >= 0.6 * top[0][1]:
                found[p * 40] += 1
    marks = np.searchsorted(starts, sorted(max(p, 0) for p in found), "right") - 1
    out = []
    for m in marks:
        a, b = max(0, int(m) - 4), min(len(ayahs) - 1, int(m) + 5)
        if out and a <= out[-1][1] + 6:
            out[-1][1] = max(b, out[-1][1])
        else:
            out.append([a, b])
    return out


def line_up(heard, frames, pieces):
    """For each heard letter, its place in the joined pieces, or -1"""
    ref = np.array([ord(c) for p in pieces for c in p])
    begins = np.cumsum([0] + [len(p) for p in pieces])[:-1]
    n = len(ref)
    block1, block2, block3 = (np.zeros(n, bool) for _ in range(3))  # no walking from one piece into the next
    for b in begins:
        block1[b:b + 1] = block2[b:b + 2] = block3[b:b + 3] = True
    d, free = np.full(n, -1e9, np.float32), 0.0
    moves = np.zeros((len(heard), n), np.int8)
    best_at = np.zeros(len(heard), np.int32)
    for t, c in enumerate(heard):
        fit = np.where(ref == ord(c), HIT, MISS).astype(np.float32)
        far = t == 0 or frames[t] - frames[t - 1] > 35
        options = np.stack([np.where(block1, -1e9, np.r_[-1e9, d[:-1]]) + fit,
                            np.where(block2, -1e9, np.r_[-1e9, -1e9, d[:-2]]) + fit + SKIP,
                            np.where(block3, -1e9, np.r_[-1e9, -1e9, -1e9, d[:-3]]) + fit + 2 * SKIP,
                            d + EXTRA,
                            free - (JUMP_AFTER_PAUSE if far else JUMP) + fit])
        k = options.argmax(0)
        d = options[k, np.arange(n)]
        moves[t] = k
        top = int(d.argmax())
        best_at[t] = top if d[top] > free else -1  # where the free state was entered from
        free = max(free, float(d[top]))
        if t % 200 == 0:
            report("find", t, len(heard))
    report("find", 1)
    out = np.full(len(heard), -1, np.int32)
    t, p = len(heard) - 1, None
    while t >= 0:
        if p is None:  # free: go back to where the best place was
            if best_at[t] < 0:
                t -= 1
                continue
            p = int(best_at[t])
        k = int(moves[t, p])
        if k != 3:
            out[t] = p
        p = p - 1 - k if k < 3 else p if k == 3 else None
        t -= 1
    return out


def events(heard, frames, place, pieces, names):
    """Runs of heard letters in one piece: {name, piece, first, last (letters heard), seen (places in the piece)}"""
    begins = np.cumsum([0] + [len(p) for p in pieces])
    out = []
    for i, p in enumerate(place):
        if p < 0:
            continue
        k = int(np.searchsorted(begins, p, "right")) - 1
        gap = frames[i] - frames[out[-1]["last"]] if out else 0
        if out and out[-1]["piece"] == k and (gap < 400 or p > out[-1]["seen"][-1]) and not (k < len(names) - 1 and names[k] in PRAYER and p < out[-1]["seen"][-1]):
            out[-1]["last"] = i
            out[-1]["times"].append(frames[i])
        else:
            out.append({"piece": k, "name": names[k], "first": i, "last": i, "seen": [], "times": [frames[i]]})
        out[-1]["seen"].append(int(p))
    for e in out:
        e["base"] = int(begins[e["piece"]])
        e["part"] = len(set(e["seen"])) / len(pieces[e["piece"]])
    return [e for e in out if e["name"] == "quran" and len(e["seen"]) >= 7 or e["part"] > (0.7 if e["name"] == "takbir" else 0.45)]


def joined(ayahs):
    """[(surah, ayah)] in order as plan content: ["12:58-77"]"""
    out = []
    for s, a in ayahs:
        if out and out[-1][0] == s and a == out[-1][2] + 1:
            out[-1][2] = a
        else:
            out.append([s, a, a])
    return [f"{s}:{a}-{b}" if a != b else f"{s}:{a}" for s, a, b in out]


def recited(heard, frames, ayahs, spans, riwayah):
    """The parts of the recording in order: {name, start, end (frames), ayahs: {(surah, ayah): part heard}}"""
    first = [t for (s, a), t in ayahs[:7]][0 if riwayah == "warsh" else 1:]
    names = ["basmala", "fatiha", *PRAYER, *["quran"] * len(spans)]
    pieces = [quran.letters("بسم الله الرحمن الرحيم"), "".join(first), *(quran.letters(p) for p in PRAYER.values()),
              *("".join(t for _, t in ayahs[a:b + 1]) for a, b in spans)]
    out = []
    for e in events(heard, frames, line_up(heard, frames, pieces), pieces, names):
        seen, times = e["seen"], e["times"]
        # A few letters on the other side of a long silence, from another place in the text, are something else
        apart = [i for i in range(1, len(times)) if times[i] - times[i - 1] > 200 and (e["name"] == "fatiha" or not 0 < seen[i] - seen[i - 1] < 4)]
        first = max((i for i in apart if i <= 15), default=0) if len(times) > 40 else 0
        last = min((i for i in apart if i >= len(times) - 6), default=len(times)) if len(times) > 40 else len(times)
        e["seen"], e["times"] = seen[first:last], times[first:last]
        e["first"], e["last"] = frames.index(times[first], e["first"]), frames.index(times[last - 1], e["first"])
        row = {"name": e["name"], "start": frames[e["first"]], "end": frames[e["last"]], "skipped": min(e["seen"]) - e["base"], "letters": len(e["seen"]), "among": e["last"] - e["first"] + 1, "span": e["piece"] - names.index("quran") if e["name"] == "quran" else None}
        if e["name"] == "quran":
            a, b = spans[row["span"]]
            at, row["hits"] = e["base"], {}
            for k, t in ayahs[a:b + 1]:
                hits = [(p, f) for p, f in zip(e["seen"], e["times"]) if at <= p < at + len(t)]
                while len(hits) > 6 and hits[1][1] - hits[0][1] > 125:  # a letter on its own is a cough or an echo
                    hits.pop(0)
                top = max((p for p, _ in hits), default=0)
                while len(hits) > 6 and hits[-1][0] < top - 3 and hits[-1][1] - max(f for p, f in hits if p >= top - 3) < 500:  # words after the end that only resemble it
                    hits.pop()
                if hits:
                    row["hits"][k] = (len({p for p, _ in hits}) / len(t), min(f for _, f in hits), max(f for _, f in hits), min(p for p, _ in hits), at, at + len(t) - 1 - top)
                at += len(t)
        out.append(row)

    # Stretches of the same passage with only a repeat or a short pause between them are one
    order, parts = {k: i for i, (k, _) in enumerate(ayahs)}, []
    for e in out:
        before = parts[-1] if parts else None
        if before and before["name"] == e["name"] == "quran" and e["start"] - before["end"] < 1000:
            gap = order[min(e["hits"])] - order[max(before["hits"])]
            if -12 < gap < 6 or min(e["hits"])[1] == 1 and before["hits"][max(before["hits"])][0] > KNOWN:
                for k, (part, a, b, p, base, rest) in e["hits"].items():
                    old = before["hits"].get(k, (0, a, b, p, base, rest))
                    before["hits"][k] = (max(part, old[0]), min(a, old[1]), max(b, old[2]), *(old[3:5] if old[1] <= a else (p, base)), min(rest, old[5]))
                before["end"] = e["end"]
                before["letters"] += e["letters"]
                before["among"] += e["among"]
                continue
        parts.append(e)
    done = []
    for e in parts:
        if e["name"] == "quran":
            strong = [k for k, h in e["hits"].items() if h[0] >= KNOWN]
            if not strong or e["letters"] < 20 or e["letters"] < 0.6 * e["among"] or e["letters"] < 80 and max(e["hits"][k][0] for k in strong) < SURE:
                continue
            for step in (-1, 1):  # the first and last ayahs are often heard less well
                k = ayahs[max(0, min(len(ayahs) - 1, order[(min if step < 0 else max)(strong)] + step))][0]
                if k not in strong and e["hits"].get(k, (0,))[0] >= KNOWN_NEXT:
                    strong.append(k)
            whole = [k for k, _ in ayahs[order[min(strong)]:order[max(strong)] + 1]]
            e["ayahs"] = {k: round(e["hits"].get(k, (0,))[0], 2) for k in whole}
            e["start"], e["end"] = e["hits"][min(strong)][1], e["hits"][max(strong)][2]
            e["skipped"] = e["hits"][min(strong)][3] - e["hits"][min(strong)][4]
            e["rest"] = e["hits"][max(strong)][5]
        done.append(e)
    return done


def like_takbir(heard, frames, i):
    """Whether the letters from here to the next pause sound like the start of "Allahu akbar" """
    j = i + 1
    while j < len(frames) and frames[j] - frames[j - 1] <= 25:
        j += 1
    return SequenceMatcher(None, heard[i:j][:8], quran.letters(PRAYER["takbir"])).ratio() > 0.55


def stretch(parts, heard, frames):
    """Add the first and last letters of a part when they were heard as something else, and note what is said right after it"""
    for i, e in enumerate(parts):
        prev = parts[i - 1]["end"] if i else 0
        if e["name"] in ("quran", "fatiha") and e["skipped"] > 2:
            budget = round(e["skipped"] * 1.4)
            for f in reversed([f for f in frames if prev < f < e["start"]]):
                if not budget or e["start"] - f > 125:
                    break
                e["start"], budget = f, budget - 1
        nxt = parts[i + 1]["start"] if i + 1 < len(parts) else 10 ** 9
        if e["name"] == "quran" and e["rest"] > 2:
            budget = round(e["rest"] * 1.4)
            for i, f in enumerate(frames):
                if not e["end"] < f < nxt:
                    continue
                if not budget or f - e["end"] > 125 or f - e["end"] > 25 and like_takbir(heard, frames, i):
                    break
                e["end"], budget = f, budget - 1
        e["then"] = next((f for f in frames if f > e["end"] + 25), None)


def ameen(parts, db, quiet):
    """Add an ameen after each al-Fatiha that is followed by a voice. The speech model does not hear the word itself."""
    out = []
    for i, e in enumerate(parts):
        out.append(e)
        if e["name"] != "fatiha" or i + 1 == len(parts):
            continue
        low = min(e["end"] + 1000, parts[i + 1]["start"] - 4)
        sound = np.where(db[e["end"]:low] >= quiet)[0]
        if len(sound) * FRAME > 1.6:
            out.append({"name": "ameen", "start": e["end"] + 25, "end": low, "then": None})
    return out


def edges(parts, db, quiet):
    """Where to cut before and after each part, in frames: in the quietest place, after the last sound has ended"""
    out = []
    for i, e in enumerate(parts):
        prev, nxt = out[-1][1] if out else 0, parts[i + 1]["start"] if i + 1 < len(parts) else len(db)
        if e["name"] == "quran" and e["then"]:  # mostly a takbir
            nxt = min(nxt, e["then"])
        low = max(prev, e["start"] - 60, 0)
        a = low + int(db[low:e["start"] - 1].argmin()) if e["start"] - 1 > low else e["start"]
        voice = e["end"] + 2
        while voice < nxt and (db[voice:voice + 8] >= quiet).any():  # hold a long sound until it stops
            voice += 1
        if voice >= nxt - 3:  # the next words follow at once: cut just before them
            b = max(e["end"] + 2, nxt - 20)
            b += int(db[b:max(b + 1, nxt - 2)].argmin())
        else:
            b = min(voice + 25, nxt - 3)
        out.append((a, b))
    return out


def review(folder, riwayah="hafs"):
    if riwayah not in riwayat.TITLES:
        raise SystemExit(f"no riwayah called {riwayah}; there are: {', '.join(riwayat.TITLES)}")
    src = folder / "original.mp3"
    db = audio.loudness(audio.load(src))
    quiet = audio.quiet_level(db)
    prob = model.probabilities(src)
    got = [(t, quran.letters(c)) for t, c in model.decode(prob)]
    frames, heard = [t for t, c in got if c], "".join(c for _, c in got if c)
    if len(heard) < 30:
        raise SystemExit("no recitation was heard in this recording")
    ayahs = text(riwayah)
    spans = [(max(a, 7), b) for a, b in regions(heard, ayahs) if b >= 7]
    parts = recited(heard, frames, ayahs, spans, riwayah)
    used = [spans[i] for i in sorted({e["span"] for e in parts if e["name"] == "quran"})]
    if used != spans:  # once more without the passages that only seemed to fit
        parts = recited(heard, frames, ayahs, used, riwayah)
    stretch(parts, heard, frames)
    parts = ameen(parts, db, quiet)

    out = []
    for e, (a, b) in zip(parts, edges(parts, db, quiet)):
        row = {"kind": e["name"], "from": round(a * FRAME, 2), "to": round(b * FRAME, 2), "keep": False, "sure": True}
        if e["name"] == "quran":
            row |= {"content": joined(e["ayahs"]), "keep": True, "weak": [f"{s}:{x}" for (s, x), p in e["ayahs"].items() if p < SURE]}
            row["sure"] = not row["weak"]
        elif e["name"] == "fatiha":
            again = any(x["kind"] == "fatiha" for x in out)
            row |= {"content": ["1:1-7" if riwayah == "warsh" else "1:2-7"], "keep": not again, "again": again}
            if out and out[-1]["kind"] == "basmala" and row["from"] - out[-1]["to"] < 5:
                row["from"] = out.pop()["from"]
                row["content"] = ["1:basmala", "1:1-7"] if riwayah == "warsh" else ["1:1-7"]  # Warsh does not count it
        elif e["name"] == "ameen":
            row |= {"content": ["ameen"], "keep": out[-1]["keep"]}
        out.append(row)

    # Loud stretches that fit nothing
    whole, at = [], 0.0
    for x in [*out, None]:
        until = x["from"] if x else len(db) * FRAME
        loud = np.where(db[round(at / FRAME):round(until / FRAME)] >= quiet)[0]
        if len(loud) * FRAME > 1.5:
            f = round(at / FRAME)
            whole.append({"kind": "unknown", "from": round((f + int(loud[0])) * FRAME, 2), "to": round(min(until, (f + int(loud[-1]) + 1) * FRAME), 2), "keep": False,
                          "sure": not (x and x["keep"] and whole and whole[-1]["keep"])})
        if x:
            whole.append(x)
            at = x["to"]
    info = {"original_sha256": audio.sha256(src), "riwayah": riwayah, "duration": round(len(db) * FRAME, 2), "segments": whole}
    openings(info)
    info["repeats"] = repeats(info, prob)
    save(folder, info)
    return info


def openings(info):
    """Say which surah each Basmala and isti'adha belongs to. A Basmala is suggested to stay, and an isti'adha to go, but the user can keep it."""
    for x, y in reversed(list(zip(info["segments"], info["segments"][1:])) if info else []):
        if x["kind"] not in ("basmala", "taawwudh") or not y.get("content") or y.get("again") or y["from"] - x["to"] >= 5 or y["kind"] == "ameen":
            continue
        first = y["content"][0].split(":")[0]
        if "content" not in x and x["kind"] == "basmala":
            x["keep"] = True
        x["content"] = [f"{first}:{x['kind']}"]  # also in place of the "1:1" of older reviews
    return info


def repeats(info, prob):
    """Where the reciter went back: {ayah, word, first (when it was said before), at (when it is said again), until, cut, whole}

    From the first word of an ayah (whole), the earlier try can be cut: a false start.
    """
    ranges, out = keep(info), []
    for i, k in enumerate(ranges):
        report("words", i, len(ranges))
        words, seen = quran.words(k["content"], info["riwayah"]), {}
        found = align(prob, k["from"], k["to"], words)
        for x, y in zip([None, *found], found):
            j = y["index"]
            if x and j <= x["index"] and words[j][0] and j in seen:
                s, a, n = words[j][:3]
                out.append({"ayah": f"{s}:{a}", "word": n, "text": words[j][3], "to_text": words[x["index"]][3], "first": round(seen[j] - 0.04, 2), "at": round(y["start"] - 0.04, 2),
                            "whole": n == 1 and words[x["index"]][:2] == (s, a), "cut": False})
            seen[j] = y["start"]
    report("words", 1)
    return out


def save(folder, info):
    (folder / "review.json").write_text(json.dumps(info, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def keep(info):
    """The ranges of plan.yaml: neighbours that are both kept make one range"""
    out, joined_to = [], False
    for x in info["segments"]:
        if not x["keep"] or not x.get("content"):
            joined_to = False
            continue
        if joined_to and x["from"] - out[-1]["to"] < 6:
            out[-1]["to"] = x["to"]
            out[-1]["content"] += x["content"]
            if x["kind"] == "ameen":
                out[-1]["ameen"] = {"from": x["from"], "to": x["to"]}
        else:
            out.append({"from": x["from"], "to": x["to"], "content": list(x["content"])})
        joined_to = True
    for x in info.get("repeats", []):  # a false start: end before it and go on with the full ayah
        k = next((k for k in out if x["cut"] and x["whole"] and k["from"] < x["first"] and x["at"] < k["to"]), None)
        if k:
            s, a = map(int, x["ayah"].split(":"))
            before, after = [], []
            for item in k["content"]:
                if not item.startswith(f"{s}:") or not item[-1].isdigit():
                    (after if after else before).append(item)
                    continue
                first, _, last = item.split(":")[1].partition("-")
                every = range(int(first), int(last or first) + 1)
                before += joined([(s, n) for n in every if n < a])
                after += joined([(s, n) for n in every if n >= a])
            if before and after:
                out[out.index(k):out.index(k) + 1] = [{"from": k["from"], "to": x["first"], "content": before}, {"from": x["at"], "to": k["to"], "content": after}]
                if "ameen" in k:
                    out[[r["to"] for r in out].index(x["first"])]["ameen"] = k["ameen"]
    for k in out:  # a pause of the recording may lie between two ranges, but no range may end in "ameen" alone
        if k["content"][0] == "ameen":
            k["content"].pop(0)
            k["from"] = k.pop("ameen")["to"]
        elif k["content"][-1] == "ameen":
            k.pop("ameen")  # nothing comes after it that it could be mixed up with
    return [k for k in out if k["content"]]


def plan(folder):
    info = openings(json.loads((folder / "review.json").read_text(encoding="utf-8")))
    out = {"original_sha256": info["original_sha256"], "riwayah": info["riwayah"], "keep": keep(info)}
    if not out["keep"]:
        raise SystemExit("nothing is marked to keep")
    (folder / "plan.yaml").write_text("# Made from review.json. Times are seconds in original.mp3.\n" + yaml.safe_dump(out, allow_unicode=True, sort_keys=False), encoding="utf-8")
