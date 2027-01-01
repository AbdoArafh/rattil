"""Split a recitation into lines of text and decide when each is on screen."""
from .config import ROOT
from . import quran, riwayat, text
import json

DIGITS = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")
ORDINALS = ("الأول الثاني الثالث الرابع الخامس السادس السابع الثامن التاسع العاشر الحادي_عشر الثاني_عشر الثالث_عشر الرابع_عشر "
            "الخامس_عشر السادس_عشر السابع_عشر الثامن_عشر التاسع_عشر العشرون الحادي_والعشرون الثاني_والعشرون الثالث_والعشرون "
            "الرابع_والعشرون الخامس_والعشرون السادس_والعشرون السابع_والعشرون الثامن_والعشرون التاسع_والعشرون الثلاثون").split()
RUB = [tuple(x) for x in json.loads((ROOT / "tilawat/data/rub.json").read_text())]
# Words that belong with the next one, so a line should not end on them (plain letters, as quran.letters gives them)
LEADING = {quran.letters(w) for w in "لا ما من إن أن في على إلى عن لن لم قد ثم أو إذ إذا إلا ولا وما ومن وإن وأن ولن ولم وقد ولقد لقد فلا فلن فلما ولما حتى يا إنه إنا إني كل فوق صوت بين عند".split()}
SPACE, MADINA_SPACE = 0.24, 0.10  # em


def surah_title(s):
    return "سورة " + quran.uthmani()[s - 1]["name"]


