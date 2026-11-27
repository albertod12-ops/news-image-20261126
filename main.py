#!/usr/bin/env python3
"""Sum 26 entrypoint: copy-only, standard library only.

The server installs nothing and runs with no network. This program only
copies the finished entry.png from the repository into the output
directory, so it works with nothing but the standard library.
"""
import os
import shutil

here = os.path.dirname(os.path.abspath(__file__))
out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
os.makedirs(out, exist_ok=True)
shutil.copy(os.path.join(here, "entry.png"), os.path.join(out, "entry.png"))
