# Isurus: the maths of a human-powered submarine (video series)

Goal: explain, one topic per video, every piece of physics behind ISURUS (HSRW Submarine Team, STT 2027 at Haslar),
following Prof. Megill's "Physics of Submarining" list. The numbers come from our open simulator and the team documents.

## The series: 8 episodes, 2:05 to 2:30 each (28 Dec 2026)

One episode per line of the slide, same numbers, same order. The first version had 11 episodes (archive: `series11/`).

| Ep | Topic | Parts |
|----|-------|-------|
| 1 | Gravity and buoyancy | solid parts; slice by slice (the integral on the slide); foam; 1.2 mm tips it 3.4 degrees |
| 2 | Added mass and inertia | k1 and k2; k' for rotation (third curve of the slide); cost on the 50 m |
| 3 | Viscous drag | friction on the skin; speed; power; the guess; tail cone |
| 4 | Propeller thrust | the blade formula with the sixth; water pump; bollard pull; cadence and gearing |
| 5 | Moments on the rudder | tail out, hull in; which mass counts; rudder size |
| 6 | Moments on the hydroplanes | trim error; they tilt the sub; slow and fast; 1 kg in the wrong place |
| 7 | Lift on the hull | where the lift comes from; the hull turns itself away; flat or tall; fins against pilot |
| 8 | Coupling | righting moment; propeller torque; how much BG; heeled rudder |
| Bonus 9 | The tow point | eye on the prop axis; self-righting top hat; 1 kN; the line |
| Bonus 10 | The five events | course; how each is won; runs; points; one propeller |
| Bonus 11 | Race day is a measurement | four guesses; staircase; ranges; plan |

Trailer: `python build.py -e 0`, one line per topic. Post it first.

## Caption template for Reels / Shorts (write your own voice; keep acronyms explained)
One line with the number, one line saying it is a model prediction until we measure it, link to the full episode on YouTube,
and the site hsrwsubmarine.de. Hashtags: #submarine #humanpoweredsubmarine #engineering #mechatronics #HSRW #STT2027.

## Corrections, 28 Dec 2026 (episode numbers of the first version)
- **Turning mass.** The simulator used the sideways (sway) added mass in a turn. A turning sub still moves nose-first, so the forward (surge) mass counts:
  454 kg, not 823 kg. The tightest turn is 10.4 m (turning gain 2) or 20.7 m (gain 1, the hull adds nothing), not 18.8 m. Fixed in `sim/engine.js` (`mTurn`).
- The slalom therefore hangs on the turning gain `g_t`, not on the flood water `f`. Ep 7 has a scene on this trap; Ep 11 now solves the four guesses in order.
- Ep 5: only the rudders' own force (53 N) tilts with the hull, not the whole side force. Ep 6: 1.2 mm between G and B is a 3.4 degree tilt, not level.
- `verify.py` recalculates the key numbers independently and stops the build if they disagree.

## Format rules (YouTube first, Reels second)
- YouTube: 16:9, 1080p60, one playlist "Isurus: the maths", chapters in the description (gen_desc.py does it),
  thumbnail = one big number (thumbs.py), title pattern "Isurus Ep N - topic". Publish about one episode a week, same weekday.
- Instagram Reels (and YouTube Shorts): 9:16, 30 to 60 s, one idea per Reel. Plan: one vertical cut per episode built from
  its thumbnail number as the hook ("9 N of lift from one litre of foam"), one scene, one takeaway, no chapter titles.
  Built: reels.py (one per episode; 1080x1920) and `python build_reels.py [N ...]` (music, loudness, MP4 in out/reels/).
  Ep8 uses BG 20.2 mm from the trim ledger (updated Dec 2026).
- Captions: burned-in text is already the method (no voiceover), so Reels work muted. Voiceover stays an open idea.
- Always end on "Simple, right?" and the website link; the description carries the simulator links.

## Run it
`python build.py -e N` (final 1080p60 on Pablo's PC), `python build.py -e N --publish`, `python gen_desc.py`.
