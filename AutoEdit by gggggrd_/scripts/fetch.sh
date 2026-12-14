#!/bin/bash
# Download a Google Drive file or folder link ("anyone with the link") into a new folder.
# Usage: fetch.sh <drive-link> <out-dir>
set -e
URL="$1"; OUT="$2"
[ -n "$URL" ] && [ -n "$OUT" ] || { echo "usage: fetch.sh <drive-link> <out-dir>"; exit 1; }
mkdir -p "$OUT"; cd "$OUT"
if [[ "$URL" == *"/folders/"* ]]; then gdown --folder "$URL" -O .
else ID=$(echo "$URL" | sed -E 's#.*/d/([^/]+).*#\1#; s#.*[?&]id=([^&]+).*#\1#'); gdown "$ID"; fi
ls -la