def juz_title(s, a, riwayah="hafs"):
    a = max(a, 1)  # what is said before a surah is in the place of its first ayah
    if riwayah == "warsh":  # its mushaf divides the hizb differently, so only the hizb is shown
        juz, hizb = riwayat.warsh_place(s, a)
        return "الجزء " + ORDINALS[juz - 1].replace("_", " "), "الحزب " + str(hizb).translate(DIGITS)
    r = sum(x <= (s, a) for x in RUB) - 1
    part = ("", "ربع ", "نصف ", "ثلاثة أرباع ")[r % 4]
    return "الجزء " + ORDINALS[r // 8].replace("_", " "), part + "الحزب " + str(r // 4 + 1).translate(DIGITS)


def dress(words, font, riwayah="hafs"):
    """Give each Quran word its shape and its ayah number's: text for the "hafs" font, drawings for "madina".
    The Madina drawings are of Hafs only, so another riwayah always uses its own font."""
    text.FONTS["quran"] = riwayat.FONTS[riwayah]
    if riwayah != "hafs":
        font = "hafs"
    if font not in ("madina", "hafs"):
        raise SystemExit(f"no Quran font called {font}; there are: madina, hafs")
    for w in words:
        if w["type"] != "quran":
            continue
        if w["ayah"] < 1:  # the Basmala and the isti'adha have no number
            s, a, n, shown, _ = quran.opening(w["ayah"], riwayah)[w["word"] - 1]
            w["shape"], w["mark"] = quran.drawn(s, a)[0][n - 1] if font == "madina" else shown, None
        elif font == "madina":
            shapes, w["mark"] = quran.drawn(w["surah"], w["ayah"])
            w["shape"] = shapes[w["word"] - 1]
        else:
            w["shape"], w["mark"] = w["text"], (text.AYAH_FRAME if riwayah != "hafs" else "") + str(w["ayah"]).translate(DIGITS)


def space(w):
    """Width between words, in em. Madina drawings carry some space of their own."""
    return MADINA_SPACE if isinstance(w["shape"], quran.Drawn) else SPACE


def runs(words):
    """Shapes of a line, right to left: text shaped together, drawn words and ayah numbers on their own."""
    out, cur = [], []

    def flush():
        if cur:
            out.append((" ".join(cur), False))
            cur.clear()
    for w in words:
        if isinstance(w["shape"], str):
            cur.append(w["shape"])
        else:
            out.append((w["shape"], False))
        if w["last"] and w["mark"]:
            flush()
            out.append((w["mark"], True))
    flush()
    return out


def word_width(w):
    """One word, with the ayah number if it is the last"""
    n = text.outline(w["shape"])[1]
    return n + (space(w) + text.outline(w["mark"], "quran", True)[1] if w["last"] and w["mark"] else 0)


def line_width(words):
    r = runs(words)
    return sum(text.outline(t, "quran", n)[1] for t, n in r) + space(words[0]) * (len(r) - 1)


def split(words, most):
    """Break into lines no wider than `most` em, preferring ayah ends, waqf marks and real pauses."""
    best = [(0, 0)]
    widths = [word_width(w) + space(w) for w in words]
    for j in range(1, len(words) + 1):
        options = []
        last = words[j - 1]
        # how badly the line would end: on a leading word, or just after a new ayah begins
        bad = 0 if last["last"] or j == len(words) else 2.0 * (quran.letters(last["text"]) in LEADING) + 1.2 * any(w["last"] for w in words[max(0, j - 3):j - 1])
        stop = last["last"] or last["pause"] > 0.5 or any(m in last["text"] for m in "ۖۗۚۛ\u08cc")
        for i in range(j - 1, -1, -1):
            w = sum(widths[i:j]) - space(last)
            if w > most and i < j - 1:
                break
            if words[i]["surah"] != last["surah"] or words[i]["ayah"] < 1 and words[i]["ayah"] != last["ayah"]:  # the Basmala has its own line
                break
            slack = 1 - w / most
            cost = slack ** 2 * 2 + bad + (0 if last["last"] else 0.25 if stop else 1.6) + (1.5 if j - i < 3 and j < len(words) else 0)
            options.append((best[i][0] + cost, i))
        best.append(min(options))
    cuts, j = [], len(words)
    while j:
        cuts.append((best[j][1], j))
        j = best[j][1]
    return [words[a:b] for a, b in reversed(cuts)]


def phrases(words, most, breaks):
    """One ayah at a time. breaks gives, for an ayah, the word numbers that end a phrase; other ayahs are split by width."""
    out, ayah = [], []
    for w in words:
        ayah.append(w)
        if not w["last"]:
            continue
        ends = breaks.get(w["ayah"])
        if ends is None:
            out += split(ayah, most)
        else:
            cuts = [0, *ends, len(ayah)]
            if any(a >= b for a, b in zip(cuts, cuts[1:])):
                raise SystemExit(f"phrases for ayah {w['ayah']} must be rising word numbers below {len(ayah)}")
            out += [ayah[a:b] for a, b in zip(cuts, cuts[1:])]
        ayah = []
    return out


def schedule(info, most, breaks=None):
    """(lines, [(line number or None, start, end)]). A repeated phrase brings its line back."""
    said = info["words"]
    flow, where = [], {}
    for i, w in enumerate(said):
        if w["type"] == "quran" and not w["repeat"]:
            nxt = next((v for v in said[i + 1:] if v["type"] == "quran" and not v["repeat"]), None)
            pause = said[i + 1]["start"] - w["end"] if i + 1 < len(said) else 9
            flow.append(dict(w, pause=pause, last=nxt is None or (nxt["surah"], nxt["ayah"]) != (w["surah"], w["ayah"])))
    lines = split(flow, most) if breaks is None else phrases(flow, most, breaks)
    for n, l in enumerate(lines):
        for w in l:
            where[w["surah"], w["ayah"], w["word"]] = n
    shown = []
    for w in said:
        n = where.get((w["surah"], w["ayah"], w["word"]))
        if not shown or shown[-1][0] != n:
            shown.append([n, w["start"], w["end"]])
        shown[-1][2] = w["end"]
    return lines, shown


def spans(info, key):
    """Stretches of time where key(surah, ayah) stays the same."""
    out = []
    for w in info["words"]:
        if w["type"] == "quran":
            k = key(w["surah"], w["ayah"])
            if not out or out[-1][0] != k:
                out.append([k, w["start"], w["end"]])
            out[-1][2] = w["end"]
    for a, b in zip(out, out[1:]):
        a[2] = b[1]
    return out
