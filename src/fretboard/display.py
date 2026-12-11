"""Show a figure in a Quarto (Jupyter) code cell, as SVG for the web and EPUB and PDF for LaTeX.

Needs IPython (the ``book`` dependency group) and ``rsvg-convert`` (librsvg) on the PATH.
"""

from __future__ import annotations

import base64
import shutil
import subprocess


def svg_to_pdf(svg: str) -> bytes:
    """Convert an SVG document to PDF bytes with ``rsvg-convert``."""
    exe = shutil.which("rsvg-convert")
    if exe is None:
        raise RuntimeError("rsvg-convert not found; install librsvg (apt install librsvg2-bin)")
    return subprocess.run(
        [exe, "-f", "pdf"], input=svg.encode(), capture_output=True, check=True
    ).stdout


def show(svg: str) -> None:
    """Display ``svg`` with both an SVG and a PDF representation; Quarto picks per format."""
    from IPython.display import display

    pdf = base64.b64encode(svg_to_pdf(svg)).decode("ascii")
    display({"image/svg+xml": svg, "application/pdf": pdf}, raw=True)
