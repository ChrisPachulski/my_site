"""The floor's four maps, in one grey strip: src/world/floor.webp, 1024 px a map, one under another, each tiling.

Drawn from numbers read off photographs of the Pantheon's paving (no scan or photograph goes in):
  python3 scripts/room-floor-maps.py src/world/floor.webp
veins in a net, veins in a run (how deep inside a vein a spot is, a half at its edge), porphyry's crystals, wear; read by paving.js."""
############### Imports ###############
import os
import sys

import numpy as np
from PIL import Image

############### Constants ###############
N = 1024          # px, a map's side
LIMIT = 205_000   # bytes, the whole strip
QUIET = 0.2       # what lies under this in a vein map is never drawn
OUT = sys.argv[1]
KEPT = {"net": 1024, "run": 1024, "crystals": 512, "wear": 384}  # px, the detail each map keeps
# lumps across and along the bed; the matrix's half width between them in tiles (about 2 m each), where it is quiet and in a swarm; how deep it can go
NET = [(4, 7, 0.0012, 0.0085, 1.0), (9, 16, 0.0004, 0.0078, 0.97), (21, 37, 0.0, 0.0048, 0.92), (46, 80, 0.0, 0.0024, 0.84)]
RUN = [(2, 9, 0.0010, 0.0060, 1.0), (4, 21, 0.0004, 0.0054, 0.97), (8, 46, 0.0, 0.0034, 0.92), (17, 98, 0.0, 0.0018, 0.84)]
ROWS, COLS = np.mgrid[0:N, 0:N]
X = (COLS + 0.5) / N
Y = (ROWS + 0.5) / N


############### Functions ###############
def spread(low: float, high: float, slope: float, seed: int, stretch: float = 1.0, turn: float = 0.0) -> np.ndarray:
    """Tiling noise with waves from low to high a tile, drawn out along its bed by stretch, its spread made one."""
    waves = np.fft.fft2(np.random.default_rng(seed).standard_normal((N, N)))
    across, along = np.meshgrid(np.fft.fftfreq(N) * N, np.fft.fftfreq(N) * N)
    u = across * np.cos(turn) + along * np.sin(turn)
    v = along * np.cos(turn) - across * np.sin(turn)
    k = np.hypot(u * stretch, v) + 1e-9
    field = np.real(np.fft.ifft2(waves * np.where((k >= low) & (k <= high), k**-slope, 0)))
    return field / field.std()


def rise(t: np.ndarray) -> np.ndarray:
    """From nought to one about nought."""
    return 1 / (1 + np.exp(-t))


