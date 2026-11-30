"""Shrink oversized WebP images in images/ without changing their proportions.

- Long side capped at 2000px (aspect ratio preserved, LANCZOS resampling).
- Re-encoded as WebP quality 82 only when it saves at least 10%.
- Never upscales, never crops.

Usage: python3 tools/optimize_images.py
"""
import io
import os
import sys

from PIL import Image

MAX_SIDE = 2000
QUALITY = 82
ROOT = os.path.join(os.path.dirname(__file__), "..", "images")


def optimize(path):
    before = os.path.getsize(path)
    im = Image.open(path)
    im.load()
    w, h = im.size
    if im.mode not in ("RGB", "RGBA"):
        im = im.convert("RGB")
    resized = max(w, h) > MAX_SIDE
    if resized:
        im.thumbnail((MAX_SIDE, MAX_SIDE), Image.LANCZOS)  # keeps aspect ratio
    buf = io.BytesIO()
    im.save(buf, "WEBP", quality=QUALITY, method=6)
    after = buf.tell()
    if not resized and after > before * 0.9:
        return before, before
    nw, nh = im.size
    if abs(nw / nh - w / h) > 0.002:
        sys.exit(f"aspect ratio changed for {path}: {w}x{h} -> {nw}x{nh}")
    with open(path, "wb") as f:
        f.write(buf.getvalue())
    return before, after


def main():
    total_before = total_after = changed = 0
    for root, _, files in os.walk(ROOT):
        for name in sorted(files):
            if name.lower().endswith(".webp"):
                b, a = optimize(os.path.join(root, name))
                total_before += b
                total_after += a
                changed += a != b
    print(f"{changed} files optimized: {total_before/1e6:.1f} MB -> {total_after/1e6:.1f} MB")


if __name__ == "__main__":
    main()
