"""Entry point: copy the pre-rendered front page to the output dir.

The server runs with standard library only (no Pillow installed), so
this entrypoint does NOT run draw.py: it copies the entry.png already
rendered and committed in this repository into MAKEFUN_OUTPUT_DIR
(default /output). Standard library only.
"""

import os
import shutil
from pathlib import Path


def main():
    here = Path(__file__).resolve().parent
    rendered = here / "entry.png"
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.png"
    shutil.copyfile(rendered, target)
    print(f"copied entry.png to {target}")


if __name__ == "__main__":
    main()
