#!/usr/bin/env python3
"""Render a vertical TikTok-style edit from a plan JSON.

Usage: python3 render.py plan.json [--out final.mp4]

The plan says which source ranges to keep (audio), what picture to show over them
(video pieces, with zoom and zoom-blur transitions), and the text, icons and sound
effects to add. See ../examples/plan_example.json and ../SKILL.md.
"""
import argparse, json, os, subprocess, sys

HOME = os.path.expanduser(os.environ.get("AUTOEDIT_HOME", "~/.autoedit"))
FONT_DIR = os.environ.get("AUTOEDIT_FONTS") or next(
    (d for d in [os.path.expanduser("~/.local/share/fonts/kanit"), os.path.expanduser("~/Library/Fonts"),
                 "/usr/share/fonts/truetype/kanit"] if os.path.exists(os.path.join(d, "Kanit-ExtraBold.ttf"))),
    "/usr/share/fonts/truetype/kanit")
W_OUT, H_OUT = 1080, 1920


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        print(" ".join(cmd)); print(r.stderr[-3000:]); sys.exit(1)
    return r.stdout


def probe_transfer(path):
    out = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
               "stream=color_transfer", "-of", "default=nw=1:nk=1", path])
    return out.strip().splitlines()[0].strip(" ,") if out.strip() else ""


