"""Build the vertical Reels / Shorts (1080x1920, 30 fps) from reels.py, with the same generated music as the episodes.

  python build_reels.py            # all reels
  python build_reels.py 3 4        # only the reels of episodes 3 and 4
Output: out/reels/Isurus Reel Ep N.mp4. Needs the data files (run build.py once, or the exportN.js scripts)."""
import subprocess
import sys
from pathlib import Path

from build import EXPORTS, MUSIC, CREATOR, duration, run

HERE = Path(__file__).resolve().parent
REELS = {1: ("R1Foam", "One litre of foam lifts 9 N"), 2: ("R2Added", "13x more water moves sideways"), 3: ("R3Drag", "Half our drag is a guess"),
         4: ("R4Thrust", "148 N of pull from 313 W"), 5: ("R5Turn", "Slower does not turn tighter"), 6: ("R6Tilt", "One degree of hydroplane tilts the sub 7 degrees"),
         7: ("R7Hull", "The hull out-turns the fins 4x"), 8: ("R8Roll", "The propeller twists the hull"),
         9: ("R9Hat", "Sand in the bearings turns the tow hat"), 10: ("R10Props", "Swap the propeller for each event?"), 11: ("R11Guesses", "Four guesses, solved one at a time")}
OUT = HERE / "out" / "reels"


def main(eps):
    OUT.mkdir(parents=True, exist_ok=True)
    for n in EXPORTS:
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
