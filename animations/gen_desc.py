"""Write YouTube descriptions with chapter timestamps from the rendered scene lengths."""
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
(HERE / "out").mkdir(exist_ok=True)

V = f"{HERE}/media/videos"
QDIR = "1080p60"
EPS = {
    1: ("Isurus Ep1 - How the simulator works", [("isurus_sting", "Sting", "Intro")] + [("isurus", s, n) for s, n in [
        ("S0Intro", "The equation behind everything"), ("S1Resistance", "Resistance"), ("S2Mass", "A flooded sub is heavy"),
        ("S3Propeller", "The propeller"), ("S4Pilot", "The pilot"), ("S5Race", "Putting it together"), ("S6Slalom", "The slalom"), ("S7Air", "Air for every run")]]),
    2: ("Isurus Ep2 - Three design decisions", [("isurus_sting", "Sting", "Intro")] + [("isurus2", s, n) for s, n in [
        ("E2S0Title", "Three decisions"), ("E2S1Pitch", "Propeller pitch"), ("E2S2Tail", "Tail hub"), ("E2S3Rudders", "Rudder size"), ("E2S4Summary", "What to change")]] + [("isurus_sting", "EndCard", None)]),
    3: ("Isurus Ep3 - Why the sub wants to roll", [("isurus_sting", "Sting", "Intro")] + [("isurus2", s, n) for s, n in [
        ("E3S0Title", None), ("E3S1Righting", "The righting moment"), ("E3S2Torque", "The propeller twists the hull"), ("E3S3Fix", "How much stability we need")]]),
    4: ("Isurus Ep4 - The tow point", [("isurus_sting", "Sting", "Intro")] + [("isurus4", s, n) for s, n in [
        ("E4S0Title", None), ("E4S1Axis", "Why the eye sits on the prop axis"), ("E4S2Hat", "The self-righting top hat"),
        ("E4S3Strength", "Will it hold a 1 kN snatch?"), ("E4S4Wrap", "The real danger: the line")]] + [("isurus_sting", "EndCard", None)]),
    5: ("Isurus Ep5 - Steering and depth", [("isurus_sting", "Sting", "Intro")] + [("isurus5", s, n) for s, n in [
        ("E5S0Title", None), ("E5S1Rudder", "The rudder turns the sub"), ("E5S2Planes", "Hydroplanes hold the depth"),
        ("E5S3Hull", "The hull wants to turn sideways"), ("E5S4Coupling", "Coupling: a heeled rudder is a hydroplane"),
        ("E5S5Summary", "What to do with it")]] + [("isurus_sting", "EndCard", None)]),
}

TEXT = {
1: """Isurus is the human-powered submarine the HSRW Submarine Team at Hochschule Rhein-Waal (HSRW) in Kleve is building for the Ship Tank Trials (STT) 2027 at the QinetiQ Haslar ship tank in Gosport, UK, in July 2027. To predict how it will perform, we wrote a simulator that runs on our website, and this first episode shows every formula inside it.

Everything starts from Newton's second law: the effective mass times the acceleration equals the thrust minus the resistance. We go through the resistance of the hull, why a flooded submarine accelerates like 454 kg instead of 122 kg, how the propeller and the pilot share the work, and how the simulator races the 50 m, the 200 m and the slalom, step by step with a fourth-order Runge-Kutta (RK4) integrator. All numbers come straight from the simulator with our current design.""",
2: """In the second episode of the Isurus series, the HSRW Submarine Team uses its own performance simulator to test three design decisions for the Ship Tank Trials (STT) 2027.

We sweep the propeller pitch and find that it changes every event by only one or two percent, because the pilot's cadence absorbs the difference, so the gear ratio matters more. Swapping the top-hat tow bearing for a faired tail cone in the racing runs saves about four seconds on the 200 m. Growing the rudders shows that about 17 by 20 cm is enough for full clearance around the slalom poles. Each result is a prediction that we will confirm in the pool.""",
3: """The third episode of the Isurus series looks at stability. The propeller does not only push the submarine forward, it also twists the hull the other way, and only the small vertical gap between the centre of buoyancy (B) and the centre of gravity (G), written BG, resists that twist.

With our current estimate of 5 mm for BG, the simulator predicts a heel of about 35 degrees at cruise, and at full-effort bollard pull the twist is larger than anything the hull can resist. We show where these numbers come from and why we need about 33 mm of BG, which means foam high, lead low and the heavy air cylinders as low as possible. This is a first-order estimate that we will check in the pool before anyone pulls hard on the bollard line.""",
4: """The fourth episode of the Isurus series covers the tow point for the bollard pull event at the Ship Tank Trials (STT) 2027. In our requirements list this is item D47: a towing point clear of the propeller, with its calculations in the design report.

We explain why the tow eye sits exactly on the propeller axis, how the self-righting top hat keeps the rope from twisting and when bearing friction can beat it, how every part holds up under a 1 kN snatch load, and why the real danger is a slack line drifting back into the propeller.""",
5: """The fifth episode of the Isurus series covers how a human-powered submarine steers and holds its depth, the last four lines of the classic list of submarine physics: the rudder, the hydroplanes, the lift on the hull and the coupling between them.

We show why the tightest turn does not depend on speed, only on fin size and mass, how many degrees of hydroplane it takes to carry one kilogram of trim error and why that fails at low speed, why the hull itself wants to turn sideways (the Munk moment, built from the same added-mass coefficients as in episode 1), and why a heeled submarine turns its rudders into hydroplanes, so every slalom turn pushes it up or down. The numbers come from our simulator and are predictions to confirm in the pool.""",
}
OUTRO = """
The series is created by Pablo De Villota for the HSRW Submarine Team. All formulas are animated with Manim, and every number comes from our open simulator. Thank you for watching, and if you are a student or engineer interested in human-powered submarines, we would love to hear from you.

PS: Simulator https://hsrwsubmarine.de/sim, trim and buoyancy calculator https://hsrwsubmarine.de/trim, team website https://hsrwsubmarine.de"""


def dur(d, s):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{V}/{d}/{QDIR}/{s}.mp4"]))


def ts(t):
    t = int(round(t)); return f"{t // 60}:{t % 60:02d}"


for ep, (title, parts) in EPS.items():
    t, lines, pend = 0.0, [], None
    for d, s, name in parts:
        if name: lines.append(f"{ts(t)} {name}")
        t += dur(d, s)
    with open(f"{HERE}/out/{title} - YouTube description.txt", "w") as f:
        f.write(f"{title.split(' - ',1)[1]} | Isurus, a human-powered submarine (Episode {ep})\n\n{TEXT[ep]}\n\nChapters\n" + "\n".join(lines) + "\n" + OUTRO + "\n")
    print(title, ts(t), lines)
