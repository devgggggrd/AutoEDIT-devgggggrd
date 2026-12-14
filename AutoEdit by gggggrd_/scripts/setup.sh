#!/bin/bash
# Install what AutoEdit needs. Safe to run more than once.
# Linux (Debian/Ubuntu) and macOS (Homebrew). Windows: use WSL.
set -e
HOME_DIR="${AUTOEDIT_HOME:-$HOME/.autoedit}"
mkdir -p "$HOME_DIR/sfx" "$HOME_DIR/icons"

if ! command -v ffmpeg >/dev/null; then
  if command -v apt-get >/dev/null; then sudo apt-get update && sudo apt-get install -y ffmpeg fonts-thai-tlwg
  elif command -v brew >/dev/null; then brew install ffmpeg
  else echo "Please install ffmpeg (with libass and zscale) yourself"; exit 1; fi
fi
ffmpeg -hide_banner -filters 2>/dev/null | grep -q " zscale " || echo "WARNING: ffmpeg has no zscale filter: HDR video from iPhone will look washed out"
ffmpeg -hide_banner -filters 2>/dev/null | grep -q " ass " || echo "WARNING: ffmpeg has no ass filter: Thai text cannot be drawn"

python3 -m pip install -q --upgrade faster-whisper gdown pillow numpy

# Kanit font (SIL Open Font License)
if [ "$(uname)" = "Darwin" ]; then F="$HOME/Library/Fonts"; else F="${AUTOEDIT_FONTS:-$HOME/.local/share/fonts/kanit}"; fi
mkdir -p "$F"
for w in Regular Bold ExtraBold Black; do
  [ -f "$F/Kanit-$w.ttf" ] || curl -fsSL -o "$F/Kanit-$w.ttf" "https://raw.githubusercontent.com/google/fonts/main/ofl/kanit/Kanit-$w.ttf"
done
command -v fc-cache >/dev/null && fc-cache -f >/dev/null 2>&1 || true
echo "Kanit fonts in: $F   (set AUTOEDIT_FONTS to this folder if it is not /usr/share/fonts/truetype/kanit)"

# Flaticon UIcons (free with credit: "Icons: Uicons by Flaticon")
if [ ! -d "$HOME_DIR/uicons" ]; then
  T=$(mktemp -d); (cd "$T" && npm pack -s @flaticon/flaticon-uicons >/dev/null && tar xzf flaticon-flaticon-uicons-*.tgz && mv package "$HOME_DIR/uicons"); rm -rf "$T"
fi

# Default sound effects from Mixkit (free license): whoosh, pop, ding
for id in 1491 2358 2864; do
  [ -f "$HOME_DIR/sfx/$id.mp3" ] || curl -fsSL -o "$HOME_DIR/sfx/$id.mp3" "https://assets.mixkit.co/active_storage/sfx/$id/$id-preview.mp3"
done
echo "AutoEdit ready: $HOME_DIR"
