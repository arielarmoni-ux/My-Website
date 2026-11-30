"""Shrink only very large WebP images in images/, keeping quality and proportions.

- Images whose long side is 2600px or less are left untouched (no recompression).
- Larger images are scaled down to 2600px on the long side (aspect ratio
  preserved, LANCZOS) and saved as WebP quality 88. Enough for retina screens.
- Never upscales, never crops.

Usage: python3 tools/optimize_images.py
"""
import io
import os
import sys

from PIL import Image

MAX_SIDE = 2600
QUALITY = 88
ROOT = os.path.join(os.path.dirname(__file__), "..", "images")


def optimize(path):
    before = os.path.getsize(path)
    with Image.open(path) as im:
        im.load()
        w, h = im.size
        if max(w, h) <= MAX_SIDE:
            return before, before
        if im.mode not in ("RGB", "RGBA"):
            im = im.convert("RGB")
        im.thumbnail((MAX_SIDE, MAX_SIDE), Image.LANCZOS)  # keeps aspect ratio
        nw, nh = im.size
        if abs(nw / nh - w / h) > 0.002:
            sys.exit(f"aspect ratio changed for {path}: {w}x{h} -> {nw}x{nh}")
        buf = io.BytesIO()
        im.save(buf, "WEBP", quality=QUALITY, method=6)
    with open(path, "wb") as f:
        f.write(buf.getvalue())
    return before, buf.tell()


def main():
    total_before = total_after = changed = 0
    for root, _, files in os.walk(ROOT):
        for name in sorted(files):
            if name.lower().endswith(".webp"):
                b, a = optimize(os.path.join(root, name))
                total_before += b
                total_after += a
                changed += a != b
    print(f"{changed} large files resized: {total_before/1e6:.1f} MB -> {total_after/1e6:.1f} MB")


if __name__ == "__main__":
    main()
