from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path

DEFAULT_PREAMBLE = r"""
\usetikzlibrary{arrows.meta, positioning, shapes, shapes.geometric, calc, fit, backgrounds}
"""

LATEX_TEMPLATE = r"""\documentclass[tikz,border=2pt]{{standalone}}
\usepackage{{tikz}}
{preamble}
\begin{{document}}
{tikz}
\end{{document}}
"""


class ConversionError(RuntimeError):
    """Raised when TikZ to JPEG conversion fails."""


def _require_tool(name: str) -> str:
    path = shutil.which(name)
    if path is None:
        raise ConversionError(
            f"Required tool '{name}' was not found on PATH. "
            "Install TeX Live and Ghostscript (see README)."
        )
    return path


def _run(command: list[str], *, cwd: Path) -> None:
    result = subprocess.run(
        command,
        cwd=cwd,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        output = (result.stdout or "") + (result.stderr or "")
        raise ConversionError(
            f"Command failed ({' '.join(command)}):\n{output.strip()}"
        )


def _build_latex_document(tikz: str, preamble: str) -> str:
    stripped = tikz.strip()
    if not stripped:
        raise ConversionError("TikZ input is empty.")

    # Accept either a full tikzpicture environment or raw TikZ commands.
    if r"\begin{tikzpicture}" not in stripped:
        stripped = f"\\begin{{tikzpicture}}\n{stripped}\n\\end{{tikzpicture}}"

    return LATEX_TEMPLATE.format(tikz=stripped, preamble=preamble.strip())


def _compile_pdf(tex_path: Path, workdir: Path) -> Path:
    pdflatex = _require_tool("pdflatex")
    _run(
        [
            pdflatex,
            "-interaction=nonstopmode",
            "-halt-on-error",
            "-output-directory",
            str(workdir),
            str(tex_path),
        ],
        cwd=workdir,
    )
    pdf_path = workdir / f"{tex_path.stem}.pdf"
    if not pdf_path.exists():
        raise ConversionError("pdflatex completed but no PDF was produced.")
    return pdf_path


def _pdf_to_jpeg(pdf_path: Path, jpeg_path: Path, *, dpi: int, quality: int) -> None:
    gs = shutil.which("gs")
    if gs:
        _run(
            [
                gs,
                "-dNOPAUSE",
                "-dBATCH",
                "-dSAFER",
                "-sDEVICE=jpeg",
                f"-r{dpi}",
                f"-dJPEGQ={quality}",
                f"-sOutputFile={jpeg_path}",
                str(pdf_path),
            ],
            cwd=pdf_path.parent,
        )
        return

    magick = shutil.which("magick") or shutil.which("convert")
    if magick:
        _run(
            [
                magick,
                "-density",
                str(dpi),
                str(pdf_path),
                "-quality",
                str(quality),
                str(jpeg_path),
            ],
            cwd=pdf_path.parent,
        )
        return

    raise ConversionError(
        "Neither Ghostscript (gs) nor ImageMagick (magick/convert) was found on PATH."
    )


def convert_tikz_to_jpeg(
    tikz: str,
    output_path: str | Path,
    *,
    dpi: int = 600,
    quality: int = 95,
    preamble: str = DEFAULT_PREAMBLE,
) -> Path:
    """Compile TikZ source to a JPEG file at the requested resolution."""
    if dpi <= 0:
        raise ValueError("dpi must be a positive integer")
    if not 1 <= quality <= 100:
        raise ValueError("quality must be between 1 and 100")

    _require_tool("pdflatex")
    output = Path(output_path).expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)

    latex_source = _build_latex_document(tikz, preamble)

    with tempfile.TemporaryDirectory(prefix="tikz2jpeg-") as tmp:
        workdir = Path(tmp)
        tex_path = workdir / "diagram.tex"
        tex_path.write_text(latex_source, encoding="utf-8")
        pdf_path = _compile_pdf(tex_path, workdir)
        jpeg_tmp = workdir / "diagram.jpg"
        _pdf_to_jpeg(pdf_path, jpeg_tmp, dpi=dpi, quality=quality)
        output.write_bytes(jpeg_tmp.read_bytes())

    return output
