"""Entry point for the Sum 26 v3 submission.

Copies the pre-rendered entry.png from this repository into the output
directory. Standard library only: the grading server installs nothing,
so this file must not import Pillow, draw.py, or any third-party module.
"""
import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    src = os.path.join(here, "entry.png")
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)


if __name__ == "__main__":
    main()
