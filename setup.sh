#!/usr/bin/env bash
# Installs everything inside this folder (.venv, models) and adds Rattil to the applications. For Linux.
# Safe to run again. PYTHON=... uses another Python, --no-menu leaves the applications alone, --no-app adds nothing for the app,
# --exact uses a pinned FFmpeg, for the same bytes on every computer. RATTIL_RECORDINGS=... is another folder for the recordings.
set -euo pipefail
cd "$(dirname "$0")"
menu=1 app=1 exact=0
for a in "$@"; do case "$a" in --no-menu) menu=0 ;; --no-app) app=0 menu=0 ;; --exact) exact=1 ;; *) echo "unknown option $a" >&2; exit 2 ;; esac; done
say() { printf '\n\033[1m%s\033[0m\n' "$*"; }
stop() { printf '\n%s\n' "$*" >&2; exit 1; }

system="$(uname -s)-$(uname -m)"
[ "${system%%-*}" != Darwin ] || [ "${RATTIL_TRY_MAC:-}" = 1 ] || stop "macOS is not supported yet."
case "$system" in
  Linux-x86_64 | Linux-aarch64 | Darwin-arm64) ;;
  Darwin-x86_64) stop "Macs with an Intel processor are not supported: the speech program has no version for them." ;;
  *) stop "Only Linux is supported, not $system." ;;
esac

say "1/4  Checking this computer"
good() { "$1" -c 'import sys, venv, ensurepip; sys.exit(not (3, 12) <= sys.version_info[:2] <= (3, 14))' 2>/dev/null; }
python=""
for p in ${PYTHON:-python3.13 python3.14 python3.12 python3}; do
  if command -v "$p" >/dev/null && good "$p"; then python="$p"; break; fi
done
if [ -z "$python" ]; then
  if [ "${system%%-*}" = Darwin ]; then stop "Python 3.12, 3.13 or 3.14 is needed. Get it from https://www.python.org/downloads/ and run this again."
  elif command -v apt-get >/dev/null; then stop "Python 3.12 or newer is needed, with venv. Run:  sudo apt install python3-venv   and then this again."
  else stop "Python 3.12, 3.13 or 3.14 is needed, with venv. Install it and run this again."; fi
fi
if [ "${system%%-*}" = Darwin ]; then
  xcode-select -p >/dev/null 2>&1 || { xcode-select --install 2>/dev/null || true; stop "Apple's command line tools are needed. Accept the window that opened, wait until it ends, then run this again."; }
elif ! command -v g++ >/dev/null; then
  if command -v apt-get >/dev/null; then stop "A C++ compiler is needed. Run:  sudo apt install g++   and then this again."
  elif command -v dnf >/dev/null; then stop "A C++ compiler is needed. Run:  sudo dnf install gcc-c++   and then this again."
  elif command -v pacman >/dev/null; then stop "A C++ compiler is needed. Run:  sudo pacman -S gcc   and then this again."
  else stop "A C++ compiler (g++) is needed. Install it and run this again."; fi
fi
# Installed it is about 0.8 GB, and videos need room too
free=$(df -Pk . | awk 'NR==2 {print int($4 / 1048576)}')
[ -f models/small-1.onnx ] || [ "$free" -ge 2 ] || stop "2 GB of free disk is needed, and there is $free GB."
echo "$("$python" --version), $system, $free GB free"

say "2/4  Installing the programs"
[ -x .venv/bin/python ] || "$python" -m venv .venv
.venv/bin/python -m pip install --disable-pip-version-check --no-cache-dir -r requirements.txt
# FFmpeg: the computer's own one is used when it can make mp3 and H.264
encoders=" $(ffmpeg -hide_banner -encoders 2>/dev/null | awk '{print $2}' | tr '\n' ' ') "
if [ "$exact" = 0 ] && [[ "$encoders" == *" libx264 "* && "$encoders" == *" libmp3lame "* && "$encoders" == *" aac "* ]]; then echo "Using your FFmpeg: $(command -v ffmpeg)"
else .venv/bin/python -m pip install --disable-pip-version-check --no-cache-dir -r requirements-ffmpeg.txt; fi

say "3/4  Downloading the speech model, the Quran texts and the fonts"
.venv/bin/python -m tilawat fetch || {
  [ $? = 3 ] || exit 1
  echo "Making the speech model from the original instead. This downloads 1.3 GB, and keeps 0.4 GB."
  .venv/bin/python -m pip install --disable-pip-version-check --no-cache-dir -q -r requirements-model.txt
  .venv/bin/python -m tilawat make-model
  .venv/bin/python -m tilawat fetch
}

say "4/4  Preparing the video engine"
.venv/bin/python -c 'from tilawat.render import compile_engine; compile_engine()' &
engine=$! seconds=0
if [ -t 1 ]; then  # nothing says how far a compiler is, so show that it works
  while kill -0 "$engine" 2>/dev/null; do printf '\rworking, usually under a minute: %d s ' "$seconds"; sleep 1; seconds=$((seconds + 1)); done
  printf '\r%-50s\r' ''
fi
wait "$engine"

if [ "$menu" = 1 ]; then
  here="$(pwd)"
  if [ "${system%%-*}" = Darwin ]; then
    to="$HOME/Applications/Rattil.app/Contents"
    mkdir -p "$to/MacOS"
    printf '%s\n' '<?xml version="1.0" encoding="UTF-8"?><plist version="1.0"><dict><key>CFBundleName</key><string>Rattil</string><key>CFBundleIdentifier</key><string>app.rattil</string><key>CFBundleExecutable</key><string>rattil</string><key>CFBundlePackageType</key><string>APPL</string></dict></plist>' > "$to/Info.plist"
    printf '#!/bin/sh\nexec %q\n' "$here/rattil" > "$to/MacOS/rattil"
    chmod +x "$to/MacOS/rattil"
  else
    to="${XDG_DATA_HOME:-$HOME/.local/share}/applications"
    mkdir -p "$to"
    printf '[Desktop Entry]\nType=Application\nName=Rattil\nName[ar]=رتّل\nComment=Quran videos from prayer recordings\nComment[ar]=فيديوهات قرآنية من تسجيلات الصلاة\nExec=%s"%s"\nIcon=%s\nCategories=AudioVideo;\n' "${RATTIL_RECORDINGS:+env \"RATTIL_RECORDINGS=$RATTIL_RECORDINGS\" }" "$here/rattil" "$here/tilawat/ui/icon.png" > "$to/rattil.desktop"
  fi
fi

say "Done."
if [ "$app" = 1 ] && ! .venv/bin/python -m tilawat.window --check; then
  echo "Rattil will open in your web browser. For a window of its own, install Chromium, Chrome, Brave or Edge."
fi
if [ "$app" = 1 ]; then echo "Open Rattil (رتّل) from your applications, or run  ./rattil"; fi
