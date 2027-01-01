"""Back up the finished videos of a recording as a GitHub release, each with a clear file name and an Arabic title.
Running it again replaces only the videos that changed."""
import hashlib
import json
import subprocess
from urllib.parse import quote

import yaml

from . import lines, quran, riwayat

DIGITS = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")


def gh(path, *args, method="GET"):
    r = subprocess.run(["gh", "api", "-X", method, path, *args], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"GitHub refused {method} {path.split('?')[0]}: {(r.stdout + r.stderr).strip()[:400]}")
    return json.loads(r.stdout) if r.stdout.strip() else None


def passage(s, a, b, riwayah):
    last = riwayat.warsh_text()[0]["surahs"][s - 1]["ayah_count"] if riwayah == "warsh" else len(quran.uthmani()[s - 1]["verses"])
    num = lambda n: str(n).translate(DIGITS)
    where = "كاملة" if (a, b) == (1, last) else f"الآية {num(a)}" if a == b else f"الآيات من {num(a)} إلى {num(b)}"
    return f"{lines.surah_title(s)} {where}"


def videos(folder):
    """[(file, name to download it as, title)] of the finished videos. Samples and trials are left out."""
    info, cfg = (json.loads((folder / "words.json").read_text(encoding="utf-8")), yaml.safe_load((folder / "video.yaml").read_text(encoding="utf-8")))
    riwayah = info.get("riwayah", "hafs")
    ayahs = sorted({(w["surah"], w["ayah"]) for w in info["words"] if w["surah"] and w["surah"] != 1 and w["ayah"] > 0})
    if len({s for s, _ in ayahs}) != 1:
        raise SystemExit("only recordings with one surah after al-Fatiha are supported")
    s, a, b = ayahs[0][0], ayahs[0][1], ayahs[-1][1]
    by = " | ".join(x for x in (cfg.get("reciter"), riwayat.TITLES[riwayah]) if x)
    main, base = passage(s, a, b, riwayah), f"{cfg['name']}-{a}-{b}"
    out = [(folder / "videos/full.mp4", f"{base}-full.mp4", f"{main} | {by}"),
           (folder / "videos/full-mushaf.mp4", f"{base}-full-lossless.mp4", f"{main} | {by} | نسخة بلا فقد")]
    for f in sorted((folder / "shorts").glob("*.yaml")):
        s1, r = yaml.safe_load(f.read_text(encoding="utf-8"))["ayahs"].split(":")
        a1, _, b1 = r.partition("-")
        out.append((folder / f"videos/{f.stem}.mp4", f"{cfg['name']}-{r}-short.mp4", f"{passage(int(s1), int(a1), int(b1 or a1), riwayah)} | {by} | مقطع قصير"))
    return f"{main} | {by}", out


def release(folder, dry=False):
    title, files = videos(folder)
    print(title)
    for f, name, label in files:
        if not f.exists():
            raise SystemExit(f"{f} is missing: render it first")
        print(f"  {name}  {f.stat().st_size / 1e6:.0f} MB  {label}")
    if dry:
        return
    url = subprocess.run(["git", "-C", str(folder), "remote", "get-url", "origin"], capture_output=True, text=True, check=True).stdout.strip()
    repo = "/".join(url.removesuffix(".git").replace(":", "/").split("/")[-2:])
    tag = folder.resolve().name
    found = [r for r in gh(f"repos/{repo}/releases?per_page=100") if r["tag_name"] == tag]
    rel = found[0] if found else gh(f"repos/{repo}/releases", "-f", f"tag_name={tag}", "-f", f"name={title}", method="POST")
    there = {x["name"]: x for x in gh(f"repos/{repo}/releases/{rel['id']}/assets?per_page=100")}
    for f, name, label in files:
        with f.open("rb") as h:
            digest = "sha256:" + hashlib.file_digest(h, "sha256").hexdigest()
        old = there.get(name)
        if old and old.get("digest") == digest:
            print("already there", name)
            continue
        if old:
            gh(f"repos/{repo}/releases/assets/{old['id']}", method="DELETE")
        new = gh(f"https://uploads.github.com/repos/{repo}/releases/{rel['id']}/assets?name={quote(name)}&label={quote(label)}",
                 "-H", "Content-Type: video/mp4", "--input", str(f), method="POST")
        if new["size"] != f.stat().st_size or new.get("digest", digest) != digest:
            raise SystemExit(f"{name} did not arrive whole")
        print("uploaded", name)
    print(rel["html_url"])
