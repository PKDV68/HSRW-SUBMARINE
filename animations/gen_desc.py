"""Write the YouTube descriptions with chapter times taken from the rendered scene lengths."""
import subprocess
from pathlib import Path

from episodes import MAIN, SERIES, TEAM, name

HERE = Path(__file__).resolve().parent
V = HERE / "media" / "videos"
OUTRO = """The series is created by Pablo De Villota for the HSRW Submarine Team. All formulas are animated with Manim, and the numbers come from our open simulator and the team's own design documents. They are predictions of a model that we still have to check in the pool. Thank you for watching, and if you are a student or engineer interested in human-powered submarines, we would love to hear from you.

PS: Simulator https://hsrwsubmarine.de/sim, trim and buoyancy calculator https://hsrwsubmarine.de/trim, team website https://hsrwsubmarine.de"""


def dur(d, s):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(V / d / "1080p60" / f"{s}.mp4")]))


def ts(t):
    t = int(round(t)); return f"{t // 60}:{t % 60:02d}"


for n, (title, scenes, _, desc) in SERIES.items():
    t, lines = dur("sting", "Sting"), ["0:00 Intro"]
    for s, c in scenes:
        if c:
            lines.append(f"{ts(t)} {c}")
        t += dur(f"ep{n}", s)
    text = f"{title} | Isurus, a human-powered submarine ({f'{n} of {MAIN}' if n <= MAIN else f'bonus video {n}'})\n\n{desc}\n\n{TEAM}\n\nChapters\n" + "\n".join(lines) + f"\n\n{OUTRO}\n"
    (HERE / "out" / f"{name(n)} - YouTube description.txt").write_text(text, encoding="utf-8")
    print(name(n), ts(t + dur("sting", f"End{n}")))
