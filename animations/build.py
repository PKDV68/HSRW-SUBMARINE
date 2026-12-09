"""Build the Isurus video series: render scenes, stitch episodes, add music, thumbnails and YouTube descriptions.

  python build.py                 # everything, final quality (1080p60)
  python build.py -q low          # quick 480p15 check of everything
  python build.py -e 3            # only episode 3
  python build.py --scene E3S2Torque -q low   # one scene, then open it
  python build.py --no-music      # silent episodes only
  python build.py --publish       # after a final build: copy episodes + posters to ../videos/ for the website

Run from this folder. Output: out/ (episodes, silent/, thumbnails, descriptions)."""
import argparse
import platform
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"

STING = ("isurus_sting.py", "Sting")
END = ("isurus_sting.py", "EndCard")
EPISODES = {
    0: ("Isurus Trailer - The maths of a human-powered submarine",
        [STING] + [("isurus0.py", s) for s in "T0Title T1Topics T2Plan T3End".split()] + [END]),
    1: ("Isurus Ep1 - How the simulator works",
        [STING] + [("isurus.py", s) for s in "S0Intro S1Resistance S2Mass S3Propeller S4Pilot S5Race S6Slalom S7Air".split()]),
    2: ("Isurus Ep2 - Three design decisions",
        [STING] + [("isurus2.py", s) for s in "E2S0Title E2S1Pitch E2S2Tail E2S3Rudders E2S4Summary".split()] + [END]),
    3: ("Isurus Ep3 - Why the sub wants to roll",
        [STING] + [("isurus2.py", s) for s in "E3S0Title E3S1Righting E3S2Torque E3S3Fix".split()]),
    4: ("Isurus Ep4 - The tow point",
        [STING] + [("isurus4.py", s) for s in "E4S0Title E4S1Axis E4S2Hat E4S3Strength E4S4Wrap".split()] + [END]),
    5: ("Isurus Ep5 - Steering and depth",
        [STING] + [("isurus5.py", s) for s in "E5S0Title E5S1Rudder E5S2Planes E5S3Hull E5S4Coupling E5S5Summary".split()] + [END]),
    6: ("Isurus Ep6 - Weight and buoyancy",
        [STING] + [("isurus6.py", s) for s in "E6S0Title E6S1Archimedes E6S2Foam E6S3Where E6S4Open E6S5Summary".split()] + [END]),
    7: ("Isurus Ep7 - Added mass",
        [STING] + [("isurus7.py", s) for s in "E7S0Title E7S1Water E7S2Lamb E7S3Cost E7S4Unknown E7S5Summary".split()] + [END]),
    8: ("Isurus Ep8 - Viscous drag",
        [STING] + [("isurus8.py", s) for s in "E8S0Title E8S1Speed E8S2Power E8S3Guess E8S4Worth E8S5Summary".split()] + [END]),
    9: ("Isurus Ep9 - Propeller thrust",
        [STING] + [("isurus9.py", s) for s in "E9S0Title E9S1Disk E9S2Static E9S3Cadence E9S4Summary".split()] + [END]),
    10: ("Isurus Ep10 - The five events",
        [STING] + [("isurus10.py", s) for s in "E10S0Title E10S1Course E10S2Run E10S3Points E10S4Props E10S5Summary".split()] + [END]),
    11: ("Isurus Ep11 - Race day is a measurement",
        [STING] + [("isurus11.py", s) for s in "E11S0Title E11S1Map E11S2Ranges E11S3Plan E11S4Summary".split()] + [END]),
}
MUSIC = {0: (0, 3), 1: (0, 7), 2: (-3, 14), 3: (2, 21), 4: (-5, 28), 5: (3, 35), 6: (-2, 42), 7: (4, 49), 8: (-4, 56), 9: (1, 63), 10: (-2, 70), 11: (3, 77)}   # (transpose, seed) per episode
QUALITY = {"low": (["-ql"], "480p15"), "hd": (["--resolution", "1920,1080", "--frame_rate", "30"], "1080p30"),
           "final": (["--resolution", "1920,1080", "--frame_rate", "60"], "1080p60")}


CREATOR = "Pablo De Villota"
LM = "/usr/share/texmf/fonts/opentype/public/lm"   # Latin Modern, the same face as the Manim text


def brand_filter(dur):
    """Corner mark (team logo + site) and a credit that turns up in different places, so a clip keeps its origin."""
    def txt(text, x, y, size, alpha, t0=None, t1=None, font="lmroman10-regular.otf"):
        a = f"{alpha}"
        if t0 is not None:  # fade in 0.6 s, hold, fade out 0.6 s
            a = f"{alpha}*min(1\\,min((t-{t0})/0.6\\,({t1}-t)/0.6))"
        en = f":enable='between(t,{t0},{t1})'" if t0 is not None else f":enable='between(t,6,{dur - 6:.2f})'"
        return (f"drawtext=fontfile={LM}/{font}:text='{text}':fontcolor=white:fontsize={size}"
                f":x={x}:y={y}:alpha='{a}'{en}")
    f = ["[2:v]scale=-1:46,format=rgba,colorchannelmixer=aa=0.6[lg]",
         f"[0:v][lg]overlay=x=W-w-36-262:y=H-h-30:enable='between(t,6,{dur - 6:.2f})'[v0]"]
    chain = [txt("hsrwsubmarine.de", "w-tw-36", "h-th-44", 27, 0.38, font="lmmono10-regular.otf")]
    spots = [("w-tw-40", "34"), ("40", "h-th-40"), ("w-tw-40", "h/2-th/2"), ("w/2-tw/2", "34")]
    t, k = 22.0, 0
    while t + 5 < dur - 8:   # every ~35 s, never during the sting or the end card
        x, y = spots[k % len(spots)]
        chain.append(txt(f"Animation by {CREATOR}", x, y, 30, 0.55, f"{t:.1f}", f"{t + 4:.1f}"))
        t += 35; k += 1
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
         "-filter_complex", brand_filter(duration(silent)), "-map", "[v]", "-map", "1:a",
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
    print("If an episode's length or chapters changed, update the EPS list in ../videos/index.html.")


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
        return publish(a.episode or list(EPISODES))

    if a.scene:
        for _, parts in EPISODES.values():
            for f, s in parts:
                if s == a.scene:
                    return render(f, s, a.quality, preview=True)
        sys.exit(f"unknown scene {a.scene}")

    print("refreshing data from ../sim/engine.js")
    run(["node", "export.js"], stdout=subprocess.DEVNULL); run(["node", "export2.js"], stdout=subprocess.DEVNULL); run(["node", "export5.js"], stdout=subprocess.DEVNULL); run(["node", "export7.js"], stdout=subprocess.DEVNULL); run(["node", "export8.js"], stdout=subprocess.DEVNULL); run(["node", "export9.js"], stdout=subprocess.DEVNULL)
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
