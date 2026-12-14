#!/usr/bin/env python3
"""Check a finished edit: format, length, loudness, and a contact sheet every 0.5 s
to look at (text overlap, Thai tone marks, zoom framing, blur, icons).

Usage: check.py final.mp4
"""
import glob, re, subprocess, sys
p = sys.argv[1]
print(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height,r_frame_rate,color_transfer",
                      "-of", "compact", p], capture_output=True, text=True).stdout)
e = subprocess.run(["ffmpeg", "-i", p, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
I = re.findall(r"I:\s+(-?[0-9.]+) LUFS", e); pk = re.findall(r"Peak:\s+(-?[0-9.]+) dBFS", e)
print(f"loudness {I[-1] if I else '?'} LUFS (aim about -14), peak {pk[-1] if pk else '?'} dBFS (keep below -1)")
fonts = glob.glob("/usr/share/fonts/**/*.ttf", recursive=True)
dt = f",drawtext=fontfile='{fonts[0]}':text='%{{pts\\:flt}}':x=4:y=4:fontsize=18:fontcolor=red" if fonts else ""
sheet = re.sub(r"\.[^.]+$", "", p) + "_check.jpg"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p, "-vf", f"fps=2,scale=180:-1{dt},tile=15x5", "-frames:v", "1", sheet])
print("sheet:", sheet)
