"""make.fun entry — "Sum up 27 November's world news in one image".

The image is entry.png beside this file: a one-page newspaper of Friday
27 November 2026, drawn by tools/render_entry.py and committed as the bytes to
submit. The program runs twice and must write the same bytes both times, so it
only copies the committed image to /output/entry.png.

Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:

    python main.py
    MAKEFUN_OUTPUT_DIR=out python main.py
"""

from __future__ import annotations

import os
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT_DIR = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))

OUT_DIR.mkdir(parents=True, exist_ok=True)
shutil.copyfile(HERE / "entry.png", OUT_DIR / "entry.png")
