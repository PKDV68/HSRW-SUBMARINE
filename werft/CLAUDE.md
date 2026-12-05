# SUB WERFT: notes for Claude Code

Interactive learning game for 10–15-year-olds (zdi / cleverMINT outreach, Prof. Megill asked for it). Kids design a human-powered sub, trim it in the tank, then race ISURUS in the 50 m sprint or the slalom. Pablo (chief engineer) owns it. Lives at hsrwsubmarine.de/werft/ next to /sim and /trim.

## Files
- `index.html` is the whole game: CSS, HTML, then one script. Plain static files, no build step, no libraries.
- Physics comes from `../sim/engine.js` (`window.SubSim`), the same engine as /sim. Don't copy engine code into the game; if the physics needs to change, change the engine and check /sim still works.
- Fonts from `/fonts/fonts.css` (absolute path), logo `../img/logo.webp`.

## Running it
- Serve the repo root: `python3 -m http.server 8000`, open `localhost:8000/werft/`. Opening the file directly breaks the fonts (absolute `/fonts/` path).
- Pablo checks changes in his own browser. Don't take screenshots unless asked; they cost a lot of tokens.
- Find code with Grep on these section markers instead of reading the whole file: `/* ===== TEXT`, `DESIGN DATA`, `PICTOGRAMS`, `AUDIO`, `CHARTS`, `CANVAS`, `ISI, the tip fish`, `SCREENS`, `---------- TITLE / BUILD / TRIM / RACE / RESULT`, `GLOBAL`.

## How it's built
- Screens are objects in `SCR` (`title`, `build`, `trim`, `race`, `result`), each with `enter()` and `draw(time, dt)`. `show(name)` switches. One `requestAnimationFrame` loop draws the canvas, then `fish.update()`.
- Full-screen canvas behind HTML overlays. `area()` returns the free canvas region next to the side panel (desktop) or above the bottom sheet (phone, `wide()` false below 820 px).
- All text is in `TX.de` / `TX.en`, used through `t(key, vars)`. German is the default. Every new string needs both languages. Numbers go through `dec()` / `sgn()` (German decimal comma).
- Design data: `HULLS`, `PROPS`, `GEARS`, `FINS`, `PILOTS`, `PAINTS`. `params(d)` maps a design to engine parameters; `analyse(d)` caches engine results (v_max, v_sus, 50 m time, operating point, curves).
- localStorage keys (wrapped in try/catch, the game must work without them): `werft-lang`, `werft-sound`, `werft-pb-sprint`, `werft-pb-slalom`, `werft-board-sprint`, `werft-board-slalom`.

## Physics, and what is real vs. game
- Design and race: real engine (ITTC-1957 friction + Hoerner form factor, B-series prop KT/KQ over J, pilot power with fatigue, turning radius from fin lift). Equations shown on screen are computed live from the same numbers.
- Race: the player's tap rate sets crank cadence; actual cadence = min(player, equilibrium cadence from `S.operate`). Tapping faster than the load allows gives no extra thrust and drains stamina. The glowing pedals and the beat dot pulse at the equilibrium cadence.
- Trim: real hydrostatics (ΔF = ρgΣ∇ − gΣm, moment about B, θ = arcsin(−M/(F_G·BG))), but the part masses and volumes in `baseParts()` are assumptions: the hull isn't built yet, so there are no ISURUS measurements. BG comes out ≈ 3 cm here; the video series uses BG ≈ 5 mm from the 26 Nov trim estimate. Replace `baseParts()` with real numbers once the team has them.
- Puzzles are generated from a hidden solution plus a fixed yard ballast, so every trim is solvable. Tolerance ±3 N and ±3°. Release animation runs at 5× time-lapse (shown on screen).
- Residual trim error adds drag in the race (`malus`).
- Slalom is a shortened game version: 4 poles, 14 m apart, 56 m long (real STT uses 12 m spacing; at 12 m only large fins could make it). Missed pole +5 s, clipped pole slows you. The screen calls it an STT event; say "game version" if that ever becomes a problem.
- ISURUS ghost = engine run with `S.DEFAULTS` (sprint ≈ 33.9 s, slalom ≈ 38.2 s).

## Decisions already made (don't undo without asking)
- One mode for everyone (no beginner/pro split); real numbers shown, kids are smart.
- Look matches /sim and /trim: black, hairlines, IBM Plex Sans/Mono, series colours blue `#338ced` (you/thrust), orange `#e76624` (drag/weight), aqua `#00a888` (buoyancy/sustained). No emoji, no glows/gradient buttons.
- Spec bar (top speed, 50 m time, drag at 1.5 m/s, turn radius) floats over the canvas on the build screen so values are visible while changing parts; changes flash green/red.
- Controls: Space pedals (in rhythm), ← → or ↑ ↓ steer (slalom). A/D and L/R also pedal. Arrow keys never pedal. On phones: L/R pedal buttons, ▲▼ steer buttons. Controls are explained as keycaps on the event chooser and during the countdown.
- Isi, the little mako, gives tips: orbits the sub (never over it), speech in an air-bubble shape opening away from the sub and inside the canvas area, can be dragged (then swims around the drop point until the next screen), tap = next tip. In trim, Isi gives the concrete fix (which weight, which holder) automatically after a failed release; there is no separate Tip button.
- No sign-up, no cookies; leaderboard and records stay on the device.

## Ideas not done yet
- Class code: shared leaderboard per class through a small PHP endpoint like `../api/trim.php`.
- Kiosk / big-screen mode for zdi events.
- Split `index.html` into `game.js` + `style.css` to make edits cheaper.
- Link the game from the homepage games section and the nav.

## Git
- Every commit and PR shows Pablo as the only author (`PABLO <pablo.villota.hafen@gmail.com>`). No Claude co-author, session, or "Generated with" lines.
- Pushing to `main` deploys the whole site to IONOS. Work on a branch and merge when it's ready to go live.
