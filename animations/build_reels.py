"""Build the vertical Reels / Shorts (1080x1920, 30 fps) from reels.py, with the same generated music as the episodes.

  python build_reels.py            # all reels
  python build_reels.py 8 9        # only the reels of episodes 8 and 9
Output: out/reels/Isurus Reel Ep N.mp4. Needs the data files (run build.py once, or the exportN.js scripts)."""
import subprocess
import sys
from pathlib import Path

from build import MUSIC, CREATOR, duration, run

HERE = Path(__file__).resolve().parent
REELS = {1: ("R1Race", "One simulator predicts the whole race"), 2: ("R2Cone", "A tail cone saves 4 s"), 4: ("R4Hat", "Sand in the bearings turns the tow hat"), 5: ("R5Hull", "The hull out-turns the fins 5x"), 6: ("R6Foam", "One litre of foam lifts 9 N"), 7: ("R7Added", "13x more water moves sideways"), 8: ("R8Drag", "Half our drag is a guess"),
         9: ("R9Thrust", "148 N of pull from 313 W"), 10: ("R10Props", "Swap the propeller for each event?"), 11: ("R10Guesses", "Four events, four guesses")}
OUT = HERE / "out" / "reels"


def main(eps):
    OUT.mkdir(parents=True, exist_ok=True)
    for n in ("export.js", "export2.js", "export5.js", "export7.js", "export8.js", "export9.js"):
        run(["node", n], stdout=subprocess.DEVNULL)
    for ep in eps:
        scene, title = REELS[ep]
        run([sys.executable, "-m", "manim", "--resolution", "1080,1920", "--frame_rate", "30", "--disable_caching", "reels.py", scene])
        src = HERE / "media" / "videos" / "reels" / "1920p30" / f"{scene}.mp4"
        wav = OUT / f"m{ep}.wav"
        tr, seed = MUSIC[ep]
        run([sys.executable, "music.py", str(wav), f"{duration(src):.3f}", str(tr), str(seed)])
        run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(src), "-i", str(wav), "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow",
             "-crf", "17", "-pix_fmt", "yuv420p", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11,afade=t=out:st=%.2f:d=1" % (duration(src) - 1), "-ar", "48000",
             "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", "-metadata", f"title={title}", "-metadata", f"artist={CREATOR}",
             str(OUT / f"Isurus Reel Ep{ep}.mp4")])
        wav.unlink()


if __name__ == "__main__":
    main([int(a) for a in sys.argv[1:]] or list(REELS))
