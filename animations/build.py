"""Build the Isurus video series: render scenes, stitch episodes, add music, thumbnails and YouTube descriptions.

  python build.py                 # everything, final quality (1080p60)
  python build.py -q low          # quick 480p15 check of everything
  python build.py -e 3            # only episode 3
  python build.py --scene E8Torque -q low   # one scene, then open it
  python build.py --no-music      # silent episodes only
  python build.py --publish       # after a final build: copy episodes + posters to ../videos/ for the website

Run from this folder. Output: out/ (episodes, silent/, thumbnails, descriptions)."""
import argparse
import platform
import subprocess
import sys
from pathlib import Path

from episodes import MAIN, SERIES, TRAILER, name

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"

STING = ("sting.py", "Sting")
EPISODES = {0: (TRAILER[0], [STING] + [("trailer.py", s) for s in TRAILER[1]] + [("sting.py", "EndCard")])}
for _n, (_, _scenes, *_rest) in SERIES.items():
    EPISODES[_n] = (name(_n), [STING] + [(f"ep{_n}.py", s) for s, _ in _scenes] + [("sting.py", f"End{_n}")])
MUSIC = {0: (0, 3), 1: (-2, 42), 2: (4, 49), 3: (-4, 56), 4: (1, 63), 5: (3, 35), 6: (-5, 28), 7: (-3, 14), 8: (2, 21), 9: (-1, 84), 10: (4, 70), 11: (0, 77)}   # (transpose, seed) per episode
QUALITY = {"low": (["-ql"], "480p15"), "hd": (["--resolution", "1920,1080", "--frame_rate", "30"], "1080p30"),
           "final": (["--resolution", "1920,1080", "--frame_rate", "60"], "1080p60")}


EXPORTS = ("export.js", "export2.js", "export5.js", "export7.js", "export8.js", "export9.js", "export11.js", "export12.js")
CREATOR = "Pablo De Villota"


def lm_font(name):
    """Latin Modern, the same face as the Manim text. Found through TeX (Windows, macOS, Linux); escaped for ffmpeg's drawtext."""
    for d in ("/usr/share/texmf/fonts/opentype/public/lm", "/usr/share/texlive/texmf-dist/fonts/opentype/public/lm"):
        if (Path(d) / name).exists():
            return f"{d}/{name}"
    try:
        p = subprocess.check_output(["kpsewhich", name], text=True).strip()
    except (OSError, subprocess.CalledProcessError):
        p = ""
    if not p:
        sys.exit(f"Font {name} not found: install the TeX package 'lm' (MiKTeX console, Packages, lm)")
    return p.replace("\\", "/").replace(":", r"\:")


FRAME = (1920, 1080)
MARK_BOX = (1540, 990, 1920, 1080)                     # corner mark, px in a 1080p frame: x0, y0, x1, y1
SPOTS = [("w-tw-40", "34", (1440, 20, 1890, 84)), ("40", "h-th-40", (30, 990, 480, 1060)),
         ("w-tw-40", "h/2-th/2", (1440, 505, 1890, 575)), ("w/2-tw/2", "34", (730, 20, 1190, 84))]


def occupancy(f, fps=4):
    """When is a part of the picture in use? Returns used(box, t0, t1), measured on the silent video."""
    import numpy as np
    w, h = 480, 270
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-vf", f"fps={fps},scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                         check=True, capture_output=True).stdout
    v = np.frombuffer(raw, np.uint8).reshape(-1, h, w)

    def used(box, t0, t1):
        x0, y0, x1, y1 = (int(q * r) for q, r in zip(box, (w / FRAME[0], h / FRAME[1]) * 2))
        return bool((v[max(0, int(t0 * fps)):int(t1 * fps) + 2, y0:y1, x0:x1] > 45).any())
    return used


def free_spans(used, box, t0, t1, step=0.5, shortest=3.0):
    spans, t, start = [], t0, None
    while t < t1:
        if used(box, t - 0.25, t + step + 0.25):
            if start is not None and t - start >= shortest:
                spans.append((start, t))
            start = None
        elif start is None:
            start = t
        t += step
    if start is not None and t1 - start >= shortest:
        spans.append((start, t1))
    return spans


