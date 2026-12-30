"""Line up known text with the audio, allowing the reciter to go back and repeat words."""
import numpy as np

from .config import FRAME, REPEAT_PENALTY, REPEAT_WORDS
from .model import vocab


def align(prob, start, end, words):
    """[{index, start, end, confidence}] in the order recited. Repeated words appear again."""
    V = vocab()
    f0, f1 = round(start / FRAME), round(end / FRAME)
    l = prob[f0:f1]
    n = len(l)
    lab, owner = [], []
    for w, (*_, text) in enumerate(words):
        if w:
            lab.append(V["|"]); owner.append(-1)
        for c in text:
            if c in V:
                lab.append(V[c]); owner.append(w)
    lab, owner = np.array(lab), np.array(owner)
    S = 2 * len(lab) + 1  # even states are blanks, odd states are letters
    em = np.empty((n, S), np.float32)
    em[:, 0::2] = l[:, [0]]
    em[:, 1::2] = l[:, lab]
    gaps = np.where(owner < 0)[0] * 2 + 1  # a space between words is optional
    em[:, gaps] = np.maximum(l[:, [V["|"]]], l[:, [0]])
    skip = np.zeros(S, bool)
    skip[3::2] = lab[1:] != lab[:-1]
    first = np.array([np.where(owner == w)[0][0] * 2 + 1 for w in range(len(words))])
    last = np.array([np.where(owner == w)[0][-1] * 2 + 1 for w in range(len(words))])

    d = np.full(S, -1e9, np.float32)
    d[0], d[1] = em[0, 0], em[0, 1]
    back = np.zeros((n, S), np.int32)
    ids = np.arange(S)
    for t in range(1, n):
        c = np.stack([d, np.r_[-1e9, d[:-1]], np.where(skip, np.r_[-1e9, -1e9, d[:-2]], -1e9)])
        k = c.argmax(0)
        nd, b = c[k, ids], ids - k
        done = d[last + 1]
        for j in range(min(REPEAT_WORDS, len(words))):  # jump from the end of word i+j to the start of word i
            v = done[j:] - REPEAT_PENALTY
            q = first[:len(words) - j]
            g = v > nd[q]
            nd[q[g]] = v[g]
            b[q[g]] = (last[j:] + 1)[g]
        d = nd + em[t]
        back[t] = b
    s = S - 1 if d[S - 1] > d[S - 2] else S - 2
    path = [s]
    for t in range(n - 1, 0, -1):
        s = back[t, s]
        path.append(s)

    out, prev = [], None
    for t, s in enumerate(reversed(path)):
        if s % 2 == 0 or owner[s // 2] < 0:
            continue
        w = int(owner[s // 2])
        if not out or out[-1]["index"] != w or s < prev:
            out.append({"index": w, "start": (f0 + t) * FRAME, "p": []})
        out[-1]["end"] = (f0 + t + 1) * FRAME
        out[-1]["p"].append(em[t, s])
        prev = s
    for o in out:
        o["confidence"] = round(float(np.exp(np.mean(o.pop("p")))), 2)
    return out
