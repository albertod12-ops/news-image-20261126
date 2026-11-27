"""Entry point: render the front page and copy it to the output dir.

Runs draw.py (same directory) with the current Python, then copies
the rendered entry.png into MAKEFUN_OUTPUT_DIR (default /output).
Standard library only.
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path


def main():
    here = Path(__file__).resolve().parent
    drawer = here / "draw.py"
    rendered = here / "entry.png"
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    run = subprocess.run([sys.executable, str(drawer), str(rendered)],
                         cwd=str(here), check=False,
                         capture_output=True, text=True)
    if run.returncode != 0:
        sys.stderr.write(run.stdout)
        sys.stderr.write(run.stderr)
        raise SystemExit(f"draw.py failed with exit code {run.returncode}")
    if run.stdout.strip():
        print(run.stdout.strip())
    target = out_dir / "entry.png"
    shutil.copyfile(rendered, target)
    print(f"copied entry.png to {target}")


if __name__ == "__main__":
    main()
