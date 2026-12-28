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
    6: ("Isurus Ep6 - Weight and buoyancy", [("isurus_sting", "Sting", "Intro")] + [("isurus6", s, n) for s, n in [
        ("E6S0Title", None), ("E6S1Archimedes", "A flooded sub: only the solid parts count"), ("E6S2Foam", "Foam trims the rest"),
        ("E6S3Where", "Where the forces act"), ("E6S4Open", "What is still open"), ("E6S5Summary", "What to do with it")]] + [("isurus_sting", "EndCard", None)]),
    7: ("Isurus Ep7 - Added mass", [("isurus_sting", "Sting", "Intro")] + [("isurus7", s, n) for s, n in [
        ("E7S0Title", None), ("E7S1Water", "Pushing the hull pushes the water"), ("E7S2Lamb", "How much: Lamb's coefficients"),
        ("E7S3Cost", "What it costs"), ("E7S4Turn", "A trap: which mass counts in a turn?"), ("E7S5Unknown", "The real unknown"), ("E7S6Summary", "What to do with it")]] + [("isurus_sting", "EndCard", None)]),
    8: ("Isurus Ep8 - Viscous drag", [("isurus_sting", "Sting", "Intro")] + [("isurus8", s, n) for s, n in [
        ("E8S0Title", None), ("E8S1Speed", "Drag grows almost with speed squared"), ("E8S2Power", "Speed costs power"),
        ("E8S3Guess", "The part we cannot trust"), ("E8S4Worth", "What one newton is worth"), ("E8S5Summary", "What to do with it")]] + [("isurus_sting", "EndCard", None)]),
    9: ("Isurus Ep9 - Propeller thrust", [("isurus_sting", "Sting", "Intro")] + [("isurus9", s, n) for s, n in [
        ("E9S0Title", None), ("E9S1Disk", "A propeller is a water pump"), ("E9S2Static", "Standing still is the hardest case"),
        ("E9S3Cadence", "Where the legs meet the propeller"), ("E9S4Summary", "What the propeller asks of the pilot")]] + [("isurus_sting", "EndCard", None)]),
    10: ("Isurus Ep10 - The five events", [("isurus_sting", "Sting", "Intro")] + [("isurus10", s, n) for s, n in [
        ("E10S0Title", None), ("E10S1Course", "One course, five events"), ("E10S2Win", "Same sub, five different questions"), ("E10S3Run", "What a run looks like"),
        ("E10S4Points", "A clean run beats a fast one"), ("E10S5Props", "One propeller or two?"), ("E10S6Summary", "The five events")]] + [("isurus_sting", "EndCard", None)]),
    11: ("Isurus Ep11 - Race day is a measurement", [("isurus_sting", "Sting", "Intro")] + [("isurus11", s, n) for s, n in [
        ("E11S0Title", None), ("E11S1Guesses", "Four numbers we guessed"), ("E11S2Matrix", "Which guess moves which event?"), ("E11S3Ranges", "What each measurement decides"),
        ("E11S4Plan", "Measure, then put it back in the simulator"), ("E11S5Summary", "The series in one line")]] + [("isurus_sting", "EndCard", None)]),
}