def tonemap_chain(path):
    """iPhone video is usually HDR (HLG / PQ). Without tone mapping it looks washed out."""
    tr = probe_transfer(path)
    if tr in ("arib-std-b67", "smpte2084"):
        return ("zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,"
                "tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,")
    return ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    plan = json.load(open(args.plan))
    base = os.path.dirname(os.path.abspath(args.plan))
    work = os.path.join(base, plan.get("work_dir", "autoedit_build"))
    os.makedirs(work, exist_ok=True)
    out_path = args.out or os.path.join(base, plan.get("output", "final.mp4"))
    FPS = plan.get("fps", 30)
    TR = plan.get("transition_len", 0.15)

    def q(t): return round(t * FPS) / FPS

    SRC = {k: (v if os.path.isabs(v) else os.path.join(base, v)) for k, v in plan["sources"].items()}

    # ---- audio: the kept ranges, in output order ----
    A = [(s, q(a), q(b)) for s, a, b in plan["audio"]]
    AOFF, o = [], 0.0
    for s, a, b in A:
        AOFF.append(o); o += b - a
    ATOT = o

    def t2o(src, t):
        for (s, a, b), off in zip(A, AOFF):
            if s == src and a - 0.06 <= t <= b + 0.06:
                return off + min(max(t, a), b) - a
        raise ValueError(f"time {t} of '{src}' is not inside any kept audio range")

    # ---- video pieces ----
    V = []
    for p in plan["video"]:
        V.append(dict(p, **{"in": q(p["in"]), "out": q(p["out"])}))
    VTOT = sum(p["out"] - p["in"] for p in V)
    print(f"video {VTOT:.3f}s  audio {ATOT:.3f}s")
    if abs(VTOT - ATOT) > 0.02:
        sys.exit(f"video and audio lengths differ by {VTOT - ATOT:+.3f}s: make the video pieces cover the audio exactly")

    vstarts, ot = [], 0.0
    for p in V:
        vstarts.append(ot); ot += p["out"] - p["in"]

    def tref(r):
        """time reference -> output seconds: ["SRC", t] | ["out", t] | ["piece", n] | ["end"]"""
        if r[0] == "out": return float(r[1])
        if r[0] == "piece": return vstarts[int(r[1])]
        if r[0] == "end": return VTOT
        return t2o(r[0], float(r[1]))

    parts = []
    tm_cache = {}
    for i, p in enumerate(V):
        d = p["out"] - p["in"]
        src = SRC[p["src"]]
        if src not in tm_cache: tm_cache[src] = tonemap_chain(src)
        T = f"(in/{FPS})"
        fx, fy = p.get("anchor", [0.5, 0.42])
        if "ramp" in p:  # zoom from 1 to `to`, starting at `at`, over `dur`
            r = p["ramp"]
            z = f"(1+({r['to']}-1)*pow(min(max(({T}-{r['at']})/{r['dur']},0),1),0.6))"
        else:
            z0, z1 = p.get("z0", 1.0), p.get("z1", p.get("z0", 1.0))
            z = f"({z0}+({z1}-{z0})*min({T}/{d},1))"
        w = "1"
        if p.get("tout"): w += f"*(1+0.35*pow(min(max(({T}-{d - TR})/{TR},0),1),2))"
        if p.get("tin"): w += f"*(1+0.35*pow(min(max(1-{T}/{TR},0),1),2))"
        z = f"({z}*{w})"
        fit_y = p.get("fit_y", 0.5)  # where to crop vertically when the source is taller than 9:16
        vf = (f"{tm_cache[src]}fps={FPS},"
              f"scale={W_OUT}:{H_OUT}:force_original_aspect_ratio=increase,setsar=1,"
              f"crop={W_OUT}:{H_OUT}:(in_w-{W_OUT})/2:(in_h-{H_OUT})*{fit_y},"
              f"scale={W_OUT * 2}:{H_OUT * 2}:flags=bicubic,"
              f"zoompan=z='{z}':x='iw*{fx:.4f}-iw*{fx:.4f}/zoom':y='ih*{fy:.4f}-ih*{fy:.4f}/zoom'"
              f":d=1:s={W_OUT}x{H_OUT}:fps={FPS}")
        en = []
        if p.get("tin"): en.append(f"lt(t,{TR})")
        if p.get("tout"): en.append(f"gt(t,{d - TR})")
        if en: vf += f",boxblur=8:1:enable='{'+'.join(en)}'"
        vf += ",format=yuv420p"
        part = os.path.join(work, f"p{i:02d}.mp4")
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{p['in']}", "-t", f"{d}", "-i", src, "-vf", vf,
             "-frames:v", str(round(d * FPS)), "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
             "-r", str(FPS), part])
        parts.append(part)
        print(f"  piece {i:2d} {p['src']} {p['in']:.2f}-{p['out']:.2f}")

    lst = os.path.join(work, "list.txt")
    with open(lst, "w") as f:
        for p in parts: f.write(f"file '{p}'\n")
    video = os.path.join(work, "video.mp4")
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", video])

    # ---- voice ----
    ins, fc = [], ""
    srcs = sorted(set(s for s, _, _ in A))
    for s in srcs: ins += ["-i", SRC[s]]
    for i, (s, a, b) in enumerate(A):
        k = srcs.index(s); d = b - a
        fc += (f"[{k}:a:0]atrim={a}:{b},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,"
               f"afade=t=in:d=0.02,afade=t=out:st={d - 0.03}:d=0.03[a{i}];")
    fc += "".join(f"[a{i}]" for i in range(len(A))) + f"concat=n={len(A)}:v=0:a=1[a]"
    voice = os.path.join(work, "voice.wav")
    run(["ffmpeg", "-y", "-v", "error"] + ins + ["-filter_complex", fc, "-map", "[a]", voice])

    # ---- labels, subtitles ----
    labels = [(tref(l["from"]), tref(l["to"]), l["text"], l.get("style", "Label"), l.get("icon")) for l in plan.get("labels", [])]
    subs = [(tref([s[0], s[1]]), tref([s[0], s[2]]), s[3]) for s in plan.get("subs", [])]

    # ---- sound effects ----
    sfx_cfg = plan.get("sfx", {})
    lib = {k: (os.path.join(HOME, "sfx", v["file"]), v.get("gain", -10), v.get("peak", 0.0), v.get("max_len"))
           for k, v in sfx_cfg.get("library", {}).items()}
    events = []
    trans = [vstarts[i] for i, p in enumerate(V) if p.get("tin")]
    if "whoosh" in lib and sfx_cfg.get("whoosh_on_transitions", True):
        events += [("whoosh", t) for t in trans]
    if "pop" in lib and sfx_cfg.get("pop_on_labels", True):
        events += [("pop", a) for a, _, _, _, _ in labels]
    for e in sfx_cfg.get("extra", []):
        events.append((e["sound"], tref(e["at"])))
    inputs = ["-i", voice]
    fc = ""
    for i, (name, t) in enumerate(events):
        f, g, pk, mx = lib[name]
        inputs += ["-i", f]
        dly = int(max(0, t - pk) * 1000)
        extra = f",atrim=0:{mx},afade=t=out:st={mx - 0.3}:d=0.3" if mx else ""
        fc += f"[{i + 1}:a]aformat=sample_rates=48000:channel_layouts=stereo{extra},volume={g}dB,adelay={dly}|{dly}[s{i}];"
    fc += "[0:a]" + "".join(f"[s{i}]" for i in range(len(events))) + \
          f"amix=inputs={len(events) + 1}:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]"
    mix = os.path.join(work, "mix.wav")
    run(["ffmpeg", "-y", "-v", "error"] + inputs + ["-filter_complex", fc, "-map", "[a]", mix])

    # ---- ASS (Thai text needs libass shaping; ffmpeg drawtext drops stacked tone marks) ----
    def ts(t):
        t = max(0, t); return f"0:{int(t // 60):02d}:{t % 60:05.2f}"
    font = plan.get("font", "Kanit ExtraBold")
    ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W_OUT}
