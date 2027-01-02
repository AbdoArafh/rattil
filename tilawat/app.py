"""Rattil, the desktop app: a small web server for this computer only, and a window that shows it.

The server holds no logic of its own. Every long step is a command of the tool in its own process, so that it can be stopped,
and its progress comes back as lines of JSON (see progress.py).
"""
import json
import os
import re
import secrets
import shutil
import signal
import subprocess
import sys
import threading
import time
import webbrowser
from datetime import date
from functools import cache
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, quote, unquote, urlsplit

import numpy as np
import yaml

from . import audio, auto, quran, riwayat, short, sound
from .config import CACHE, FRAME, MODELS, ROOT

UI = ROOT / "tilawat/ui"
RECORDINGS = Path(os.environ.get("RATTIL_RECORDINGS", ROOT / "recordings"))
TOKEN = secrets.token_urlsafe(24)
TYPES = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8", ".svg": "image/svg+xml",
         ".woff2": "font/woff2", ".ttf": "font/ttf", ".jpg": "image/jpeg", ".png": "image/png", ".mp3": "audio/mpeg", ".mp4": "video/mp4", ".json": "application/json"}
# Usual time of each stage, as a part of the length of the recording. Only the proportions matter: the time left follows the real speed.
COST = {"listen": 0.11, "find": 0.012, "words": 0.035, "check": 0.09, "echo": 0.16, "noise": 0.03, "render": 0.33, "sample": 0.004, "draw": 0.01}
BUSY = threading.Lock()


class Refused(Exception):
    """Something the user can put right. code is a text of the interface."""


