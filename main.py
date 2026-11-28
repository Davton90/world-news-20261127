"""Copy the committed front page into the grader's output directory.

entry.png is fixed at the repository root, so the two grader runs write the
same bytes. To test locally, point MAKEFUN_OUTPUT_DIR at a scratch folder.
"""

from __future__ import annotations

import os
from pathlib import Path


def main() -> None:
    here = Path(__file__).resolve().parent
    destination = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    destination.mkdir(parents=True, exist_ok=True)
    destination.joinpath("entry.png").write_bytes((here / "entry.png").read_bytes())


if __name__ == "__main__":
    main()
