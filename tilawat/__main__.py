import argparse
import os
from pathlib import Path

for k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):  # the tool runs several processes, so one thread in each is fastest
    os.environ.setdefault(k, "1")

if __name__ == "__main__":
    p = argparse.ArgumentParser(prog="tilawat")
    p.add_argument("step", choices=["app", "fetch", "analyze", "review", "plan", "build", "verify", "sound", "render", "short", "release", "previews", "make-model"])
    p.add_argument("folder", nargs="?", type=Path, help="such as recordings/2026-12-30, or for a short, its file in recordings/<name>/shorts")
    p.add_argument("--from", dest="start", type=float, default=0, help="render: first second")
    p.add_argument("--to", type=float, help="render: last second")
    p.add_argument("--still", type=float, help="render, short: one image at this second")
    p.add_argument("--template", help="render, short: try another template without changing the file")
    p.add_argument("--crf", type=int, help="render: compression instead of the template's own; 0 is lossless, higher is smaller")
    p.add_argument("--font", choices=["madina", "hafs"], help="render, short: Quran font for this run")
    p.add_argument("--labels", choices=["amiri", "ruqaa", "kufi", "gulzar"], help="render, short: font of the surah, reciter and riwayah instead of the template's own")
    p.add_argument("--sound", choices=["original", "clean", "strong"], help="render, short: the sound instead of the one in video.yaml. clean takes the wind away, strong more of it")
    p.add_argument("--riwayah", default="hafs", help="review: hafs, warsh or duri-kisai")
    p.add_argument("--browser", action="store_true", help="app: open it in the web browser instead of its own window")
    p.add_argument("--dry-run", action="store_true", help="release: only show the names and titles")
    p.add_argument("--no-model", action="store_true", help="fetch: only the fonts and texts, enough for videos")
    a = p.parse_args()
    if a.step == "fetch":
        from .model import fetch
        fetch(not a.no_model)
    elif a.step == "make-model":
        from .model import make_small
        make_small()
    elif a.step == "app":
        from .app import main
        main(a.browser)
    elif a.step == "previews":
        from .previews import make
        make(a.template)
    elif not a.folder:
        p.error("this step needs a recording folder")
    elif a.step == "analyze":
        from .analyze import analyze
        analyze(a.folder)
    elif a.step == "review":
        from .auto import review
        review(a.folder, a.riwayah)
    elif a.step == "plan":
        from .auto import plan
        plan(a.folder)
    elif a.step == "sound":
        from .sound import sample
        print(*sample(a.folder).values(), sep="\n")
    elif a.step == "build":
        from .build import build
        build(a.folder)
    elif a.step == "render":
        from .render import render
        render(a.folder, a.start, a.to, a.still, a.template, a.crf, a.font, a.labels, a.sound)
    elif a.step == "short":
        from .short import short
        short(a.folder, a.still, a.template, a.font, a.labels, a.sound)
    elif a.step == "release":
        from .release import release
        release(a.folder, a.dry_run)
    else:
        from .verify import verify
        raise SystemExit(not verify(a.folder))