class Job:
    """One task: a list of commands, run in order"""

    def __init__(self, recording, what, steps, target=""):
        self.recording, self.what, self.target = recording, what, target
        self.steps = steps  # [(arguments, [(stage, the name it reports, cost)])]
        self.stages = [s for _, group in steps for s in group]
        self.done, self.part, self.state, self.log, self.process = 0, 0.0, "running", [], None
        self.started = time.monotonic()
        self.stopped = None

    def run(self):
        env = os.environ | {"RATTIL_PROGRESS": "1", "PYTHONUNBUFFERED": "1", "PYTHONIOENCODING": "utf-8"}
        base = 0
        try:
            for args, group in self.steps:
                if self.state != "running":
                    return
                self.process = subprocess.Popen([sys.executable, "-m", "tilawat", *map(str, args)], cwd=ROOT, env=env, start_new_session=True,
                                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
                names = [n for _, n, _ in group]
                for line in self.process.stdout:
                    try:
                        p = json.loads(line) if line.startswith('{"step"') else None
                    except ValueError:
                        p = None
                    if not p:
                        self.log = [*self.log[-30:], line.rstrip()]
                    elif p["step"] in names[max(0, self.done - base):]:
                        i = base + names.index(p["step"], max(0, self.done - base))
                        if i > self.done or p["part"] > self.part:
                            self.done, self.part = i, p["part"]
                if self.process.wait() and self.state == "running":
                    self.state = "failed"
                    return
                base += len(group)
                self.done, self.part = base, 0.0
            if self.state == "running":
                self.state = "done"
        except OSError as e:
            self.log.append(str(e))
            self.state = "failed"
        finally:
            self.stopped = time.monotonic()

    def stop(self):
        if self.state == "running":
            self.state = "stopped"
            if self.process and self.process.poll() is None:
                os.killpg(self.process.pid, signal.SIGTERM)

    def view(self):
        total = sum(c for *_, c in self.stages)
        got = sum(c for *_, c in self.stages[:self.done]) + (self.stages[self.done][2] * self.part if self.done < len(self.stages) else 0)
        whole = 1.0 if self.state == "done" else min(got / total, 0.995)
        spent = (self.stopped or time.monotonic()) - self.started
        left = spent * (1 - whole) / whole if whole > 0.012 and spent > 5 else None
        return {"recording": self.recording, "what": self.what, "target": self.target, "state": self.state, "part": round(whole, 4), "spent": round(spent), "left": left and round(left),
                "stages": [s for s, *_ in self.stages], "stage": min(self.done, len(self.stages) - 1), "log": self.log[-8:] if self.state == "failed" else []}


job = None


def start(recording, what, steps, target=""):
    global job
    with BUSY:
        if job and job.state == "running":
            raise Refused("busy")
        job = Job(recording, what, steps, target)
        threading.Thread(target=job.run, daemon=True).start()
    return job.view()


def folder(name):
    if name not in {p.name for p in RECORDINGS.iterdir() if p.is_dir()}:
        raise Refused("missing")
    return RECORDINGS / name


def read(path, how=json.loads):
    return how(path.read_text(encoding="utf-8")) if path.exists() else None


def passages(contents):
    """[{surah, from, to}] after al-Fatiha, from plan items"""
    out = []
    for item in contents:
        if re.fullmatch(r"(?!1:)\d+:\d+(-\d+)?", item):
            s, r = item.split(":")
            a, _, b = r.partition("-")
            if out and out[-1]["surah"] == int(s) and out[-1]["to"] + 1 == int(a):
                out[-1]["to"] = int(b or a)
            else:
                out.append({"surah": int(s), "from": int(a), "to": int(b or a)})
    return out


def alone(words, a):
    """When a short of only this ayah starts and ends: the reciter may have said it more than once"""
    try:
        said = short.pick(words, f"{a['surah']}:{a['ayah']}")[1]
    except SystemExit:
        return [a["start"], a["end"]]
    return [said[0]["start"], said[-1]["end"]]


def summary(path):
    """What the list of recordings shows"""
    plan, look, note = read(path / "plan.yaml", yaml.safe_load), read(path / "review.json"), read(path / "rattil.json") or {}
    contents = [c for k in plan["keep"] for c in k["content"]] if plan else [c for x in look["segments"] if x["keep"] for c in x.get("content", [])] if look else []
    built = (path / "words.json").exists() and (path / "quran-only.mp3").exists()
    stale = built and look and (path / "review.json").stat().st_mtime > (path / "words.json").stat().st_mtime
    return {"id": path.name, "passages": passages(contents), "title": note.get("title", ""), "state": "ready" if built and not stale else "review" if look else "new",
            "riwayah": (plan or look or note).get("riwayah", "hafs"), "changed": (path / "original.mp3").stat().st_mtime}


def listing():
    if not RECORDINGS.exists():
        return []
    return sorted((summary(p) for p in RECORDINGS.iterdir() if (p / "original.mp3").exists()), key=lambda r: -r["changed"])


@cache
def shape(path, _stamp, size=1200):
    """The loudness of a sound as numbers from 0 to 100, for drawing it"""
    db = audio.loudness(audio.load(path))
    low = audio.quiet_level(db) - 4
    db = ((db - low) / max(np.percentile(db, 99.5) - low, 1)).clip(0, 1)
    edges = np.linspace(0, len(db), size + 1).astype(int)
    return [int(100 * db[a:max(b, a + 1)].mean()) for a, b in zip(edges, edges[1:])], round(len(db) * FRAME, 2)


def edge_words(content, riwayah):
    """The first and last words of a passage, to recognise it by"""
    try:
        w = [x[3] for x in quran.words(content, riwayah) if x[0]]
    except (ValueError, KeyError, IndexError):
        return None
    return [" ".join(w[:5]), " ".join(w[-4:])] if len(w) > 9 else [" ".join(w), ""]


def details(name):
    path = folder(name)
    out = summary(path)
    look, cfg, words = auto.openings(read(path / "review.json")), read(path / "video.yaml", yaml.safe_load) or {}, read(path / "words.json")
    src = path / "original.mp3"
    out["shape"], out["duration"] = shape(src, src.stat().st_mtime)
    out["video"] = {"reciter": cfg.get("reciter", ""), "template": cfg.get("template", ""), "sound": cfg.get("sound") or ("original" if cfg else "")}
    if look:
        out["segments"], out["repeats"] = look["segments"], look.get("repeats", [])
        for x in out["segments"]:
            if x["kind"] in ("quran", "fatiha"):
                x["words"] = edge_words(x["content"], look["riwayah"])
    elif words:  # planned by hand or by an agent: shown, but not changed here
        out["kept"] = [[s["source_start"], s["source_end"]] for s in words["segments"]]
    if words and out["state"] == "ready":
        out["length"] = words["duration"]
        ayahs, before, written = {}, [], set()
        for w in words["words"]:
            if w["type"] == "quran" and w["ayah"] < 1:  # said before the surah: goes with its first ayah, as in short.pick
                before.append(w)
            elif w["type"] == "quran":
                if before and (w["surah"], w["ayah"]) == (before[-1]["surah"], 1) and (w["surah"], 1) not in ayahs:
                    ayahs[w["surah"], 1] = {"surah": w["surah"], "ayah": 1, "start": before[0]["start"], "text": [b["text"] for b in before if not b["repeat"]]}
                before = []
                a = ayahs.setdefault((w["surah"], w["ayah"]), {"surah": w["surah"], "ayah": w["ayah"], "start": w["start"], "text": []})
                a["end"] = w["end"]
                if (w["surah"], w["ayah"], w["word"]) not in written:  # "repeat" is not enough: it starts anew in each kept part
                    a["text"].append(w["text"])
                written.add((w["surah"], w["ayah"], w["word"]))
        out["ayahs"] = [a | {"text": " ".join(a["text"]), "alone": alone(words, a)} for a in ayahs.values()]
        code = audio.sha256(path / "quran-only.mp3")[:16]
        out["samples"] = (CACHE / f"{code}-sample-strong-{sound.VERSION}.mp3").exists()
        out["cleaned"] = [k for k in sound.SOUNDS if not sound.SOUNDS[k] or (CACHE / f"{code}-{k}-{sound.VERSION}.mp3").exists()]
        clips = {p.stem: yaml.safe_load(p.read_text(encoding="utf-8"))["ayahs"] for p in (path / "shorts").glob("*.yaml")}
        made = sorted((path / "videos").glob("*.mp4"), key=lambda p: -p.stat().st_mtime)
        out["videos"] = [{"file": p.name, "size": p.stat().st_size, "made": p.stat().st_mtime,
                          "ayahs": next((a for s, a in sorted(clips.items(), key=lambda c: -len(c[0])) if p.stem == s or p.stem.startswith(s + "-")), None)}
                         for p in made if not p.name.startswith(("sample", "."))]
    return out


def add(name, stream, size, riwayah):
    """Take in a sound or video file and start listening to it"""
    if riwayah not in riwayat.TITLES:
        raise Refused("missing")
    if job and job.state == "running":
        raise Refused("busy")
    if shutil.disk_usage(ROOT).free < size * 3 + 500e6:
        raise Refused("disk")
    CACHE.mkdir(exist_ok=True)
    got = CACHE / f"incoming-{secrets.token_hex(4)}"
    try:
        with open(got, "wb") as f:
            while size:
                block = stream.read(min(size, 1 << 20))
                if not block:
                    raise Refused("upload")
                f.write(block)
                size -= len(block)
        made = got.with_suffix(".mp3")
        info = subprocess.run([audio.FFMPEG, "-i", str(got)], capture_output=True, text=True, errors="replace").stderr
        codec = re.search(r"Audio: (\w+)", info)
        if not codec:
            raise Refused("sound")
        args = ["-c:a", "copy"] if codec[1] == "mp3" else ["-b:a", "192k"]
        if subprocess.run([audio.FFMPEG, "-v", "error", "-y", "-i", str(got), "-map", "0:a:0", *args, "-map_metadata", "-1", "-f", "mp3", str(made)], capture_output=True).returncode:
            raise Refused("sound")
        RECORDINGS.mkdir(exist_ok=True)
        base, n = date.today().isoformat(), 1
        while (path := RECORDINGS / (base if n == 1 else f"{base}-{n}")).exists():
            n += 1
        path.mkdir()
        shutil.move(made, path / "original.mp3")
        (path / "rattil.json").write_text(json.dumps({"title": re.sub(r"\.\w{2,4}$", "", name)[:80], "riwayah": riwayah}, ensure_ascii=False) + "\n", encoding="utf-8")
    finally:
        got.unlink(missing_ok=True)
        got.with_suffix(".mp3").unlink(missing_ok=True)
    listen(path.name, riwayah)
    return {"id": path.name}


def seconds(path):
    return shape(path, path.stat().st_mtime)[1]


def stages(size, *names):
    return [(n, "listen" if n == "check" else n, COST[n] * max(size, 20)) for n in names]


def listen(name, riwayah):
    path = folder(name)
    if (path / "plan.yaml").exists() and not (path / "review.json").exists():
        raise Refused("approved")
    return start(name, "listen", [(["review", path, "--riwayah", riwayah], stages(seconds(path / "original.mp3"), "listen", "find", "words"))])


def choose(name, body):
    """Save the answers of the review"""
    path = folder(name)
    info = auto.openings(read(path / "review.json"))
    if not info or len(body["segments"]) != len(info["segments"]) or len(body["repeats"]) != len(info["repeats"]):
        raise Refused("missing")
    at = 0.0
    for x, y in zip(info["segments"], body["segments"]):
        a, b = float(y["from"]), float(y["to"])
        if abs(a - x["from"]) + abs(b - x["to"]) > 0.001 and not at - 0.01 <= a < b <= info["duration"] + 0.01:
            raise Refused("order")
        x["from"], x["to"], x["keep"] = round(a, 2), round(b, 2), bool(y["keep"]) and bool(x.get("content"))
        at = b
    for x, y in zip(info["repeats"], body["repeats"]):
        x["cut"] = bool(y["cut"]) and x["whole"]
    if not auto.keep(info):
        raise Refused("nothing")
    auto.save(path, info)


def build(name):
    path = folder(name)
    size = seconds(path / "original.mp3")
    return start(name, "build", [(["plan", path], []), (["build", path], stages(size, "words")), (["verify", path], stages(size, "check"))])


def set_video(path, **values):
    """Change settings in video.yaml and leave its other lines and comments alone"""
    file = path / "video.yaml"
    text = file.read_text(encoding="utf-8") if file.exists() else ""
    old = yaml.safe_load(text) or {}
    for k, v in values.items():
        if old.get(k) == v:
            continue
        line = f"{k}: {json.dumps(v, ensure_ascii=False)}"
        text = re.sub(rf"(?m)^{k}:.*$", lambda _: line, text) if k in old else text + line + "\n"
    file.write_text(text, encoding="utf-8")


def video(name, body):
    path = folder(name)
    kind, template, kind_of_sound, still = body["kind"], body["template"], body["sound"], body.get("still")
    if template not in [t[0] for t in templates()[kind]] or kind_of_sound not in sound.SOUNDS:
        raise Refused("missing")
    words = read(path / "words.json")
    reciter = " ".join(str(body.get("reciter", "")).split())[:60]
    if not reciter and not still:
        raise Refused("reciter")
    old = read(path / "video.yaml", yaml.safe_load) or {}
    first = next(w for w in words["words"] if w["surah"] and w["surah"] != 1) if any(w["surah"] and w["surah"] != 1 for w in words["words"]) else words["words"][0]
    set_video(path, reciter=reciter, sound=kind_of_sound, **({} if "template" in old else {"template": template if kind == "wide" else "blue_minarets"}),
              **({} if "name" in old else {"name": f"surah-{first['surah']}"}))
    size = words["duration"]
    if kind == "wide":
        args = ["render", path, "--template", template]
        made = f"full-{template}.mp4"
        at = min(first["start"] + 6, size - 1)
        picture = f"still-{template}-{at:g}.png"
    else:
        m = re.fullmatch(r"(\d+):(\d+)-(\d+)", body["ayahs"])
        if not m:
            raise Refused("missing")
        ref = body["ayahs"] if m[2] != m[3] else f"{m[1]}:{m[2]}"
        try:
            _, said, _, _ = short.pick(words, ref)
        except SystemExit:
            raise Refused("ayahs") from None
        (path / "shorts").mkdir(exist_ok=True)
        stem = "-".join(m.groups() if m[2] != m[3] else m.groups()[:2])
        file = path / f"shorts/{stem}.yaml"
        file.write_text(f'ayahs: "{ref}"\ntemplate: {template}\nreciter: {json.dumps(reciter, ensure_ascii=False)}\n', encoding="utf-8")
        args = ["short", file, "--template", template]
        made, at, size = f"{stem}-{template}.mp4", 4, said[-1]["end"] - said[0]["start"] + 2
        picture = f"{stem}-{template}-4.png"
    if still:
        return start(name, "still", [([*args, "--still", f"{at:g}"], stages(size, "draw"))], picture)
    code = audio.sha256(path / "quran-only.mp3")[:16]
    clean = [] if not sound.SOUNDS[kind_of_sound] or (CACHE / f"{code}-{kind_of_sound}-{sound.VERSION}.mp3").exists() else stages(words["duration"], "echo", "noise")
    return start(name, kind, [([*args, "--sound", kind_of_sound], clean + [("render", "render", COST["render"] * size * (1 if kind == "wide" else 3))])], made)


@cache
def templates():
    return json.loads((ROOT / "tilawat/data/templates.json").read_text(encoding="utf-8"))


def reveal(path):
    """Open a file in its usual program, or a folder in the file manager"""
    subprocess.Popen(["open" if sys.platform == "darwin" else "xdg-open", str(path)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)


def about():
    return {"recordings": listing(), "templates": templates(), "riwayat": list(riwayat.TITLES), "job": job and job.view(),
            "surahs": [[s["name"], s["transliteration"]] for s in quran.uthmani()],
            "clean": any((MODELS / n).exists() for n in [sound.DEEP_FILTER.get((sys.platform, sound.platform.machine()), "-")])}


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *_):
        pass

    def answer(self, body, code=200, kind="application/json", **headers):
        body = json.dumps(body, ensure_ascii=False).encode() if not isinstance(body, bytes) else body
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        for k, v in headers.items():
            self.send_header(k.replace("_", "-"), v)
        self.end_headers()
        self.wfile.write(body)

    def allowed(self):
        """Only our own window: other programs and web pages do not know the token, and a page of another address is refused"""
        if self.headers.get("Host", "") != "127.0.0.1:%d" % self.server.server_port:
            return False
        return f"rattil={TOKEN}" in (self.headers.get("Cookie") or "").split("; ")

    def file(self, path, inside, name=None):
        path = path.resolve()
        if not path.is_relative_to(inside.resolve()) or not path.is_file():
            return self.answer({"error": "missing"}, 404)
        size, a, b = path.stat().st_size, 0, None
        m = re.fullmatch(r"bytes=(\d*)-(\d*)", self.headers.get("Range", ""))
        if m and (m[1] or m[2]):
            a, b = (int(m[1]), int(m[2]) if m[2] else size - 1) if m[1] else (max(0, size - int(m[2])), size - 1)
            if a >= size:
                return self.answer({}, 416, Content_Range=f"bytes */{size}")
        end = min(size - 1 if b is None else b, size - 1)
        self.send_response(200 if b is None else 206)
        self.send_header("Content-Type", TYPES.get(path.suffix, "application/octet-stream"))
        self.send_header("Content-Length", str(end - a + 1))
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Cache-Control", "no-cache")
        if b is not None:
            self.send_header("Content-Range", f"bytes {a}-{end}/{size}")
        self.end_headers()
        with open(path, "rb") as f:
            f.seek(a)
            left = end - a + 1
            while left and (block := f.read(min(left, 1 << 18))):
                self.wfile.write(block)
                left -= len(block)

    def do_GET(self):
        url = urlsplit(self.path)
        parts = [unquote(p) for p in url.path.strip("/").split("/")]
        try:
            if parts[0] == "open" and parse_qs(url.query).get("key") == [TOKEN]:  # the first page, which gives the window its key
                return self.answer(b"", 303, Location="/", Set_Cookie=f"rattil={TOKEN}; HttpOnly; SameSite=Strict; Path=/")
            if not self.allowed():
                return self.answer({"error": "refused"}, 403)
            match parts:
                case [""]:
                    return self.file(UI / "index.html", UI)
                case ["ui", *rest]:
                    return self.file(UI.joinpath(*rest), UI)
                case ["font", ("hafs" | "warsh" | "duri-kisai") as r]:
                    return self.file(MODELS / riwayat.FONTS[r], MODELS)
                case ["api", "about"]:
                    return self.answer(about())
                case ["api", "job"]:
                    return self.answer(job and job.view())
                case ["api", "recording", name]:
                    return self.answer(details(name))
                case ["media", name, "sample", kind] if kind in sound.SOUNDS:
                    code = audio.sha256(folder(name) / "quran-only.mp3")[:16]
                    return self.file(CACHE / f"{code}-sample-{kind}-{sound.VERSION}.mp3", CACHE)
                case ["media", name, *rest]:
                    return self.file(folder(name).joinpath(*rest), folder(name))
            self.answer({"error": "missing"}, 404)
        except Refused as e:
            self.answer({"error": str(e)}, 409)
        except (BrokenPipeError, ConnectionResetError):
            self.close_connection = True

    def do_POST(self):
        url = urlsplit(self.path)
        parts, size = [unquote(p) for p in url.path.strip("/").split("/")], int(self.headers.get("Content-Length") or 0)
        try:
            if not self.allowed() or self.headers.get("X-Rattil") != "1":
                self.close_connection = True
                return self.answer({"error": "refused"}, 403)
            if parts == ["api", "add"]:
                q = parse_qs(url.query)
                self.close_connection = True  # an upload that is refused is not read to its end
                return self.answer(add(q["name"][0], self.rfile, size, q["riwayah"][0]))
            body = json.loads(self.rfile.read(size) or b"{}")
            match parts:
                case ["api", "stop"]:
                    if job:
                        job.stop()
                    return self.answer({})
                case ["api", "listen", name]:
                    return self.answer(listen(name, body["riwayah"]))
                case ["api", "choose", name]:
                    choose(name, body)
                    return self.answer({})
                case ["api", "build", name]:
                    choose(name, body)
                    return self.answer(build(name))
                case ["api", "samples", name]:
                    return self.answer(start(name, "samples", [(["sound", folder(name)], stages(60, "echo", "noise") * 2)]))
                case ["api", "video", name]:
                    return self.answer(video(name, body))
                case ["api", "reveal", name]:
                    path = folder(name) / "videos"
                    if body.get("file"):
                        path = next((p for p in path.glob("*.mp4") if p.name == body["file"]), path)
                    reveal(path)
                    return self.answer({})
            self.answer({"error": "missing"}, 404)
        except Refused as e:
            self.answer({"error": str(e)}, 409)
        except (KeyError, ValueError, TypeError):
            self.answer({"error": "missing"}, 400)
        except (BrokenPipeError, ConnectionResetError):
            self.close_connection = True


def main(browser=False):
    missing = [n for n in ("quran-json.tgz", "small-1.onnx") if not (MODELS / n).exists()]
    if missing:
        raise SystemExit("some files are missing: run ./setup.sh first")
    server = ThreadingHTTPServer(("127.0.0.1", int(os.environ.get("RATTIL_PORT", 0))), Handler)
    server.daemon_threads = True
    url = f"http://127.0.0.1:{server.server_port}/open?key={quote(TOKEN)}"
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        if not browser:
            env = os.environ | {"RATTIL_URL": url, "RATTIL_STORE": str(CACHE / "window"), "RATTIL_ICON": str(UI / "icon.png")}
            window = subprocess.run([sys.executable, "-m", "tilawat.window"], cwd=ROOT, env=env, stderr=subprocess.PIPE, text=True, errors="replace")
            if window.returncode == 0:
                return
            print("The window could not open, so Rattil uses your web browser instead.\n" + "\n".join(window.stderr.strip().splitlines()[-3:]))
        print("Rattil is open in your web browser. Press Ctrl+C here to close it.\n" + url)
        if os.environ.get("RATTIL_QUIET") != "1":
            webbrowser.open(url)
        while True:
            time.sleep(3600)
    except KeyboardInterrupt:
        pass
    finally:
        if job:
            job.stop()
