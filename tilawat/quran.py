"""Quran text: Uthmani words for display, paired with the plain spelling the model reads."""
import json
import re
import tarfile
from difflib import SequenceMatcher
from functools import cache
from typing import NamedTuple

from . import riwayat
from .config import MODELS

AMEEN = (None, None, None, "آمِين", "آمِينَ")


@cache
def uthmani():
    with tarfile.open(MODELS / "quran-json.tgz") as t:
        return json.load(t.extractfile("package/dist/quran.json"))


@cache
def plain():
    out = {}
    for line in (MODELS / "quran_text.txt").read_text(encoding="utf-8").splitlines():
        s, a, t = line.split("|")
        out[int(s), int(a)] = t.split()
    return out


def letters(t):
    """Bare letters, with spelling differences between the two texts flattened."""
    t = re.sub("[\u0870-\u0888]", "ا", t).replace("ے", "ي")  # spellings of the Warsh text
    t = t.replace("ٱ", "ا").replace("ىٰ", "ى").replace("ٰ", "ا")
    t = re.sub("[^ء-غف-ي]", "", t)
    return re.sub("[ءؤئ]", "", re.sub("[أإآ]", "ا", t)).replace("ى", "ي")


@cache
def ayah(s, a):
    """[(surah, ayah, word number, Uthmani word, plain spelling)]"""
    u = [w.replace("۞", "") for w in uthmani()[s - 1]["verses"][a - 1]["text"].split()]
    u = [w for w in u if re.search("[ء-ي]", w) or "ٔ" in w]
    p = plain()[s, a]
    # The texts split a few words differently (one Uthmani word can be two plain ones, and in
    # 2:72 the reverse), so find the pairing with the most similar letters.
    best = {(0, 0): (0.0, None)}
    for i in range(len(u) + 1):
        for j in range(len(p) + 1):
            for di, dj in ((1, 1), (1, 2), (1, 3), (2, 1)):
                prev = best.get((i - di, j - dj))
                if prev is None:
                    continue
                x, y = letters("".join(u[i - di:i])), letters("".join(p[j - dj:j]))
                score = prev[0] + SequenceMatcher(None, x, y).ratio() * (di + dj)
                if (i, j) not in best or score > best[i, j][0]:
                    best[i, j] = (score, (i - di, j - dj))
    if (len(u), len(p)) not in best:
        raise ValueError(f"cannot pair the two texts for {s}:{a}")
    out, k = [], (len(u), len(p))
    while k != (0, 0):
        q = best[k][1]
        out.append(("".join(u[q[0]:k[0]]), "|".join(p[q[1]:k[1]])))
        k = q
    return tuple((s, a, n, x, y) for n, (x, y) in enumerate(reversed(out), 1))


BASMALA, TAAWWUDH = 0, -1  # the "ayah" of what is said before a surah. They belong to it, without a number


@cache
def opening(which, riwayah="hafs"):
    """Where the words of the Basmala or the isti'adha are written in the Quran: [(surah, ayah, word number, Uthmani word, plain spelling)]"""
    if riwayah == "warsh":  # its first ayah is "al-hamdu"
        said = riwayat.ayah(2, 66, riwayah)
        basmala = riwayat.ayah(27, 30, riwayah)[4:8]
    else:
        said = ayah(2, 67)  # the word is the same in both
        basmala = riwayat.ayah(1, 1, riwayah)
    if which == BASMALA:
        out = basmala
    else:
        out = [w for w in said if letters(w[3]) == "اعوذ"] + list(riwayat.ayah(16, 98, riwayah)[4:8])
    return [(s, a, n, t.replace("\u08cc", ""), p) for s, a, n, t, p in out]  # without the mark to stop


def words(items, riwayah="hafs"):
    """Expand plan items such as "1:2-7", "12:58", "ameen", and "114:basmala" or "114:taawwudh" for what is said before a surah."""
    out = []
    items = list(map(str, items))
    for i, item in enumerate(items):
        if item == "1:1" and i + 1 < len(items) and re.match(r"(?!1:)\d+:", items[i + 1]):  # plans made before there was "114:basmala"
            item = items[i + 1].split(":")[0] + ":basmala"
        if m := re.fullmatch(r"(\d+):(basmala|taawwudh)", item):
            a = BASMALA if m[2] == "basmala" else TAAWWUDH
            out += [(int(m[1]), a, n, t, p) for n, (_, _, _, t, p) in enumerate(opening(a, riwayah), 1)]
            continue
        if item == "ameen":
            out.append(AMEEN)
            continue
        m = re.fullmatch(r"(\d+):(\d+)(?:-(\d+))?", str(item))
        if not m:
            raise ValueError(f'bad content {item!r}: use "surah:ayah", "surah:from-to", "surah:basmala", "surah:taawwudh" or "ameen", in quotes')
        s, a, b = int(m[1]), int(m[2]), int(m[3] or m[2])
        for n in range(a, b + 1):
            out += riwayat.ayah(s, n, riwayah)
    return out


class Drawn(NamedTuple):
    """One word as drawn in the Madina mushaf: a page font and its characters, read right to left"""
    font: str
    codes: tuple


@cache
def madina_files():
    with tarfile.open(MODELS / "quran-qcf4.tgz") as t:
        return {m.name.removeprefix("package/"): t.extractfile(m).read() for m in t if m.isfile()}


@cache
def madina_page(n):
    return json.loads(madina_files()[f"pages/{n:03d}.json"])


@cache
def drawn(s, a):
    """(a Drawn for each word of ayah(s, a), the Drawn ayah number)"""
    page = json.loads(madina_files()["verses.json"])[f"{s}:{a}"]["page"]
    theirs = [w for l in madina_page(page)["lines"] for w in l["words"] if w.get("verse_key") == f"{s}:{a}"]
    end = [w for w in theirs if w["type"] == "end"]
    left = [w for w in theirs if w["type"] == "word"]
    out, split = [], len(ayah(s, a)) != sum(bool(letters(w["text"])) for w in left)
    for _, _, _, shown, _ in ayah(s, a):
        group = [left.pop(0)]
        # a few of our words are drawn as two, and a sajdah mark is drawn on its own
        while left and (not letters(left[0]["text"]) or split and alike(shown, group + left[:1]) > alike(shown, group)):
            group.append(left.pop(0))
        if alike(shown, group) < 0.7:
            raise ValueError(f"the Madina drawing of {s}:{a} does not match the text at {shown}")
        out.append(Drawn(group[0]["font"], tuple(w["code"] for w in group)))
    if left or len(end) != 1:
        raise ValueError(f"the Madina drawing of {s}:{a} does not match the text")
    return out, Drawn(end[0]["font"], (end[0]["code"],))


def alike(shown, group):
    return SequenceMatcher(None, letters(shown), letters("".join(w["text"] for w in group))).ratio()
