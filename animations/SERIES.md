# Isurus: the maths of a human-powered submarine (video series)

Goal: explain, one topic per video, every piece of physics behind ISURUS (HSRW Submarine Team, STT 2027 at Haslar),
following Prof. Megill's "Physics of Submarining" list. Every number on screen comes from our open simulator.

## Plan: 11 episodes, about 1.5 to 2.5 minutes each

| Ep | Title | Megill topic | Status |
|----|-------|--------------|--------|
| 1 | How the simulator works | overview of all topics | published |
| 2 | Three design decisions | thrust, drag, rudders | published |
| 3 | Why the sub wants to roll | coupling, moments | published |
| 4 | The tow point | (rescue and strength) | published |
| 5 | Steering and depth | rudder, hydroplanes, hull lift, coupling | published |
| 6 | Weight and buoyancy | gravity and buoyancy | final render |
| 7 | Added mass | added mass and inertia, which mass counts in a turn | final render |
| 8 | Viscous drag | viscous drag | final render |
| 9 | Propeller thrust | propeller thrust | final render |
| 10 | The five events | course, 50 m / slalom / 200 m runs, points, one propeller is enough (draft rulebook) | final render |
| 11 | Race day is a measurement | pool tests: four guesses solved in order (propeller, drag, flood water, turning gain) | final render |

Trailer (isurus0.py): `python build.py -e 0`, about 40 s, lists the eight topics and which episode covers each. Post it first.

## Caption template for Reels / Shorts (write your own voice; keep acronyms explained)
One line with the number, one line saying it is a model prediction until we measure it, link to the full episode on YouTube,
and the site hsrwsubmarine.de. Hashtags: #submarine #humanpoweredsubmarine #engineering #mechatronics #HSRW #STT2027.

## Corrections, 28 Dec 2026 (all episodes re-rendered)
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
  Built: reels.py (Ep1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11; 1080x1920) and `python build_reels.py [N ...]` (music, loudness, MP4 in out/reels/).
  Ep3 uses BG 20.2 mm from the trim ledger (updated Dec 2026).
- Captions: burned-in text is already the method (no voiceover), so Reels work muted. Voiceover stays an open idea.
- Always end on "Simple, right?" and the website link; the description carries the simulator links.

## Run it
`python build.py -e N` (final 1080p60 on Pablo's PC), `python build.py -e N --publish`, `python gen_desc.py`.
