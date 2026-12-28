"""The photographs laid over a room's own paints, from the raw files as they were downloaded (world-models/town/SOURCES.md says where from).

Each set comes out as color.webp and relief.webp (red and green the normal, blue the roughness) in public/world/village/sets, a wood as its colour alone, a painting and a bust's
surface each as one picture; with each it prints what src/world/village/interiors/sets.js has to know of it: its means. PHOTO_RAW names the raw files' folder.
Names after the script's own make only those: python3 scripts/make-photos.py garland minatia-polla.
"""
############### what it needs
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
RAW = Path(os.environ.get('PHOTO_RAW', ROOT.parent / 'village-refs' / 'cc0'))
OUT = ROOT / 'public' / 'world' / 'village' / 'sets'
# name: the asset, how wide it is kept in pixels, the quality of its colour and of its relief (0: not kept, sets.js reads it off the colour), how much of its colour is kept (a wall may be green with moss)
# Only what its own page says was photographed: many of the site's plasters, marbles and terrazzos are "Procedural", which is to say drawn by a program.
SETS = {
    'wood': ('Wood060', 640, 42, 0, 1.0),
    'marble': ('Marble026', 768, 42, 40, 1.0),
}
# A painting inside its museum's frame: left, top, right, bottom in the photograph's pixels, then how wide it is kept and its quality
PAINTINGS = {
    'garland': ('met/247008-garland-room-L.jpg', (68, 62, 3474, 2560), 1856, 58),
    'shield-bearer': ('met/247011-woman-shield-room-H.jpg', (578, 300, 2490, 3578), 1152, 62),
    'kithara': ('met/247009-kithara-room-H.jpg', (132, 98, 3550, 3630), 1640, 54),
    'muse': ('getty-70.AG.92-muse.jpg', (100, 112, 2912, 4526), 1024, 62),
    'dice-players': ('tavern/pompeii-dice-players.jpg', (4, 4, 1457, 1152), 1184, 58),
    'harbour': ('customs/stabiae-harbour.jpg', (10, 8, 2088, 1942), 1216, 52),
    'terentius-neo': ('counting-house/terentius-neo-and-wife.jpg', (112, 126, 2194, 2462), 1344, 70),
    'grotto': ('met-room-m/DP-24001_004.jpg', (2708, 556, 3888, 2770), 1000, 82),
    'town-gate': ('met/247017-cubiculum-wall-b.jpg', (1388, 264, 2268, 1594), 880, 76),
    'thetis-forge': ('assay/thetis-forge-naples-9529.jpg', (10, 6, 2376, 3034), 1280, 58),
    'wheat-and-fruit': ('bakery/247005-wheat-peristyle.jpg', (454, 228, 3009, 3705), 1088, 72),
    'peristyle-vessel': ('smithy/247007-vessel-peristyle.jpg', (372, 476, 3112, 3486), 1152, 66),
    'nauny-weighing': ('tenement/nauny-weighing-DT11633.jpg', (20, 62, 3790, 2762), 1408, 60),
    'woman-doorway': ('getty-83.AG.222.4.2-woman-in-doorway.jpg', (228, 369, 3213, 3483), 1280, 64),
    'bird-and-ivy': ('post/245840-bird-and-ivy.jpg', (629, 480, 3413, 3579), 1088, 68),
}
RELIEFS = {'minatia-polla': 60, 'hera-barberini': 60, 'aristophanes-menander': 64, 'homer': 60, 'plato': 60, 'antinous-dionysus': 60, 'togate-man': 60, 'julius-caesar': 78, 'miltiades': 60, 'helmeted-man': 74, 'marcus-aurelius': 62, 'roman-lady': 64, 'herakles-farnese': 60, 'chrysippos': 62, 'unnamed-man': 62, 'phocion': 60}
ONLY = frozenset(sys.argv[1:])


############### one of each
def linear(a: np.ndarray) -> np.ndarray:
    """sRGB bytes as light, 0 to 1."""
    c = a / 255
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def kept(pic: Image.Image, path: Path, quality: int) -> int:
    """Written as WebP, and how many bytes that came to."""
    path.parent.mkdir(parents=True, exist_ok=True)
    pic.save(path, 'WEBP', quality=quality, method=6)
    return path.stat().st_size


def photographed(name: str, asset: str, wide: int, colour: int, relief: int, keep: float) -> str:
    """A set's two pictures, and its line for sets.js."""
    part = {k: Image.open(RAW / 'acg' / asset / f'{asset}_1K-JPG_{k}.jpg').resize((wide, wide), Image.Resampling.LANCZOS) for k in ('Color', 'NormalGL', 'Roughness')}
    normal, rough = np.asarray(part['NormalGL'].convert('RGB')), np.asarray(part['Roughness'].convert('L'))
    flat = Image.blend(part['Color'].convert('L').convert('RGB'), part['Color'].convert('RGB'), keep)
    two = Image.fromarray(np.dstack([normal[..., 0], normal[..., 1], rough]))
    size = kept(flat, OUT / name / 'color.webp', colour), kept(two, OUT / name / 'relief.webp', relief) if relief else 0
    mean = linear(np.asarray(flat).astype(float)).mean(axis=(0, 1))
    return f"{name}: {{ mean: [{', '.join(f'{v:.4f}' for v in mean)}], rough: {rough.mean() / 255:.3f} }}, {size[0]} and {size[1]} bytes"


def wanted(name: str) -> bool:
    """Whether this run makes it: every one, or those named after the script."""
    return not ONLY or name in ONLY


def painted(name: str, source: str, box: tuple[int, int, int, int], wide: int, quality: int) -> str:
    """A painting alone, out of its frame."""
    pic = Image.open(RAW / source).convert('RGB').crop(box)
    small = pic.resize((wide, round(wide * pic.height / pic.width)), Image.Resampling.LANCZOS)
    return f"{name}: {small.width} by {small.height}, {kept(small, OUT / name / 'color.webp', quality)} bytes"


def carved(name: str, quality: int) -> str:
    """What world-models/town/interiors/scan.py laid out of a scan."""
    return f"{name}: {kept(Image.fromarray(np.load(RAW / f'{name}-relief.npy')), OUT / name / 'relief.webp', quality)} bytes"


############### all of them
print('\n'.join(photographed(name, *how) for name, how in SETS.items() if wanted(name)))
print('\n'.join(painted(name, *how) for name, how in PAINTINGS.items() if wanted(name)))
print('\n'.join(carved(name, quality) for name, quality in RELIEFS.items() if wanted(name) and (RAW / f'{name}-relief.npy').exists()))
