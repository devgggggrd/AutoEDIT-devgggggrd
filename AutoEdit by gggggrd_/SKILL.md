---
name: autoedit
description: Edit short vertical selling videos (TikTok / Reels / Shorts, Thai affiliate style) from raw phone footage. Use when someone sends footage or a Google Drive link and asks to cut, edit or "ตัดคลิป", add zoom, transitions, captions/subtitles, hook text, icons or sound effects, or to write a talk-to-camera script for a product clip.
---

# AutoEdit by gggggrd_

Turns raw phone clips (talk to camera + product demo + screen recordings) into a fast,
tight 30–45 s vertical clip: cut silences, punch-in zooms, zoom-blur transitions, yellow
label boxes, Thai subtitles all the way through, Flaticon icons, Mixkit sound effects.

All scripts are in `scripts/` next to this file. Style rules: `references/style.md`.
A full worked plan: `examples/plan_example.json`.

## Rules (from the person who made this skill)
- Do only what was asked. If something is unclear, ask first; never guess.
- Never change parts you were not asked to change.
- Before saying "done", check the result and say what you checked.
- Sound effects and icons only from websites (Mixkit, Flaticon, Pixabay). Never synthesize sounds.
- Speak to the person in their language (Thai by default).

## 0. Setup (once per machine)
```bash
bash scripts/setup.sh
```
Installs/checks ffmpeg (needs `ass` and `zscale` filters), faster-whisper, gdown, Pillow,
the Kanit font, Flaticon UIcons, and the default Mixkit sounds into `~/.autoedit`.
If a step fails, tell the person what is missing; do not work around it silently.

## 1. Get the footage
- Drive link (file or folder shared "anyone with the link"): `bash scripts/fetch.sh "<link>" <new-empty-dir>`
- Files over ~30 MB often cannot be uploaded to a chat: suggest Google Drive, short separate shots, or 1080p 30 fps.
- Ask which script/plan the footage follows if it is not obvious.

## 2. Look and listen
```bash
python3 scripts/probe.py <footage-dir> <work-dir>/sheets      # length, size, HDR, contact sheets
python3 scripts/transcribe.py <footage-dir>/*.MOV --out <work-dir>/transcripts.json
```
- Open every contact sheet image and look at it. Note what each clip shows and when.
- Whisper misspells Thai (e.g. "คุก" for "ฮุก", "ยนต์" for "นิดๆ"). Fix words using the
  script and the on-screen action. List every word you are unsure of and ask the person.
- A long demo clip: make a 1-per-second sheet and pick only moments where the product is
  fully inside the frame (not cut at an edge) and no hand blocks it. Check edges on a
  bigger frame before you trust a pick. If no moment is clean, say so and suggest a reshoot
  with the camera further back.
- Copyrighted video on a screen in the shot (cartoons, films): ask whether to blur and mute it.

## 3. Write the plan (JSON)
Copy `examples/plan_example.json` next to the footage and edit it:
- `audio`: the speech ranges to keep, in order. Trim to the words (use silences + word times),
  cut dead air and repeated/mistaken lines (keep the corrected take).
- `video`: pictures over that audio. Their total length must equal the audio length exactly
  (the renderer stops if not). Use B-roll pieces (`demo`, screen recording) over speech that
  describes them. Fields: `z0`/`z1` zoom start/end, `ramp` for a fast zoom into a point,
  `anchor` [x,y] (0–1) = the point that stays still while zooming (face ≈ [0.5,0.42]),
  `tin`/`tout` = zoom-blur transition at the start/end of the piece (use at topic changes).
- `labels`: yellow boxes at the top; first one `"style":"Hook"`. Optional `icon` name.
- `subs`: subtitles `[source, start, end, text]` covering every spoken line.
- `icons`: free-placed icons, e.g. an arrow pointing to the bottom-left cart.
- `sfx`: whoosh on transitions, pop on labels, ding on the price (Mixkit ids). More sounds:
  `bash scripts/sfx.sh <mixkit-id>` (ids from https://mixkit.co/free-sound-effects/<category>/).
- Times: `["<source>", t]` (a time inside a kept audio range), `["out", t]`, `["piece", n]`.
- Icons: `python3 scripts/icon.py <uicons-name> ...` (names from https://www.flaticon.com/uicons).

## 4. Render and check
```bash
python3 scripts/render.py plan.json
python3 scripts/check.py final.mp4
```
- Open the `_check.jpg` sheet and look: text overlaps, Thai tone marks present, zoom keeps
  the face/product in frame, blur covers what it must, icons in place.
- Loudness about -14 LUFS, peak below -1 dBFS (the renderer normalizes).
- You cannot hear the audio: tell the person to check sound-effect volume and lip sync.
- Send the file as a first draft and list what you did, what you checked, and what they
  should check (uncertain subtitle words, prices, claims).

## Known pitfalls (all handled by the scripts; keep them in mind if you change them)
- iPhone HDR (HLG) footage looks washed out unless tone-mapped to BT.709 (`render.py` does it).
- `ffmpeg drawtext` drops stacked Thai tone marks (ซื้อ → ซือ): use ASS subtitles (libass).
- `scale` with `eval=frame` + `crop` anchors zooms to the top-left: use `zoompan` (as `render.py`).
- ffprobe csv output can carry a trailing comma: parse carefully.

## Licensing to tell the person
- Mixkit sound effects: free sound effects license; check the terms at https://mixkit.co/license/ before posting.
- Flaticon UIcons: free only with credit, e.g. caption line "Icons: Uicons by Flaticon".
- Pixabay blocks automated downloads; if the person wants a Pixabay sound, ask them to download it and send the file.
- Kanit font: SIL Open Font License.