def brand_filter(dur, used):
    """Corner mark (team logo + site) and a credit that turns up in different places, so a clip keeps its origin.
    Both only appear where the picture is empty, so they never cover a caption or a curve."""
    def fade(alpha, spans, d=0.5):
        return f"{alpha}*(" + "+".join(f"between(t,{x:.2f},{y:.2f})*min(1,min((t-{x:.2f})/{d},({y:.2f}-t)/{d}))" for x, y in spans) + ")"

    def txt(text, x, y, size, alpha, spans, font="lmroman10-regular.otf"):
        return (f"drawtext=fontfile='{lm_font(font)}':text='{text}':fontcolor=white:fontsize={size}"
                f":x={x}:y={y}:alpha='{fade(alpha, spans)}'")
    mark = free_spans(used, MARK_BOX, 6, dur - 6) or [(6, 9)]
    en = "+".join(f"between(t,{x + 0.25:.2f},{y - 0.25:.2f})" for x, y in mark)
    f = ["[2:v]scale=-1:46,format=rgba,colorchannelmixer=aa=0.6[lg]", f"[0:v][lg]overlay=x=W-w-36-262:y=H-h-30:enable='{en}'[v0]"]
    chain = [txt("hsrwsubmarine.de", "w-tw-36", "h-th-44", 27, 0.38, mark, font="lmmono10-regular.otf")]
    t, k = 22.0, 0
    while t + 5 < dur - 8:   # about every 35 s, never during the sting or the end card, always on an empty spot
        for shift in range(0, 20):
            q = t + shift
            if q + 5 >= dur - 8:
                break
            hit = next((SPOTS[(k + i) % len(SPOTS)] for i in range(len(SPOTS)) if not used(SPOTS[(k + i) % len(SPOTS)][2], q - 0.3, q + 4.3)), None)
            if hit:
                chain.append(txt(f"Animation by {CREATOR}", hit[0], hit[1], 30, 0.55, [(q, q + 4)]))
                t = q; k += 1
                break
        t += 35
    f.append("[v0]" + ",".join(chain) + "[v]")
    return ";".join(f)


def meta(ep, title):
    return ["-metadata", f"title={title}", "-metadata", f"artist={CREATOR}", "-metadata", f"author={CREATOR}",
            "-metadata", f"copyright=(c) 2026 {CREATOR} and HSRW Submarine Team", "-metadata", "album=Isurus series",
            "-metadata", f"track={ep}", "-metadata", f"comment=Created by {CREATOR} for the HSRW Submarine Team. https://hsrwsubmarine.de"]


def run(cmd, **kw):
    print("  $", " ".join(map(str, cmd)))
    subprocess.run(cmd, check=True, cwd=HERE, **kw)


def render(file, scene, q, preview=False):
    flags, _ = QUALITY[q]
    run([sys.executable, "-m", "manim", *flags, "--disable_caching", *(["-p"] if preview else []), file, scene])


def video(file, scene, q):
    return HERE / "media" / "videos" / Path(file).stem / QUALITY[q][1] / f"{scene}.mp4"


def duration(f):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)]))


def stitch(title, parts, q, music, ep):
    (OUT / "silent").mkdir(parents=True, exist_ok=True)
    lst = OUT / "concat.txt"
    lst.write_text("".join(f"file '{video(f, s, q).as_posix()}'\n" for f, s in parts))
    silent = OUT / "silent" / f"{title}.mp4"
    run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(silent)])
    lst.unlink()
    if not music:
        return
    wav = OUT / f"music_ep{ep}.wav"
    tr, seed = MUSIC[ep]
    run([sys.executable, "music.py", str(wav), f"{duration(silent):.3f}", str(tr), str(seed)])
    # loudnorm: every episode at the same level (-18 LUFS, a calm music bed), no more jumps between episodes
    # + branding (corner mark, moving credit, metadata); this pass re-encodes the picture once
    run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(silent), "-i", str(wav), "-i", str(HERE / "img" / "logo.png"),
         "-filter_complex", brand_filter(duration(silent), occupancy(silent)), "-map", "[v]", "-map", "1:a",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
         "-af", "loudnorm=I=-18:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-shortest",
         *meta(ep, title), str(OUT / f"{title}.mp4")])
    wav.unlink()


