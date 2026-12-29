# Isurus video series

3Blue1Brown-style explainer videos of the maths behind the Isurus human-powered submarine, made with [Manim](https://www.manim.community/). The numbers come from the live simulator (`../sim/engine.js`) and the team documents in `ledger6.json`, so the videos match hsrwsubmarine.de/sim.

Eight episodes, one for each line of Prof. Megill's list "Physics of Submarining", in the same order and about the same length (2:05 to 2:30), and three bonus videos after them.

| Episode | File |
|---|---|
| 1. Gravity and buoyancy | `ep1.py` |
| 2. Added mass and inertia | `ep2.py` |
| 3. Viscous drag | `ep3.py` |
| 4. Propeller thrust | `ep4.py` |
| 5. Moments on the rudder | `ep5.py` |
| 6. Moments on the hydroplanes | `ep6.py` |
| 7. Lift on the hull | `ep7.py` |
| 8. Coupling | `ep8.py` |
| Bonus 9. The tow point (D47) | `ep9.py` |
| Bonus 10. The five events | `ep10.py` |
| Bonus 11. Race day is a measurement | `ep11.py` |
| Opening and end cards | `sting.py` |
| Trailer, thumbnails, reels | `trailer.py`, `thumbs.py`, `reels.py` |

Titles, scene order, chapter names and all texts are in `episodes.py`. Shared helpers and drawings are in `common.py`.
`series11/` keeps the first version of the series (11 episodes).

This folder is not deployed to the website (excluded in `.github/workflows/deploy-ionos.yml`).

## Setup (once)

You need Python 3.10–3.12, Node (for the data export), FFmpeg and a LaTeX install.

**macOS**
```
brew install py3cairo ffmpeg pango pkg-config node
brew install --cask mactex-no-gui
```
**Windows:** install [MiKTeX](https://miktex.org/download), [FFmpeg](https://ffmpeg.org/download.html) (add it to PATH) and Node.

Then, in this folder:
```
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Build

```
python build.py                      # all episodes, 1080p60, with music, thumbnails, descriptions
python build.py -q low               # fast 480p check of everything
python build.py -e 2 -q low          # one episode
python build.py --scene E4Blade -q low   # one scene, opens when done
python build.py --no-music           # silent versions only
```
Output lands in `out/`: the episodes (with music), `out/silent/`, thumbnails and ready-to-paste YouTube descriptions with chapters.

## Files

- `export.js`, `export2.js`, `export5.js`, `export7.js`, `export8.js`, `export9.js`, `export11.js`, `export12.js`: run the simulator engine and write `data*.json`. `build.py` runs them first, so the videos always use the current `sim/engine.js`.
- `verify.py`: recalculates the key numbers independently of the simulator; `build.py` runs it and stops if they disagree.
- `music.py`: generates a soft ambient music bed in pure numpy (no samples, no licences).
- `python build.py --publish`: copies the finished episodes to `../videos/` and writes `../videos/episodes.json`; then run `python ../tools/build_videos.py`.
- `gen_desc.py`: YouTube descriptions with chapter timestamps from the rendered scene lengths.
- `texpatch.py`: LaTeX fallback for machines without `dvisvgm`; does nothing on a normal TeX install.
- `img/`: the Isurus render and cutaway sketch from the website (`trim/assets`), plus the water mask for the cutaway.
