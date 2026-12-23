# The site's six detail maps, in one grey strip: src/world/village/detail.webp, 512 px a map, one under another, each
# tiling. Made from CC0 scans by ambientCG (ambientcg.com, licence docs.ambientcg.com/license), which are not kept here:
#   python3 detail_maps.py <folder with one sub-folder an asset, its 1K-JPG set unpacked in it> <out.webp>
# A map is one number a spot, brightness and height together, about a mean of one half: the shader (src/world/village/finish.js)
# darkens the paint with it and bends the light by its slope. Order, top to bottom, as finish.js reads them: MAPS.
import glob
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

SIZE = 512
# name: [(asset, map, weight, turned a quarter)], how strong it ends up
MAPS = [
    ('stone', [('Concrete044D', 'Color', 1.0, 0), ('Travertine009', 'Color', 0.55, 0)], 0.17),
    ('plaster', [('Plaster003', 'Displacement', 0.6, 0), ('Plaster003', 'Color', 1.0, 0)], 0.15),
    ('wood', [('Wood051', 'Displacement', 1.0, 0)], 0.18),
    ('bark', [('Bark012', 'Displacement', 1.0, 0), ('Bark012', 'Color', 0.5, 0)], 0.20),
    ('ground', [('Ground079S', 'Color', 1.0, 0), ('Ground079S', 'Displacement', 0.4, 0)], 0.19),
    ('rock', [('Rock030', 'Color', 1.0, 0)], 0.17),
]


def level(folder, asset, kind):
    """One scan as a tiling 512 field: its broad light and dark taken out, so the tile does not show, and its spread made one."""
    path = glob.glob('%s/%s/*_%s.jpg' % (folder, asset, kind))[0]
    im = Image.open(path).convert('L')
    im = im.crop((0, 0, min(im.size), min(im.size))).resize((SIZE, SIZE), Image.LANCZOS)
    a = np.asarray(im, dtype=np.float64)
    wide = Image.fromarray(np.tile(a, (3, 3)).astype(np.uint8)).filter(ImageFilter.GaussianBlur(SIZE / 7))
    a = a - np.asarray(wide, dtype=np.float64)[SIZE:2 * SIZE, SIZE:2 * SIZE]
    return (a - a.mean()) / a.std()


def main(folder, out):
    strip = []
    for name, parts, spread in MAPS:
        a = sum(w * (np.rot90(level(folder, asset, kind)) if turned else level(folder, asset, kind)) for asset, kind, w, turned in parts)
        a = (a - a.mean()) / a.std()
        a = 0.5 + spread * np.clip(a, -3.0, 2.6)
        strip.append(a - a.mean() + 0.5)
        print('%-8s %s' % (name, ', '.join(sorted({p[0] for p in parts}))))
    im = Image.fromarray((np.clip(np.concatenate(strip), 0, 1) * 255).round().astype(np.uint8)).convert('RGB')
    for q in range(70, 5, -2):                                      # the best that keeps under 290,000 bytes
        im.save(out, quality=q, method=6)
        if os.path.getsize(out) < 290000:
            print('quality', q, os.path.getsize(out), 'bytes')
            break


main(*sys.argv[1:])
