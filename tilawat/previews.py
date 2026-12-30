"""Small pictures of every template for the app, from an example without a recording. Run again after changing a template."""
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

from PIL import Image

from . import quran
from .audio import FFMPEG
from .config import CACHE, ROOT
from .progress import track

OUT = ROOT / "tilawat/ui/previews"
EXAMPLE = CACHE / "example"
READER = "اسم القارئ"
LATER = {"old_stone": 1.4, "rose_domes": 1.4, "olive_branch": 1.4}  # seconds: their lines break elsewhere, and would be caught while they appear


def example():
    """A folder like a finished recording, with silence and evenly spaced words. Returns a good second for the wide pictures."""
    (EXAMPLE / "shorts").mkdir(parents=True, exist_ok=True)
    words, t = [], 0.5
    for a in range(58, 102):
        for s, a, n, u, _ in quran.ayah(12, a):
            words.append({"text": u, "type": "quran", "surah": s, "ayah": a, "word": n, "start": t, "end": t + 0.6, "confidence": 1, "repeat": False})
            t += 0.6
        t += 0.6
    (EXAMPLE / "words.json").write_text(json.dumps({"riwayah": "hafs", "duration": t, "words": words}), encoding="utf-8")
    (EXAMPLE / "video.yaml").write_text(f"template: purple_gold\nreciter: {READER}\nname: example\n", encoding="utf-8")
    (EXAMPLE / "shorts/short.yaml").write_text(f'ayahs: "12:101"\ntemplate: moonlit\nreciter: {READER}\nphrases:\n  101: [6, 10, 13, 18, 20]\n', encoding="utf-8")
    subprocess.run([FFMPEG, "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", str(t), str(EXAMPLE / "quran-only.mp3")], check=True)
    return round(next(w["start"] for w in words if w["ayah"] == 66 and w["word"] == 8), 1)


def one(job):
    kind, name, at = job
    if kind == "wide":
        made, args = EXAMPLE / f"videos/still-{name}-{at:g}.png", ["render", str(EXAMPLE), "--still", str(at)]
    else:
        made, args = EXAMPLE / f"videos/short-{name}-4.png", ["short", str(EXAMPLE / "shorts/short.yaml"), "--still", "4"]
    subprocess.run([sys.executable, "-m", "tilawat", *args, "--template", name], check=True, cwd=ROOT, stdout=subprocess.DEVNULL)
    with Image.open(made) as im:
        im.convert("RGB").resize((640, 360) if kind == "wide" else (360, 640), Image.LANCZOS).save(OUT / f"{name}.jpg", quality=82, optimize=True, progressive=True)
    made.unlink()


def make(only=None):
    from .render import compile_engine
    compile_engine()
    OUT.mkdir(parents=True, exist_ok=True)
    at = example()
    jobs = [(kind, t[0], round(at + LATER.get(t[0], 0), 1)) for kind, ts in json.loads((ROOT / "tilawat/data/templates.json").read_text(encoding="utf-8")).items() for t in ts if only in (None, t[0])]
    with ThreadPoolExecutor(3) as pool:
        for _ in track("previews", pool.map(one, jobs), len(jobs)):
            pass