def publish(eps):
    """Website copies: same file names as videos/index.html expects, with the index at the front (fast start)."""
    site = HERE.parent / "videos"
    for ep in eps:
        title = EPISODES[ep][0]
        src = OUT / f"{title}.mp4"
        if not src.exists():
            src = OUT / "silent" / f"{title}.mp4"
        if not src.exists():
            sys.exit(f"no finished episode {ep} in out/: run python build.py first")
        run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(src), "-c", "copy", "-movflags", "+faststart", str(site / f"ep{ep}.mp4")])
        thumb = OUT / f"Isurus Ep{ep} thumbnail.png"
        if thumb.exists():
            from PIL import Image
            Image.open(thumb).convert("RGB").save(site / f"ep{ep}.webp", "WEBP", quality=82)
        print(f"  published ep{ep}: {duration(site / f'ep{ep}.mp4'):.1f} s")
    write_site_list(eps)


def write_site_list(eps):
    """Titles, lengths and chapter times for the website player, measured on the finished files."""
    import json
    f = HERE.parent / "videos" / "episodes.json"
    old = {e["n"]: e for e in json.loads(f.read_text(encoding="utf-8"))} if f.exists() else {}
    for n in [e for e in eps if e]:
        title, scenes, short, desc = SERIES[n]
        t, ch = duration(video(*STING, "final")), [[0, "Intro"]]
        for s, c in scenes:
            if c:
                ch.append([round(t, 1), c])
            t += duration(video(f"ep{n}.py", s, "final"))
        old[n] = {"n": n, "title": title, "dur": round(duration(f.parent / f"ep{n}.mp4"), 1), "bonus": n > MAIN, "short": short, "desc": desc, "ch": ch}
    f.write_text(json.dumps([old[k] for k in sorted(old)], ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("wrote videos/episodes.json; now run python ../tools/build_videos.py")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-q", "--quality", choices=QUALITY, default="final")
    ap.add_argument("-e", "--episode", type=int, choices=EPISODES, action="append", help="0 is the trailer")
    ap.add_argument("--scene", help="render one scene by name and open it")
    ap.add_argument("--no-music", action="store_true")
    ap.add_argument("--skip-render", action="store_true", help="only stitch what is already rendered")
    ap.add_argument("--publish", action="store_true", help="copy finished episodes and thumbnails from out/ to ../videos/ (website)")
    a = ap.parse_args()

    if a.publish:
        return publish(a.episode or list(SERIES))

    if a.scene:
        for _, parts in EPISODES.values():
            for f, s in parts:
                if s == a.scene:
                    return render(f, s, a.quality, preview=True)
        sys.exit(f"unknown scene {a.scene}")

    print("refreshing data from ../sim/engine.js")
    for n in EXPORTS:
        run(["node", n], stdout=subprocess.DEVNULL)
    run([sys.executable, "verify.py"])   # stops the build if an independent recalculation disagrees with the simulator
    eps = a.episode or [e for e in EPISODES if e]   # the trailer (0) only when asked for with -e 0
    done = set()
    for ep in eps:
        title, parts = EPISODES[ep]
        print(f"\nEpisode {ep}: {title}")
        if not a.skip_render:
            for f, s in parts:
                if (f, s) not in done:
                    render(f, s, a.quality); done.add((f, s))
        stitch(title, parts, a.quality, not a.no_music, ep)
    if a.quality == "final":
        for i in [e for e in eps if e]:
            run([sys.executable, "-m", "manim", "-s", "--resolution", "1280,720", "--disable_caching", "-o", f"Thumb{i}", "thumbs.py", f"Thumb{i}"])
            src = HERE / "media" / "images" / "thumbs" / f"Thumb{i}.png"
            (OUT / f"Isurus Ep{i} thumbnail.png").write_bytes(src.read_bytes())
        run([sys.executable, "gen_desc.py"])
    print(f"\ndone: {OUT}")


if __name__ == "__main__":
    main()