def cells(x: np.ndarray, y: np.ndarray, grid: tuple[int, int], seed: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """For a tile broken into cells: how far the nearest wall is (in tiles), the cell's own number, how near that wall lies to the bed."""
    gx, gy = grid
    chance = np.random.default_rng(seed)
    px, py, number = (chance.random((gy, gx)) for _ in range(3))
    x, y = x * gx, y * gy
    ix, iy = np.floor(x).astype(int), np.floor(y).astype(int)
    seeds = [(ix + i + 0.95 * px[(iy + j) % gy, (ix + i) % gx], iy + j + 0.95 * py[(iy + j) % gy, (ix + i) % gx], number[(iy + j) % gy, (ix + i) % gx]) for j in range(-2, 3) for i in range(-2, 3)]
    far = np.stack([(sx - x) ** 2 + (sy - y) ** 2 for sx, sy, _ in seeds])
    own = far.argmin(0)
    ox, oy, value = (np.choose(own, [s[k] for s in seeds]) for k in range(3))
    wall, lie, scale = np.full(x.shape, 1e9), np.zeros(x.shape), np.ones(x.shape)
    for sx, sy, _ in seeds:
        ex, ey = sx - ox, sy - oy
        length = np.maximum(np.hypot(ex, ey), 1e-6)
        other = length > 1e-5
        gap = np.where(other, (((sx + ox) / 2 - x) * ex + ((sy + oy) / 2 - y) * ey) / length, 1e9)
        slope = np.where(other, np.hypot(ex / length * gx, ey / length * gy), 1.0)  # cells are not square: back to tiles
        nearer = gap < wall
        lie = np.where(nearer, (ey / length * gy / slope) ** 2, lie)
        wall = np.where(nearer, gap, wall)
        scale = np.where(nearer, slope, scale)
    return wall / scale, value, lie


def breccia(shear: float, nets: list[tuple[int, int, float, float, float]], bend: float, rough: float, seed: int) -> np.ndarray:
    """A pale stone crushed and drawn out along its bed: big lumps parted by threads, and swarms where small ones float in the dark."""
    off_x = bend * spread(1, 6, 1.6, seed) + 0.30 * bend * spread(5, 30, 1.6, seed + 1) + rough * spread(25, 200, 1.4, seed + 2)
    off_y = bend / shear * spread(1, 6, 1.6, seed + 3) + 0.22 * bend * spread(5, 30, 1.6, seed + 4) + rough * spread(25, 200, 1.4, seed + 5)
    swarm = rise(1.9 * spread(1.5, 12, 0.8, seed + 6, stretch=1.9 * shear) - 0.75)
    layers = []
    for k, (gx, gy, quiet, crowd, deep) in enumerate(nets):
        away, value, along = cells(X + off_x, Y + off_y, (gx, gy), seed + 20 + k)
        here = np.clip(swarm + 0.22 * spread(2, 12, 1.0, seed + 40 + k, stretch=shear), 0, 1) ** (1.0 + 0.4 * k)
        wisp = rise(1.8 * spread(5, 70, 0.9, seed + 60 + k, stretch=2 * shear) - 0.2)
        width = (quiet + crowd * here * (0.35 + 1.3 * value)) * (0.25 + 1.3 * wisp) * (0.35 + 0.65 * along)
        layers.append(np.clip(0.5 + 0.5 * (width - away) / (0.0018 + 0.35 * crowd * (0.4 + here)) - 0.13 * (1 - here) ** 3, 0, 1) * deep)
    return np.maximum(np.maximum.reduce(layers), QUIET)


def crystals(count: int, seed: int) -> np.ndarray:
    """Porphyry: pale laths in twos and threes on a clouded ground, and a few lumps of an older rock."""
    side = 2 * N
    chance = np.random.default_rng(seed)
    crowd = rise(1.6 * spread(1, 8, 1.0, seed) - 0.4)
    laths = np.zeros((side, side))
    made = 0
    while made < count:
        cx, cy = chance.random(2) * side
        if chance.random() > crowd[int(cy / 2) % N, int(cx / 2) % N]:
            continue
        for _ in range(chance.integers(1, 4)):
            long = min(26.0, 3.2 * np.exp(0.62 * chance.standard_normal()) + 1.6)
            wide, turn, pale = long * chance.uniform(0.35, 0.8), chance.random() * np.pi, chance.uniform(0.35, 1.0)
            reach = int(long) + 3
            ys, xs = np.mgrid[-reach : reach + 1, -reach : reach + 1]
            u, v = np.abs(xs * np.cos(turn) + ys * np.sin(turn)), np.abs(ys * np.cos(turn) - xs * np.sin(turn))
            body = np.clip(np.minimum(np.minimum(long - u, wide - v), 0.35 * long + 0.62 * wide - 0.35 * u - 0.9 * v) + 0.5, 0, 1)
            at = np.ix_((int(cy + chance.normal() * long * 1.3) + ys[:, 0]) % side, (int(cx + chance.normal() * long * 1.3) + xs[0]) % side)
            laths[at] = np.maximum(laths[at], body * pale)
            made += 1
    small = laths.reshape(N, 2, N, 2).mean((1, 3))
    away, value, _ = cells(X + 0.02 * spread(2, 30, 1.4, seed + 1), Y + 0.02 * spread(2, 30, 1.4, seed + 2), (5, 5), seed + 3)
    lump = np.where(value > 0.72, np.clip(80 * away - 2.6, 0, 1), 0) * (0.5 + 0.4 * value)
    return 0.30 + 0.045 * spread(1, 10, 1.2, seed + 4) + 0.62 * small * (1 - 0.5 * lump) + 0.16 * lump


def wear(seed: int) -> np.ndarray:
    """Over about 0.7 a crack; under about 0.34 scuffs and pits; clouds between."""
    off = [0.035 * spread(1, 12, 1.7, seed + k) + 0.0015 * spread(20, 160, 1.2, seed + k + 1) for k in (0, 2)]
    away, _, _ = cells(X + off[0], Y + off[1], (3, 3), seed + 4)
    crack = np.clip(1 - away / 0.006, 0, 1) * rise(5 * (spread(1, 4, 0.8, seed + 5) - 0.1))
    turns = np.random.default_rng(seed).random(9) * np.pi
    scuffs = [np.clip(0.5 * spread(3, 170, 0.35, seed + 20 + k, stretch=0.06, turn=t) - 1.25, 0, 1) * rise(4 * (spread(1, 5, 1.0, seed + 40 + k) - 0.4)) for k, t in enumerate(turns)]
    pits = np.clip(1.2 * (spread(40, 200, 0.2, seed + 60) - 3.1), 0, 1) * rise(3 * spread(1, 6, 1.0, seed + 61))
    return 0.42 + 0.07 * spread(1, 40, 1.3, seed + 62) - 0.42 * np.maximum(0.7 * np.maximum.reduce(scuffs), pits) + 0.58 * crack


def grey(field: np.ndarray, keep: int) -> np.ndarray:
    """A map as bytes, with only the detail of one keep px a side."""
    whole = Image.fromarray((np.clip(field, 0, 1) * 255).round().astype(np.uint8))
    return np.asarray(whole.resize((keep, keep), Image.LANCZOS).resize((N, N), Image.BICUBIC) if keep < N else whole)


def save_under(strip: Image.Image, out: str, limit: int) -> tuple[int, int]:
    """Saves at the best quality that stays under limit bytes; returns that quality and the size."""
    for quality in range(60, 4, -2):
        strip.save(out, quality=quality, method=6)
        if os.path.getsize(out) < limit:
            return quality, os.path.getsize(out)
    raise ValueError(f"no quality keeps {out} under {limit} bytes")


############### Build ###############
fields = {
    "net": breccia(1.7, NET, 0.030, 0.0012, 140),
    "run": breccia(4.5, RUN, 0.030, 0.0010, 300),
    "crystals": crystals(5200, 900),
    "wear": wear(1200),
}
strip = Image.fromarray(np.concatenate([grey(field, KEPT[name]) for name, field in fields.items()])).convert("RGB")
quality, size = save_under(strip, OUT, LIMIT)
print(", ".join(fields), "| quality", quality, "|", size, "bytes")
