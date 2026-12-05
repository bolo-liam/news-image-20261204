#!/usr/bin/env python3
"""Copy the baked entry.png next to this file to /output/entry.png.

Stdlib only: no PIL, no fonts, no network. The image is pre-rendered
locally by render.py and shipped in the repo.
"""
import os
import shutil


def find_source():
    """Locate entry.png beside this file, else in the working directory."""
    here = os.path.dirname(os.path.abspath(__file__))
    for candidate in (os.path.join(here, "entry.png"),
                      os.path.join(os.getcwd(), "entry.png")):
        if os.path.isfile(candidate):
            return candidate
    raise FileNotFoundError("entry.png not found next to main.py or in cwd")


def main():
    src = find_source()
    try:
        os.makedirs("/output", exist_ok=True)
        dst = "/output/entry.png"
        shutil.copyfile(src, dst)
    except OSError:
        # Fallback for environments where /output is not writable.
        out_dir = os.path.join(os.getcwd(), "output")
        os.makedirs(out_dir, exist_ok=True)
        shutil.copyfile(src, os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
