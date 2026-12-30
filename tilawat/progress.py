"""Progress of long steps: a bar in the terminal, or lines of JSON for the app (RATTIL_PROGRESS=1)."""
import json
import os
import sys
import time

FOR_APP = os.environ.get("RATTIL_PROGRESS") == "1"
_last = [None, 0.0]


def report(step, done, total=1.0, note=""):
    """step is a short name such as "listen"; done and total are any numbers; note is only for the terminal"""
    part, now = min(1.0, done / total) if total else 0.0, time.monotonic()
    if _last[0] == step and part < 1 and now - _last[1] < 0.2:
        return
    _last[:] = [step, now]
    if FOR_APP:
        print(json.dumps({"step": step, "part": round(part, 4)}), flush=True)
    elif sys.stderr.isatty():
        n = round(part * 30)
        print(f"\r{step:<10} [{'#' * n}{'.' * (30 - n)}] {part:4.0%}  {note:<40}", end="\n" if part == 1 else "", file=sys.stderr, flush=True)


def track(step, items, total):
    """Pass items through and report how many are done"""
    report(step, 0, total)
    for i, x in enumerate(items, 1):
        yield x
        report(step, i, total)
