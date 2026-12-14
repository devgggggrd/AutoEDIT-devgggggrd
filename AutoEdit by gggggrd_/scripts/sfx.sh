#!/bin/bash
# Download a Mixkit sound effect by its number into ~/.autoedit/sfx/<id>.mp3
# Find numbers on https://mixkit.co/free-sound-effects/<category>/ (e.g. whoosh, pop, ding)
set -e
HOME_DIR="${AUTOEDIT_HOME:-$HOME/.autoedit}"; mkdir -p "$HOME_DIR/sfx"
for id in "$@"; do
  curl -fsSL -o "$HOME_DIR/sfx/$id.mp3" "https://assets.mixkit.co/active_storage/sfx/$id/$id-preview.mp3" && echo "saved $HOME_DIR/sfx/$id.mp3"
done
