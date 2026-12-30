"""Riwayat other than Hafs: their words for display and a plain spelling of how they sound, for aligning."""
import json
import re
import unicodedata
from bisect import bisect_right
from functools import cache

from .config import MODELS

TITLES = {"hafs": "رواية حفص عن عاصم", "warsh": "رواية ورش عن نافع", "duri-kisai": "رواية الدوري عن الكسائي"}
FONTS = {"hafs": "UthmanicHafs1Ver18.ttf", "warsh": "UthmanicWarsh-v-3.0.ttf", "duri-kisai": "UthmanicHafs-v-3.0.ttf"}


@cache
def ayah(s, a, riwayah):
    """[(surah, ayah, word number, word to show, plain spelling)], with the riwayah's own ayah numbers"""
    if riwayah == "hafs":
        from .quran import ayah
        return ayah(s, a)
    if riwayah == "warsh":
        return warsh(s, a)
    if riwayah == "duri-kisai":
        return changed(s, a, "canonical-duri-kisai.jsonl")
    raise SystemExit(f"no riwayah called {riwayah}; there are: {', '.join(TITLES)}")


def spoken(word):
    """Plain spelling, in the letters the speech model knows, of a word in a riwayah's own spelling"""
    w = re.sub("[\u06d6-\u06db\u06de\u06e9\u08cc\u200f]", "", word)
    w = re.sub("[\u0870-\u0887](?=[\u06ec\u065c])\u06ec?\u065c?", "ا", w)  # alef that is only said when starting on it
    w = re.sub("ىٰ?$", "ى", w.replace("ىٰٓ", "ىٰ"))
    w = re.sub("[\u0870-\u0887]", "", w)  # its hamza is dropped and the vowel moved to the letter before
    for a, b in (("ٱ", "ا"), ("ے", "ي"), ("\u065cيٰ", "َا"), ("\u065c", "َ"), ("\u0652", "ْ"), ("ۡ", "ْ"),
                 ("َا\u08f0", "ًا"), ("\u08f0", "ً"), ("\u08f1", "ٌ"), ("\u08f2", "ٍ"),
                 ("َاۢ", "ًا"), ("َۢ", "ً"), ("ُۢ", "ٌ"), ("ِۢ", "ٍ"), ("ىٰ", "ا"), ("ٰ", "ا"), ("ۥ", "و"), ("ۦ", "ي"),
                 ("ا\u0652", "ا"), ("اً", "ًا"), ("اَ", "َا"), ("ءَا", "آ"), ("ـٔ", "ئ")):
        w = w.replace(a, b)
    return "".join(c for c in unicodedata.normalize("NFC", w.replace("ٓ", "")) if c in letters_known())


@cache
def letters_known():
    from .model import vocab
    return {c for c in vocab() if len(c) == 1} - {"|", "-"}


@cache
def warsh_text():
    d = json.loads((MODELS / "warsh.json").read_text(encoding="utf-8"))
    signs = {}
    for word, kind in d["marks"]:
        if d["mark_types"][kind]["side"] == "after":
            signs[word] = signs.get(word, "") + d["mark_types"][kind]["sign"]
    return d, signs


def warsh_first(s):
    """How many ayahs come before a surah"""
    return warsh_text()[0]["surahs"][s - 1]["first_ayah"]


def warsh(s, a):
    d, signs = warsh_text()
    if not 1 <= a <= d["surahs"][s - 1]["ayah_count"]:
        raise ValueError(f"surah {s} has no ayah {a} in Warsh")
    starts = d["ayah_starts"] + [len(d["words"])]
    i = warsh_first(s) + a - 1
    return tuple((s, a, n, d["words"][w] + signs.get(w, ""), spoken(d["words"][w])) for n, w in enumerate(range(starts[i], starts[i + 1]), 1))


def warsh_place(s, a):
    """(juz, hizb) in the Warsh mushaf"""
    d, _ = warsh_text()
    word = d["ayah_starts"][warsh_first(s) + a - 1]
    return bisect_right(d["juz_starts"], word), bisect_right(d["hizb_starts"], word)


@cache
def canonical(name):
    out = {}
    for line in (MODELS / name).read_text(encoding="utf-8").splitlines():
        w = json.loads(line)
        if not w["basmala"]:
            out.setdefault((w["surah"], w["aya"]), []).append(w["word"])
    return out


def clusters(word):
    """[letter, its marks] for each letter"""
    out = []
    for c in word.replace("ْ", "ۡ"):  # the two texts write sukun differently
        if unicodedata.category(c) == "Mn" and out:
            out[-1][1].append(c)
        else:
            out.append([c, []])
    return out


def changed(s, a, name):
    """The Hafs words, with exactly the marks changed that differ between two texts of the same edition"""
    from .quran import ayah
    ours, hafs, theirs = ayah(s, a), canonical("canonical-hafs.jsonl")[s, a], canonical(name)[s, a]
    if not len(ours) == len(hafs) == len(theirs):
        raise ValueError(f"the texts of {s}:{a} have different numbers of words")
    out = []
    for (_, _, n, shown, plain), x, y in zip(ours, hafs, theirs):
        if x != y:
            w, p, q = clusters(shown), clusters(x), clusters(y)
            if not [c for c, _ in w] == [c for c, _ in p] == [c for c, _ in q]:
                raise ValueError(f"{s}:{a} word {n} has other letters than Hafs, which is not supported yet")
            for (_, marks), (_, before), (_, after) in zip(w, p, q):
                gone, new = [m for m in before if m not in after], [m for m in after if m not in before]
                if not set(gone) <= set(marks):
                    raise ValueError(f"cannot apply the change in {s}:{a} word {n}")
                at = min([marks.index(m) for m in gone], default=0)
                marks[:] = [m for m in marks if m not in gone]
                marks[at:at] = new
            shown = "".join(c + "".join(m) for c, m in w)
            plain = spoken(y)
        out.append((s, a, n, shown, plain))
    return tuple(out)