TEXT = {
1: """Isurus is the human-powered submarine the HSRW Submarine Team at Hochschule Rhein-Waal (HSRW) in Kleve is building for the Ship Tank Trials (STT) 2027 at the QinetiQ Haslar ship tank in Gosport, UK, in July 2027. To predict how it will perform, we wrote a simulator that runs on our website, and this first episode shows every formula inside it.

Everything starts from Newton's second law: the effective mass times the acceleration equals the thrust minus the resistance. We go through the resistance of the hull, why a flooded submarine accelerates like 454 kg instead of 122 kg, how the propeller and the pilot share the work, and how the simulator races the 50 m, the 200 m and the slalom, step by step with a fourth-order Runge-Kutta (RK4) integrator. All numbers come straight from the simulator with our current design.""",
2: """In the second episode of the Isurus series, the HSRW Submarine Team uses its own performance simulator to test three design decisions for the Ship Tank Trials (STT) 2027.

We sweep the propeller pitch and find that it changes every event by only one or two percent, because the pilot's cadence absorbs the difference; pitch and gearing do the same job, and at 56 rpm we are already close to the best cadence. Swapping the top-hat tow bearing for a faired tail cone in the racing runs saves about four seconds on the 200 m. How much the hull helps its rudders in a turn is a guess, so we check both ends of it: rudders of about 17 by 20 cm clear the slalom poles fully even if the hull adds nothing, and cost only 0.3 seconds on the 200 m. Each result is a prediction that we will confirm in the pool.""",
3: """The third episode of the Isurus series looks at stability. The propeller does not only push the submarine forward, it also twists the hull the other way, and only the small vertical gap between the centre of buoyancy (B) and the centre of gravity (G), written BG, resists that twist.

With the current trim-ledger value of about 20 mm for BG, the simulator predicts a heel of about 8 degrees at cruise and about 16 degrees at full-effort bollard pull; with only 5 mm the hull would roll over. We show where these numbers come from and why we need about 33 mm of BG, which means foam high, lead low and the heavy air cylinders as low as possible. This is a first-order estimate that we will check in the pool before anyone pulls hard on the bollard line.""",
4: """The fourth episode of the Isurus series covers the tow point for the bollard pull event at the Ship Tank Trials (STT) 2027. In our requirements list this is item D47: a towing point clear of the propeller, with its calculations in the design report.

We explain why the tow eye sits exactly on the propeller axis, why a rope at an angle pulls the sub back into line, how the self-righting top hat keeps the rope from twisting and when bearing friction can beat it, how every part holds up under a 1 kN snatch load, and why the real danger is a slack line drifting back into the propeller.""",
5: """The fifth episode of the Isurus series covers how a human-powered submarine steers and holds its depth, the last four lines of the classic list of submarine physics: the rudder, the hydroplanes, the lift on the hull and the coupling between them.

We show that the rudder only swings the tail out while the hull, now at an angle, is pushed into the turn, why the tightest turn does not depend on speed, only on fin size and mass, how many degrees of hydroplane it takes to carry one kilogram of trim error and why that fails at low speed, why the hull itself wants to turn sideways (the Munk moment, built from the same added-mass coefficients as in episode 1), and why a heeled submarine turns its rudders into hydroplanes, so one slalom turn pushes it up and the next one down. The numbers come from our simulator and are predictions to confirm in the pool.""",
}
TEXT[6] = """The sixth episode of the Isurus series covers the first topic on the classic list of submarine physics: gravity and buoyancy. The HSRW Submarine Team at Hochschule Rhein-Waal (HSRW) in Kleve is building Isurus, a human-powered submarine, for the Ship Tank Trials (STT) 2027 at Haslar in the UK.

We show why only the solid parts of a flooded submarine count for its weight and buoyancy, how much lift one litre of foam gives and how the foam trims the sub, why 1.2 mm between the centre of gravity and the centre of buoyancy already tips the sub by 3.4 degrees, how far the propeller makes it heel, and which numbers in our buoyancy ledger are still estimates that we have to replace with weighed parts."""
TEXT[7] = """The seventh episode of the Isurus series covers the second topic on the classic list of submarine physics: added mass and inertia. The HSRW Submarine Team at Hochschule Rhein-Waal (HSRW) in Kleve is building Isurus, a human-powered submarine, for the Ship Tank Trials (STT) 2027 at Haslar in the UK.

We show why accelerating a hull also accelerates the water around it, how Lamb's coefficients for a prolate spheroid give about 31 kg of added mass going forward but about 400 kg going sideways, what that costs on the 50 m start, why a turn uses the forward mass and not the sideways one (an easy trap), and why the drag has to be measured before the share of flood water that really moves with the sub."""
TEXT[8] = """The eighth episode of the Isurus series covers the third topic on the classic list of submarine physics: viscous drag. The HSRW Submarine Team at Hochschule Rhein-Waal (HSRW) in Kleve is building Isurus, a human-powered submarine, for the Ship Tank Trials (STT) 2027 at Haslar in the UK.

We show how the drag of the hull grows almost with the square of the speed, what that costs in watts and why ten percent more speed needs about a third more power, why half of our drag comes from a guessed flooded-hull allowance instead of a textbook formula, and what one newton of drag is worth on the 200 m."""
TEXT[9] = """The ninth episode of the Isurus series covers the fourth topic on the classic list of submarine physics: propeller thrust. The HSRW Submarine Team at Hochschule Rhein-Waal (HSRW) in Kleve is building Isurus, a human-powered submarine, for the Ship Tank Trials (STT) 2027 at Haslar in the UK.

We show why a propeller works like a water pump and how much efficiency the ideal disk allows, why standing still (the bollard pull) is the hardest case for a propeller, and where the pilot's cadence meets the load of the propeller for different gear ratios."""
TEXT[10] = """The tenth episode of the Isurus series walks through the five events of the Ship Tank Trials (STT) pentathlon: safety, bollard pull, 50 m acceleration, slalom and 200 m sustained speed. The HSRW Submarine Team at Hochschule Rhein-Waal (HSRW) in Kleve is building Isurus, a human-powered submarine, for the STT 2027 at Haslar in the UK.

We show how the course is laid out, how each event is won, what a run looks like in our simulator, why a clean run beats a fast run with faults under the draft rules, and why swapping the propeller between events gains almost nothing."""
TEXT[11] = """The eleventh episode closes the Isurus series. The HSRW Submarine Team at Hochschule Rhein-Waal (HSRW) in Kleve is building Isurus, a human-powered submarine, for the Ship Tank Trials (STT) 2027 at Haslar in the UK.

Across the series four numbers stayed guesses: the quality of the propeller, the drag of the flooded hull, the share of flood water that moves with the sub, and how much the hull helps its rudders in a turn. We run the simulator with each guess at both ends of its range and find a staircase: the bollard pull only depends on the propeller, the 200 m then gives the drag, the 50 m gives the flood water and a turning circle gives the rest. Tested in that order, every event measures exactly one number, and the simulator can stop guessing."""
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
