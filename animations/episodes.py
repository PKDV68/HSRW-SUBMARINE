"""The series in one place: titles, scenes with their chapter names, and the texts for YouTube and the website.
build.py, gen_desc.py and publish all read this file."""

TEAM = ("The HSRW Submarine Team at Hochschule Rhein-Waal (HSRW) in Kleve is building Isurus, a human-powered submarine, for the Ship Tank Trials (STT) 2027 "
        "at the QinetiQ Haslar ship tank in Gosport, UK. This series follows the classic list \"Physics of Submarining\" by Prof. William Megill, one episode per line, plus three bonus videos.")

# n: (title, [(scene, chapter name or None)], short text for the card, description)
SERIES = {
    1: ("Gravity and buoyancy", [("E1Title", None), ("E1Parts", "Only the solid parts count"), ("E1Slices", "Slice by slice"), ("E1Foam", "Foam trims the rest"), ("E1Tilt", "A millimetre matters"), ("E1Summary", "What to do with it")],
        "What floats, what sinks, and where the forces act.",
        "Underwater only the solid parts of a flooded submarine count. We add up weight and buoyancy part by part and slice by slice along the hull, show how foam trims the difference, and why one millimetre between the centre of gravity and the centre of buoyancy tips the sub by more than three degrees."),
    2: ("Added mass and inertia", [("E2Title", None), ("E2Water", "Pushing the hull pushes the water"), ("E2Lamb", "How much: Lamb's coefficients"), ("E2Rotate", "Turning swings water too"), ("E2Cost", "What it costs"), ("E2Summary", "What to do with it")],
        "The water you have to push along, and swing around.",
        "To speed up, Isurus has to drag the surrounding water along, and to turn, it has to swing that water round. We size both with Lamb's coefficients, including the third curve for a hull that rotates, and show what they cost on the 50 m start and at the rudder."),
    3: ("Viscous drag", [("E3Title", None), ("E3Skin", "Water sticks to the skin"), ("E3Speed", "Drag grows almost with speed squared"), ("E3Power", "Speed costs power"), ("E3Guess", "The part we cannot trust"), ("E3Tail", "Four seconds from one part"), ("E3Summary", "What to do with it")],
        "What the water takes, and which part of it we can trust.",
        "Drag starts with friction on the wet skin and grows almost with the square of the speed. We show what that costs the pilot in watts, why half of our drag is still a guess, and how a tail cone saves about four seconds on the 200 m."),
    4: ("Propeller thrust", [("E4Title", None), ("E4Blade", "Every blade is a small wing"), ("E4Disk", "The propeller as a water pump"), ("E4Static", "Standing still is the hardest case"), ("E4Cadence", "Where the legs meet the propeller"), ("E4Summary", "What to do with it")],
        "How the pilot's legs become newtons.",
        "Every propeller blade is a small wing. We build the thrust formula from one strip of blade, find out where the sixth in front of the tip speed comes from, look at the same propeller as a water pump, and see where the pilot's legs and the propeller meet through the gearing."),
    5: ("Moments on the rudder", [("E5Title", None), ("E5Rudder", "The rudder turns the sub"), ("E5Mass", "Which mass counts in a turn?"), ("E5Size", "How big should the rudders be?"), ("E5Summary", "What to do with it")],
        "How a small fin turns half a tonne.",
        "The rudder only swings the tail out; the hull, now at an angle, is pushed into the turn. We show why the tightest turn does not depend on speed, which mass counts in a turn (an easy trap), and how big the rudders have to be to clear the slalom poles even if the hull does not help."),
    6: ("Moments on the hydroplanes", [("E6Title", None), ("E6Force", "Flat fins carry the trim error"), ("E6Moment", "But they sit at the tail"), ("E6Speed", "Lazy when slow, nervous when fast"), ("E6Place", "One kilogram in the wrong place"), ("E6Summary", "What to do with it")],
        "How flat fins hold the depth, and why they tilt the sub.",
        "Hydroplanes carry what the trim got wrong, but they sit at the tail, so they tilt the whole submarine first. We balance that moment against weight and buoyancy, see why the same movement does little at low speed and a lot at cruise, and what one kilogram in the wrong place does."),
    7: ("Lift on the hull", [("E7Title", None), ("E7Lift", "A hull at an angle"), ("E7Munk", "The hull wants to turn sideways"), ("E7Flat", "The wide side is the lively one"), ("E7Straight", "What would keep it straight?"), ("E7Summary", "What to do with it")],
        "A hull at an angle is a wing, and it wants to turn away.",
        "In perfect water a hull at an angle makes no lift at all, only a twist. We show where the real lift comes from, why the hull turns itself away harder than the fins can hold it, what the oval shape of Isurus changes, and why the pilot has to steer all the time."),
    8: ("Coupling", [("E8Title", None), ("E8Righting", "What keeps it upright"), ("E8Torque", "The propeller twists the hull"), ("E8Need", "How much stability we need"), ("E8Rudder", "A heeled rudder is a hydroplane"), ("E8Summary", "What to do with it")],
        "Nothing on a submarine happens alone.",
        "The propeller pushes the water round one way and the water twists the hull the other way. Only the small gap between the centre of buoyancy and the centre of gravity holds it up. We show how far Isurus heels, how much stability it needs, and why a heeled submarine turns its rudders into hydroplanes."),
    # bonus videos: not a line on the slide
    9: ("The tow point", [("E9Title", None), ("E9Axis", "Why the eye sits on the prop axis"), ("E9Hat", "The self-righting top hat"), ("E9Strength", "Will it hold a 1 kN snatch?"), ("E9Line", "The real danger: the line")],
        "Holding a pulling submarine still without twisting the rope.",
        "For the bollard-pull event the submarine pulls on a line to a load cell on the tank wall. We show why the tow eye sits exactly on the propeller axis, why a rope at an angle pulls the sub back into line, how the self-righting top hat keeps the rope from twisting, how every part holds up under a 1 kN snatch load, and why the real danger is a slack line drifting into the propeller."),
    10: ("The five events", [("E10Title", None), ("E10Course", "One course, five events"), ("E10Win", "Same sub, five different questions"), ("E10Run", "What a run looks like"), ("E10Points", "A clean run beats a fast one"), ("E10Props", "One propeller or two?"), ("E10Summary", "The five events")],
        "One course, five events, as the simulator sees them.",
        "The course, how each event is won, what a 50 m, slalom and 200 m run look like in the simulator, how faults and points are counted and why one propeller is enough for every event. Based on the draft STT 2027 rules, which may still change."),
    11: ("Race day is a measurement", [("E11Title", None), ("E11Guesses", "Four numbers we guessed"), ("E11Matrix", "Which guess moves which event?"), ("E11Ranges", "What each measurement decides"), ("E11Plan", "Measure, then put it back in the simulator"), ("E11Summary", "What to do with it")],
        "Four guesses, solved one test at a time.",
        "Four numbers in the simulator are guesses. We run it with each guess at both ends of its range and find a staircase: the bollard pull gives the propeller, the 200 m the drag, the 50 m the flood water and a turning circle the rest. Tested in that order, every event measures exactly one number."),
}
MAIN = 8          # episodes above this number are bonus videos
TRAILER = ("Isurus Trailer - The maths of a human-powered submarine", ["T0Title", "T1Topics", "T3End"])


def name(n):
    return f"Isurus Ep{n}{' Bonus' if n > MAIN else ''} - {SERIES[n][0]}"
