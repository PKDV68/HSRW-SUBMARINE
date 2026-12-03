"""LaTeX setup for the Isurus animations.
With a normal TeX install (MacTeX, MiKTeX, TeX Live) dvisvgm exists and Manim's default path is used.
Without dvisvgm (e.g. a bare Linux sandbox) MathTex is compiled with pdflatex and converted with pdftocairo."""
import re
import shutil
import subprocess
from pathlib import Path
from manim import config, TexTemplate
import manim.utils.tex_file_writing as tfw


def _convert_to_svg(dvi_file: Path, extension: str, page: int = 1) -> Path:
    result = dvi_file.with_suffix(".svg")
    if not result.exists():
        subprocess.run(["pdftocairo", "-svg", "-f", str(page), "-l", str(page), str(dvi_file), str(result)],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if not result.exists():
        raise ValueError(f"pdftocairo could not convert {dvi_file}")
    _strokes_to_fills(result)
    return result


_LINE = re.compile(r'<path fill="none" stroke-width="([\d.]+)"[^>]*?d="M ([-\d.e]+) ([-\d.e]+) L ([-\d.e]+) ([-\d.e]+) "([^>]*)/>')


def _strokes_to_fills(svg: Path) -> None:
    """Fraction bars and radical overlines come out as stroked lines; Manim fills glyphs and
    drops strokes, so turn each straight stroked line into a thin filled rectangle."""
    def rect(m):
        w, x0, y0, x1, y1, rest = float(m[1]), *map(float, m.group(2, 3, 4, 5)), m[6]
        h = w / 2
        if abs(y1 - y0) < 1e-6:
            d = f"M {x0} {y0-h} L {x1} {y0-h} L {x1} {y0+h} L {x0} {y0+h} Z"
        elif abs(x1 - x0) < 1e-6:
            d = f"M {x0-h} {y0} L {x0+h} {y0} L {x0+h} {y1} L {x0-h} {y1} Z"
        else:
            return m[0]
        return f'<path fill="rgb(0%, 0%, 0%)" fill-opacity="1" d="{d}"{rest}/>'
    txt = svg.read_text()
    svg.write_text(_LINE.sub(rect, txt))


if shutil.which("dvisvgm") is None:
    tfw.convert_to_svg = _convert_to_svg
    TEMPLATE = TexTemplate(tex_compiler="pdflatex", output_format=".pdf")
    TEMPLATE.add_to_preamble(r"\usepackage{amsmath,amssymb}")
    config.tex_template = TEMPLATE
