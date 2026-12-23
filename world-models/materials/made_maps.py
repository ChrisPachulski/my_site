"""The furniture's three detail maps in one grey strip, src/world/stations/made.webp: 512 px each, tiling, one under
another, oak grain, marble veins, cast metal. Made from CC0 scans by ambientCG (ambientcg.com, licence
docs.ambientcg.com/license), not kept here: python3 made_maps.py <folder of unpacked 1K-JPG sets> <out.webp>"""
###############
# setup
###############
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

SIZE = 512                                                      # px a map
LIMIT = 120_000                                                 # bytes the strip may take
SCANS = Path(sys.argv[1])
OUT = Path(sys.argv[2])
# (asset, map, weight) of each strip in the order _made.js reads them, and the spread it ends with about one half
MAPS = [
    ([("Wood051", "Displacement", 1.0), ("Wood051", "Color", 0.5)], 0.19),
    ([("Marble012", "Color", 1.0)], 0.17),
    ([("Metal046A", "Roughness", 1.0), ("Metal046A", "Color", 0.7)], 0.17),
]


###############
# the maps
###############
def level(asset: str, kind: str) -> np.ndarray:
    """One scan as a tiling field, its broad light and dark taken out so the tile does not show."""
    im = Image.open(SCANS / asset / f"{asset}_1K-JPG_{kind}.jpg").convert("L").resize((SIZE, SIZE), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.55))
    a = np.asarray(im, dtype=np.float64)
    wide = Image.fromarray(np.tile(a, (3, 3)).astype(np.uint8)).filter(ImageFilter.GaussianBlur(SIZE / 5))
    b = a - np.asarray(wide, dtype=np.float64)[SIZE:2 * SIZE, SIZE:2 * SIZE]
    return (b - b.mean()) / b.std()


def blend(parts: list[tuple[str, str, float]], spread: float) -> np.ndarray:
    """The weighted scans as one map about a mean of one half."""
    a = sum(w * level(asset, kind) for asset, kind, w in parts)
    b = 0.5 + spread * np.clip((a - a.mean()) / a.std(), -2.8, 2.8)
    return b - b.mean() + 0.5


def save(strip: Image.Image, out: Path) -> tuple[int, int]:
    """Writes the best quality that keeps under LIMIT; returns it with the bytes."""
    for q in range(80, 5, -3):
        strip.save(out, quality=q, method=6)
        if os.path.getsize(out) < LIMIT:
            return q, os.path.getsize(out)
    return 0, os.path.getsize(out)


###############
# run
###############
rows = np.concatenate([blend(parts, spread) for parts, spread in MAPS])
strip = Image.fromarray((np.clip(rows, 0, 1) * 255).round().astype(np.uint8)).convert("RGB")
quality, size = save(strip, OUT)
print("wrote", OUT, "quality", quality, size, "bytes")
