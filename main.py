#!/usr/bin/env python3
"""Astral Age Sprint entry point.

The video for this entry is rendered at build time and shipped in the
repository as video.mp4, together with keyframes.jpg, the eight-still
sheet sampled from that video. At grade time this program does one small
job: it copies the keyframes.jpg sitting next to this script into the
output directory as entry.png, then prints the path it wrote.

The output directory comes from the MAKEFUN_OUTPUT_DIR environment
variable when it is set, and falls back to /output otherwise. The copy
is a plain byte-for-byte copy, so running the program twice into two
different directories produces identical files.
"""

import os
import shutil
import sys


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "keyframes.jpg")
    if not os.path.isfile(source):
        print("keyframes.jpg is missing next to main.py", file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    shutil.copyfile(source, target)
    print(target)
    return 0


if __name__ == "__main__":
    sys.exit(main())
