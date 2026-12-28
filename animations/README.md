# Isurus video series

3Blue1Brown-style explainer videos of the maths behind the Isurus human-powered submarine, made with [Manim](https://www.manim.community/). Every number and curve comes from the live simulator (`../sim/engine.js`), so the videos match hsrwsubmarine.de/sim.

| Episode | File | Scenes |
|---|---|---|
| 1. How the simulator works | `isurus.py` | `S0Intro` … `S7Air` |
| 2. Three design decisions | `isurus2.py` | `E2S0Title` … `E2S4Summary` |
| 3. Why the sub wants to roll | `isurus2.py` | `E3S0Title` … `E3S3Fix` |
| 4. The tow point (D47) | `isurus4.py` | `E4S0Title` … `E4S4Wrap` |
| 5. Steering and depth | `isurus5.py` | `E5S0Title` … `E5S5Summary` |
| 6. Weight and buoyancy | `isurus6.py` | `E6S0Title` … |
| 7. Added mass | `isurus7.py` | `E7S0Title` … |
| 8. Viscous drag | `isurus8.py` | `E8S0Title` … |
| 9. Propeller thrust | `isurus9.py` | `E9S0Title` … `E9S4Summary` |
| 10. The five events | `isurus10.py` | `E10S0Title` … `E10S5Summary` |
| 11. Race day is a measurement | `isurus11.py` | `E11S0Title` … `E11S4Summary` |
| Shared opening and end card | `isurus_sting.py` | `Sting`, `EndCard` |
| Thumbnails | `thumbs.py` | `Thumb1` … `Thumb11` |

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
python build.py --scene E2S1Pitch -q low   # one scene, opens when done
python build.py --no-music           # silent versions only
```
Output lands in `out/`: the episodes (with music), `out/silent/`, thumbnails and ready-to-paste YouTube descriptions with chapters.

## Files

- `export.js`, `export2.js`, `export5.js`, `export7.js`, `export8.js`, `export9.js`, `export11.js`: run the simulator engine and write `data*.json`. `build.py` runs them first, so the videos always use the current `sim/engine.js`.
- `verify.py`: recalculates the key numbers independently of the simulator; `build.py` runs it and stops if they disagree.
- `music.py`: generates a soft ambient music bed in pure numpy (no samples, no licences).
- `gen_desc.py`: YouTube descriptions with chapter timestamps from the rendered scene lengths.
- `texpatch.py`: LaTeX fallback for machines without `dvisvgm`; does nothing on a normal TeX install.
- `img/`: the Isurus render and cutaway sketch from the website (`trim/assets`), plus the water mask for the cutaway.
