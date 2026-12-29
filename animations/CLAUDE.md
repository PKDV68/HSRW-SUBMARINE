# Isurus video series: notes for Claude Code

Manim CE 0.19 explainer videos about the Isurus human-powered submarine (HSRW Submarine Team, STT 2027 at Haslar). Pablo (chief engineer) owns this. See README.md for setup.

**Structure (Pablo, 28 Dec 2026):** exactly eight episodes, one per line of Prof. Megill's list "Physics of Submarining", same order, similar length. Three bonus videos follow as 9 to 11 (tow point, five events, race day; Pablo, 29 Dec 2026). Do not add more; put new material into the episode of its topic. The first version (11 episodes) is archived in `series11/`.

## Workflow
- Iterate one scene at a time: `python build.py --scene <Scene> -q low` (renders and opens it). Pablo can watch the preview and give feedback directly.
- Before calling a change done, look at it: grab stills at about 30 %, 60 % and 90 % of each changed scene (`ffmpeg -ss <t> -i <mp4> -frames:v 1 x.png`) and check for overlapping or clipped text, labels on top of lines, and anything outside the 16:9 frame.
- Final renders: `python build.py` (1080p60, music, thumbnails, descriptions). Full series takes roughly 45–60 min.
- Website: the episodes are self-hosted at hsrwsubmarine.de/videos (`../videos/`, no YouTube, so no cookies). After a final build, `python build.py --publish` copies them there as `ep1.mp4`… with fast start, plus `ep1.webp` posters. It also writes `../videos/episodes.json` (lengths, chapters, texts from `episodes.py`); then run `python ../tools/build_videos.py`, commit and push `main`.

## Facts and numbers
- Every number on screen must come from `data*.json` (exported from `../sim/engine.js`) or from a team document (e.g. D47 tow-point calcs, the 26 Nov trim estimate). Never invent values. If something is an estimate, say so on screen.
- The model is uncalibrated (flooded-hull drag allowance, rudder turning gain, pilot power are guesses). Results are framed as predictions to confirm in the pool.
- Ep 7: the hull lift uses NACA RM A51C14 (Hopkins 1951), linear part, bare round hull; the Munk moment is ideal-flow theory (an upper bound; real flow weakens it). It says so on screen; keep that caveat.
- Known honest corrections already in the videos: propeller pitch changes events by only 1–2 % (cadence absorbs it); BG is 20.2 mm from the trim ledger v4 (`ledger6.json`), 5 mm was the first estimate of 26 Nov.
- In a turn the forward mass (`mTurn` = `mLong`) counts, never `mLat`. The turning gain `g_t` is a guess: always show both 2 (guess) and 1 (hull adds nothing).
- Ep 6 tilt is the balance of plane moment and weight/buoyancy only; the hull's own moment is left out and the episode says so.
- Ep 4 blade formula uses the B3-50 blade area and counts lift as thrust (flow tilt left out). Drag is `D`, speed is `u`, as on the slide.
- `python verify.py` recalculates the key numbers without the engine. Add a check there whenever a new number goes on screen.

## Style
- Black background, LaTeX (Computer Modern) for all text and maths. No `Text()`/Pango.
- Series colours (validated for colour-blind separation on black, all pairs): thrust/peak `#338ced` (blue), resistance `#e76624` (orange), mass/water/sustained `#00a888` (aqua), muted text `#8a8a8a`, warnings `YELLOW`, danger `#ff5a3c`. Never use colour alone: label lines directly.
- Minimum on-screen text size: `font_size=27` for notes, 30+ for anything important.
- Live readouts: numbers in one left-aligned column, units on the baseline with `glue(unit, number)` from `common.py` (a degree sign sits tight and top-aligned).
- One-line captions: use `one(text, size, color)` or `note(...)` from `common.py`; plain `Tex` wraps at LaTeX's page width.
- Label lines directly at their ends, not with a legend block.
- Branding: `build.py` adds the corner mark (team logo + hsrwsubmarine.de), the moving "Animation by Pablo De Villota" credit and file metadata in the music pass, and every end card carries "Created by Pablo De Villota for the HSRW Submarine Team". Keep the bottom-right corner and the top-right edge free of content.
- Audio: `build.py` normalises every episode to -18 LUFS (loudnorm), so levels match across the series.
- Chapter header pattern: `chapter(scene, "Part N", title)`; episode title: `episode_title(scene, n, subtitle)`; every episode starts with `Sting` and ends with its `EndN` card (next topic).

## Gotchas
- `ImageMobject.set_opacity()` overwrites the PNG's transparency (the whole rectangle appears). Use `FadeIn`/`FadeOut` on images instead.
- Pillow must stay < 11 and PyAV < 14 for Manim 0.19.
- `always_redraw` objects with `DecimalNumber`: re-attach unit labels with an updater so they don't drift.
- All files import `common.py`: run Manim from this folder.

## Git
- Every commit and PR shows Pablo as the only author (`PABLO <pablo.villota.hafen@gmail.com>`). No Claude co-author, session, or "Generated with" lines.
- Pushing to `main` deploys the website (this folder is excluded from the upload). Don't commit `media/` or `out/`.

## Ideas not done yet
- Voiceover: Pablo narrates, or use the `manim-voiceover` plugin (recorder or TTS) and sync scenes to the audio.
- Vertical 9:16 cuts for Instagram, German version.
