#!/usr/bin/env python3
"""Render Flaticon UIcons (solid rounded) to yellow PNGs with a black outline.

Usage: icon.py shopping-cart arrow-down-left thumbs-up fire-flame-curved badge-percent
Names: see https://www.flaticon.com/uicons (the part after "fi-sr-").
Output: ~/.autoedit/icons/<name>.png
License: free with credit "Icons: Uicons by Flaticon" (put it in the post caption).
"""
import glob, os, re, sys
from PIL import Image, ImageDraw, ImageFont

HOME = os.path.expanduser(os.environ.get("AUTOEDIT_HOME", "~/.autoedit"))
css_dir = os.path.join(HOME, "uicons", "css")
css = open(os.path.join(css_dir, "solid", "rounded.css")).read()
font_file = sorted(glob.glob(os.path.join(css_dir, "uicons-solid-rounded-*.woff")))[0]
font = ImageFont.truetype(font_file, 200)
color = tuple(int(os.environ.get("ICON_COLOR", "FFE100")[i:i + 2], 16) for i in (0, 2, 4))
os.makedirs(os.path.join(HOME, "icons"), exist_ok=True)
for name in sys.argv[1:]:
    m = re.search(r"\.fi-sr-" + re.escape(name) + r':before\{content:"\\([0-9a-f]+)"\}', css)
    if not m:
        print(f"not found: {name}"); continue
    im = Image.new("RGBA", (260, 260), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((130, 130), chr(int(m.group(1), 16)), font=font, fill=color + (255,),
                            anchor="mm", stroke_width=10, stroke_fill=(0, 0, 0, 255))
    out = os.path.join(HOME, "icons", f"{name}.png")
    im.crop(im.getbbox()).save(out)
    print("saved", out)
