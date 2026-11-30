"""Build projects.json from list.txt and images/<folder>/info.txt.

projects.json lets the site load every project title and image list with one
request, instead of one request per project and HEAD requests per image.
list.txt and info.txt stay the source of truth: run this after adding a
project, changing a title in info.txt, or adding/removing images.

Usage: python3 tools/build_index.py
"""
import json
import os

from PIL import Image

ROOT = os.path.join(os.path.dirname(__file__), "..")


def main():
    with open(os.path.join(ROOT, "list.txt"), encoding="utf-8") as f:
        folders = [line.strip() for line in f if line.strip()]

    projects = []
    for folder in folders:
        base = os.path.join(ROOT, "images", folder)
        title = folder
        info = os.path.join(base, "info.txt")
        if os.path.exists(info):
            with open(info, encoding="utf-8-sig") as f:
                first = f.readline().strip()
                if first:
                    title = first
        sizes = []
        n = 1
        while os.path.exists(os.path.join(base, f"{n:02d}.webp")):
            with Image.open(os.path.join(base, f"{n:02d}.webp")) as im:
                sizes.append(list(im.size))
            n += 1
        projects.append({"folder": folder, "title": title, "sizes": sizes})

    with open(os.path.join(ROOT, "projects.json"), "w", encoding="utf-8") as f:
        json.dump({"projects": projects}, f, ensure_ascii=False, separators=(",", ":"))
    print(f"projects.json: {len(projects)} projects, {sum(len(p['sizes']) for p in projects)} images")


if __name__ == "__main__":
    main()