PlayResY: {H_OUT}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Hook,{font},130,&H00000000,&H00000000,&H0000E1FF,&H0000E1FF,0,0,0,0,100,100,0,0,3,22,0,8,40,40,330,1
Style: Label,{font},108,&H00000000,&H00000000,&H0000E1FF,&H0000E1FF,0,0,0,0,100,100,0,0,3,18,0,8,60,60,300,1
Style: Sub,{font},96,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,8,0,2,60,60,560,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    pop_in = r"{\fscx70\fscy70\t(0,110,\fscx108\fscy108)\t(110,190,\fscx100\fscy100)}"
    for a, b, txt, st, _ in labels:
        ass += f"Dialogue: 1,{ts(a)},{ts(b)},{st},,0,0,0,,{pop_in}{txt}\n"
    for a, b, txt in subs:
        ass += f"Dialogue: 0,{ts(a)},{ts(b)},Sub,,0,0,0,,{txt}\n"
    ass_path = os.path.join(work, "text.ass")
    open(ass_path, "w").write(ass)

    # ---- icons: one above each label that names one, plus free-placed ones ----
    icons = [(ic, a, b, 470, 120, 140) for a, b, _, _, ic in labels if ic]
    for ic in plan.get("icons", []):
        icons.append((ic["name"], tref(ic["from"]), tref(ic["to"]), ic["x"], ic["y"], ic.get("w", 140)))
    inputs = ["-i", video, "-i", mix]
    fc = f"[0:v]ass={ass_path}:fontsdir={FONT_DIR}[v0];"
    for i, (name, a, b, x, y, w) in enumerate(icons):
        png = os.path.join(HOME, "icons", f"{name}.png")
        if not os.path.exists(png):
            sys.exit(f"icon {png} missing: run scripts/icon.py {name}")
        inputs += ["-loop", "1", "-i", png]
        fc += f"[{i + 2}:v]scale={w}:-1,format=rgba[ic{i}];"
        fc += (f"[v{i}][ic{i}]overlay=x={x}:y='{y}+8*sin(2*PI*2*(t-{a:.3f}))'"
               f":enable='between(t,{a:.3f},{b:.3f})':shortest=1[v{i + 1}];")
    fc = fc.rstrip(";")
    run(["ffmpeg", "-y", "-v", "error"] + inputs + ["-filter_complex", fc, "-map", f"[v{len(icons)}]", "-map", "1:a",
         "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
         "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv",
         "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", f"{VTOT:.3f}", out_path])
    print("transitions at", [round(t, 2) for t in trans])
    print("wrote", out_path)


if __name__ == "__main__":
    main()
