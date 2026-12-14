#!/usr/bin/env python3
"""List every video in a folder (length, size, HDR, audio) and make a timestamped
contact sheet per file so an AI can look at the footage.

Usage: probe.py <footage-dir> <out-dir> [--every 1.0]
"""
import argparse, glob, json, os, subprocess

ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("out"); ap.add_argument("--every", type=float, default=1.0)
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
fonts = glob.glob("/usr/share/fonts/**/*.ttf", recursive=True) + glob.glob(os.path.expanduser("~/.local/share/fonts/**/*.ttf"), recursive=True)
fontfile = fonts[0] if fonts else ""
for f in sorted(os.listdir(a.src)):
    p = os.path.join(a.src, f)
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "format=duration:stream=codec_type,width,height,color_transfer:stream_side_data=rotation",
                        "-of", "json", p], capture_output=True, text=True)
    if r.returncode: continue
    info = json.loads(r.stdout)
    v = [s for s in info.get("streams", []) if s.get("codec_type") == "video"]
    if not v: continue
    v = v[0]; dur = float(info["format"]["duration"])
    rot = next((sd.get("rotation") for sd in v.get("side_data_list", []) if "rotation" in sd), 0)
    w, h = v["width"], v["height"]
    if rot in (90, -90, 270, -270): w, h = h, w
    hdr = v.get("color_transfer") in ("arib-std-b67", "smpte2084")
    na = sum(1 for s in info["streams"] if s.get("codec_type") == "audio")
    n = max(1, int(dur / a.every))
    cols = min(n, 12); rows = (n + cols - 1) // cols
    sheet = os.path.join(a.out, os.path.splitext(f)[0] + "_sheet.jpg")
    dt = f",drawtext=fontfile='{fontfile}':text='%{{pts\\:flt}}':x=4:y=4:fontsize=18:fontcolor=red" if fontfile else ""
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p, "-vf",
                    f"fps=1/{a.every},scale=160:-1{dt},tile={cols}x{rows}", "-frames:v", "1", sheet])
    print(f"{f}: {dur:.2f}s {w}x{h} {'HDR' if hdr else 'SDR'} audio_tracks={na} sheet={sheet}")
