"""The room's four stone maps, in one grey strip: src/world/stone.webp, 512 px a map, one under another, each tiling.

Made from CC0 scans by ambientCG (ambientcg.com, licence docs.ambientcg.com/license), which are not kept here:
  python3 scripts/room-stone-maps.py <folder with one sub-folder an asset, its 1K-JPG set unpacked in it> <out.webp>
A map is brightness and height in one number about one half; rig.js (STONE_MAPS) and the floor read them in the order of MAPS."""
############### Imports ###############
import glob
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

############### Constants ###############
SIZE = 512        # px, a map's side
LIMIT = 262_000   # bytes, the whole strip
FOLDER, OUT = sys.argv[1:3]
# name: [(asset, weight)], how strong it ends up, how much of its broad light and dark is kept
MAPS = {
    "travertine": ([("Travertine009", 1.0), ("Concrete044D", 0.35)], 0.17, 0.25),
    "marble": ([("Marble012", 1.0), ("Marble016", -0.45)], 0.16, 0.5),
    "granite": ([("Granite001A", 1.0)], 0.16, 0.0),
    "plaster": ([("Concrete044D", 1.0), ("Plaster003", 0.6)], 0.15, 0.5),
}


############### Functions ###############
def level(asset: str, keep: float) -> np.ndarray:
    """One scan as a tiling field, most of its broad light and dark taken out so the tile does not show, its spread made one."""
    path = glob.glob(f"{FOLDER}/{asset}/*_Color.jpg")[0]
    whole = Image.open(path).convert("L")
    side = min(whole.size)
    square = whole.crop((0, 0, side, side)).resize((SIZE, SIZE), Image.LANCZOS)
    field = np.asarray(square, dtype=np.float64)
    tiled = Image.fromarray(np.tile(field, (3, 3)).astype(np.uint8)).filter(ImageFilter.GaussianBlur(SIZE / 7))
    broad = np.asarray(tiled, dtype=np.float64)[SIZE : 2 * SIZE, SIZE : 2 * SIZE]
    flat = field - (1.0 - keep) * broad
    return (flat - flat.mean()) / flat.std()


def blend(parts: list[tuple[str, float]], spread: float, keep: float) -> np.ndarray:
    """The scans of one map weighted together about one half."""
    total = sum(weight * level(asset, keep) for asset, weight in parts)
    unit = (total - total.mean()) / total.std()
    soft = spread * np.clip(unit, -3.0, 2.6)
    return 0.5 + soft - soft.mean()


def save_under(strip: Image.Image, out: str, limit: int) -> tuple[int, int]:
    """Saves at the best quality that stays under limit bytes; returns that quality and the size."""
    for quality in range(80, 5, -3):
        strip.save(out, quality=quality, method=6)
        if os.path.getsize(out) < limit:
            return quality, os.path.getsize(out)
    raise ValueError(f"no quality keeps {out} under {limit} bytes")


############### Build ###############
fields = [blend(*spec) for spec in MAPS.values()]
grey = (np.clip(np.concatenate(fields), 0, 1) * 255).round().astype(np.uint8)
quality, size = save_under(Image.fromarray(grey).convert("RGB"), OUT, LIMIT)
print(", ".join(MAPS), "| quality", quality, "|", size, "bytes")
