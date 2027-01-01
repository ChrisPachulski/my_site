"""The wheelwright's leather apron, after the smith's (people/talk-b/apron.py): one stiff hide laid over his fallen tunic, tied at the waist, held up at the bib's corners, and let fall. Gives apron.npz for dress.py.
python3.11 people/mouth-b/apron.py FIGURE.json BODY.npz TUNIC.npz OUT.npz, from world-models/town/near, with NEAR_LIBS as make.sh has it."""

###############
# Imports
###############

import json
import math
import os
import sys
from unittest.mock import MagicMock

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.append(os.environ['NEAR_LIBS'])
sys.modules.update({name: MagicMock() for name in ('bpy', 'mathutils', 'mathutils.bvhtree')})  # wear.py asks for them; nothing used of it here does

import numpy as np  # noqa: E402
from scipy.ndimage import gaussian_filter, gaussian_filter1d, maximum_filter  # noqa: E402
from scipy.spatial import ConvexHull, cKDTree  # noqa: E402

import cloth  # noqa: E402
import wear  # noqa: E402

###############
# Constants
###############

FIGURE, BODY, TUNIC, OUT = sys.argv[1:5]
ACROSS, STEP = 34, 0.0100                    # columns to a side; metres between rows
BIB, SKIRT = 0.310, 0.430                     # metres of hide above and below the tie
OUTLINE = [(0.0, 0.130), (0.03, 0.135), (0.10, 0.145), (0.16, 0.162), (0.215, 0.205), (0.265, 0.262), (0.310, 0.290), (0.41, 0.305), (0.58, 0.318), (0.74, 0.322)]  # down from the bib's edge: half its width, metres
OFF = 0.0055                                 # metres from the wool to the middle of the hide
BEND, WEIGHT = 1.1e-3, 1.7                   # newton metres; kg a square metre
FALLS = ((12.0, 25, 0.996), (6.0, 35, 0.998), (4.0, 60, 0.9990), (4.0, 25, 0.990))  # stiffness, frames, how much of its speed it keeps

###############
# The hide as it is cut
###############


def flat_hide() -> tuple[np.ndarray, np.ndarray, int]:
    """Each corner's place on the flat hide [row, column, (across, down)], the ids, and the row it is tied at."""
    rows = round((BIB + SKIRT) / STEP) + 1
    s = np.linspace(-1, 1, 2 * ACROSS + 1)
    down = np.linspace(0, BIB + SKIRT, rows)
    half = gaussian_filter1d(np.interp(down, *zip(*OUTLINE)), 2.2, mode='nearest')
    below = np.clip((down - BIB) / SKIRT, 0, 1)
    edge_l = 0.0040 * np.sin(down * 23 + 1) + 0.0022 * np.sin(down * 61)
    edge_r = 0.0045 * np.sin(down * 19 + 4) + 0.0020 * np.sin(down * 53 + 2)
    wide = half[:, None] + np.where(s < 0, edge_r[:, None], edge_l[:, None]) * below[:, None] ** 0.5
    u = s * wide
    hem = 0.010 * np.sin(s * 4.1 + 0.6) + 0.005 * np.sin(s * 11 + 2) - 0.030 * np.abs(s) ** 6  # cut with one long stroke, and not quite level
    top = 0.013 * (1 - s**2)                                                                   # cut hollow at the throat
    v = down[:, None] + hem * below[:, None] ** 3 + top * np.clip(1 - down[:, None] / 0.12, 0, 1)
    return np.stack([u, v], -1), np.arange(rows * len(s)).reshape(rows, len(s)), round(BIB / STEP)


def threads(ids: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Neighbours, three in a row, squares' diagonals, squares."""
    pair = lambda a, b: np.stack([a.ravel(), b.ravel()], 1)  # noqa: E731
    links = np.concatenate([pair(ids[:-1], ids[1:]), pair(ids[:, :-1], ids[:, 1:])])
    runs = np.concatenate([np.stack([a.ravel(), b.ravel(), c.ravel()], 1) for a, b, c in ((ids[:-2], ids[1:-1], ids[2:]), (ids[:, :-2], ids[:, 1:-1], ids[:, 2:]))])
    across = np.concatenate([pair(ids[:-1, :-1], ids[1:, 1:]), pair(ids[1:, :-1], ids[:-1, 1:])])
    quads = np.stack([ids[:-1, :-1], ids[1:, :-1], ids[1:, 1:], ids[:-1, 1:]], -1).reshape(-1, 4)
    return links, runs, across, quads


###############
# Him under it
###############


def worn(figure: str, body: str, tunic: str) -> dict:
    """What the hide falls on, without arms, and the heights that matter."""
    b, t = np.load(body), np.load(tunic)
    said = json.load(open(figure))['person'].get('clothes', {}).get('apron', {})
    names, W, V = [str(n) for n in b['names']], b['W'], b['V'][:13380]
    J = dict(zip([str(n) for n in b['jnames']], b['J']))
    arms = W[:13380][:, [names.index(n + s) for n in ('upperarm.', 'forearm.', 'hand.') for s in 'LR']].sum(1)
    F = cloth.tris(b['F'])
    X = t['X'] if 'X' in t.files else t['tunic.V']
    Q = cloth.tris(t['quads'] if 'quads' in t.files else t['tunic.T'])
    tied = json.loads(str(t['cut']))['at'] if 'cut' in t.files else said.get('tie', 1.0)
    return {'V': V, 'F': F[(arms[F] < 0.5).all(1)], 'X': X, 'Q': Q, 'trunk': V[arms < 0.3], 'arms': arms, 'J': J, 'tie': said.get('tie', tied), 'top': said.get('top', J['neck01'][1] - 0.125)}


def slice_round(P: np.ndarray, y: float, thick: float = 0.012) -> np.ndarray:
    """What bends nowhere inward round him at height y, from the front's middle by his left: [(x, z)], closed."""
    near = P[np.abs(P[:, 1] - y) < thick][:, [0, 2]]
    ring = near[ConvexHull(near).vertices]
    a = np.arctan2(ring[:, 0], ring[:, 1] - near[:, 1].mean())
    ring = ring[np.argsort(a)]
    return np.concatenate([ring, ring[:1]])


def walked(ring: np.ndarray, off: float) -> tuple[np.ndarray, np.ndarray]:
    """The ring off metres further out, by length from where it crosses his middle in front: lengths, places."""
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(ring, axis=0), axis=1))])
    at = np.linspace(0, s[-1], 721)
    P = np.stack([np.interp(at, s, ring[:, k]) for k in (0, 1)], 1)
    P = np.stack([gaussian_filter1d(P[:-1, k], 7, mode='wrap') for k in (0, 1)], 1)
    way = np.roll(P, -1, 0) - np.roll(P, 1, 0)
    out = np.stack([-way[:, 1], way[:, 0]], 1) / np.maximum(np.linalg.norm(way, axis=1), 1e-9)[:, None]
    out = out * np.sign((out * (P - P.mean(0))).sum(1).mean())
    P = P + out * off
    front = np.where(P[:, 1] > P[:, 1].mean(), np.abs(P[:, 0]), 9).argmin()
    P = np.roll(P, 360 - front, axis=0)
    step = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    return step - step[360], P


def laid(flat: np.ndarray, him: dict, tie: int) -> np.ndarray:
    """The hide put roughly where it goes: down his front from the tie each way, each row bent round him."""
    P = np.concatenate([him['X'][np.abs(him['X'][:, 0]) < 0.30], him['trunk']])
    ys = np.arange(him['tie'] - 0.60, him['top'] + 0.05, 0.004)
    rings = [walked(slice_round(P, y), OFF + 0.004) for y in ys]
    fore = np.array([np.interp(0, s, R[:, 1]) for s, R in rings])
    i0 = np.abs(ys - him['tie']).argmin()
    fore[:i0] = np.maximum.accumulate(fore[: i0 + 1][::-1])[1:][::-1]  # below the tie it hangs from what stands out furthest above
    far = np.concatenate([[0], np.cumsum(np.hypot(np.diff(ys), np.diff(gaussian_filter1d(fore, 3))))])
    far = far[i0] - far  # metres down the hide from the tie, less above it
    middle = flat.shape[1] // 2
    G = np.zeros((*flat.shape[:2], 3))
    for j in range(len(flat)):
        y = np.interp(flat[j, :, 1] - flat[tie, middle, 1], far[::-1], ys[::-1])
        k = np.abs(ys - y[middle]).argmin()
        s, R = rings[k]
        G[j] = np.stack([np.interp(flat[j, :, 0], s, R[:, 0]), y, np.interp(flat[j, :, 0], s, R[:, 1]) + (fore[k] - np.interp(0, s, R[:, 1]))], 1)
    return np.stack([gaussian_filter1d(G[..., c], 1.5, axis=0, mode='nearest') for c in range(3)], -1)


def rumpled(flat: np.ndarray, tie: int) -> np.ndarray:
    """The few broad bends a hide keeps from hanging on its nail, for it to fall from: metres forward, more to the hem."""
    u, v = flat[..., 0], flat[..., 1] - flat[tie, flat.shape[1] // 2, 1]
    low = np.clip(v / 0.40, 0, 1)
    out = 0.026 * low * np.sin(u * 15.5 + 0.7 + 1.5 * v) + 0.010 * low * np.sin(u * 31 + 2.0) + 0.020 * low**2
    out = out + 0.012 * np.exp(-(((v + 0.055) / 0.022) ** 2)) * (1 + 0.4 * np.sin(u * 14 + 1)) + 0.009 * np.exp(-(((v + 0.115) / 0.024) ** 2)) * np.sin(u * 9 + 1)
    return np.stack([0 * u, 0 * u, np.maximum(out, 0)], -1)


###############
# Let fall
###############


def fallen(flat: np.ndarray, ids: np.ndarray, tie: int, G: np.ndarray, him: dict) -> tuple[np.ndarray, np.ndarray]:
    """Where it comes to lie, and its squares."""
    links, runs, across, quads = threads(ids)
    on = np.concatenate([flat.reshape(-1, 2) * [1, -1], np.zeros((ids.size, 1))], 1)
    sheet = cloth.Sheet(G.reshape(-1, 3), on, links, runs, across, STEP, weight=WEIGHT, bend=BEND, give=4e-7, skew=2e-5)
    sheet.L = np.linalg.norm(on[sheet.S[:, 0]] - on[sheet.S[:, 1]], axis=1)  # its columns are not all as wide
    V = np.concatenate([him['V'], him['X']])
    T = np.concatenate([him['F'], him['Q'] + len(him['V'])])
    waist = ids[tie - 1 : tie + 2].ravel()
    corner = ids[:3, 4:-4].ravel()  # all its upper edge: a hide as stiff as this does not fold between two straps
    pin = np.concatenate([waist, corner])
    drawn = G.reshape(-1, 3)[waist] - [0, 0, 0.003]
    up = G.reshape(-1, 3)[corner] + [0, 0.005, 0.002]  # drawn up by its straps: let down as the smith's is, it buckled inward over this man's chest
    strap = np.tile(np.abs(np.arange(ids.shape[1])[4:-4] - ids.shape[1] // 2) > 22, 3)
    firm = np.concatenate([np.full(len(waist), 0.5), np.where(strap, 0.35, 0.12)])
    held = lambda f: (pin, np.concatenate([drawn, up]), firm)  # noqa: E731
    soft = sheet.aB.copy()
    for stiff, many, damp in FALLS:
        sheet.aB = soft / stiff
        sheet.run(many, lambda f: (V, T), held, lift=OFF, mu=0.35, thick=1e-4, say=40, steps=24, every=8, reach=0.016, damp=damp)
    return wear.eased(sheet.X, wear.edges(quads), 4), quads


def set_in(X: np.ndarray, flat: np.ndarray, quads: np.ndarray, tie: int) -> np.ndarray:
    """The bends years have set in the hide, always away from him: two or three long ones down the skirt, its sides and lower corners curling outward."""
    u, v = flat[..., 0], flat[..., 1] - flat[tie, flat.shape[1] // 2, 1]
    s = u / np.abs(u).max(axis=1, keepdims=True)
    low = np.clip(v / 0.30, 0, 1) ** 1.3
    long_ = 0.5 + 0.5 * np.sin(u * 19 + 0.8 + 1.7 * v + 0.5 * np.sin(v * 9))
    small = 0.5 + 0.5 * np.sin(u * 43 + 2.1 - 3.0 * v)
    curl = np.clip((np.abs(s) - 0.80) / 0.20, 0, 1) ** 2
    hem = np.clip((v - 0.36) / 0.09, 0, 1) ** 2
    out = low * (0.0230 * long_**1.4 + 0.0040 * small) + curl * low * (0.017 + 0.012 * np.sin(v * 13 + s)) + hem * (0.006 + 0.009 * np.sin(u * 11 + 2))
    out = out + 0.0085 * np.exp(-(((v - 0.040 - 0.10 * u**2) / 0.011) ** 2)) * np.clip(1 - np.abs(s) ** 3, 0, 1) + 0.0075 * np.exp(-(((v + 0.050 + 0.12 * u) / 0.012) ** 2)) * np.clip(1.1 - np.abs(s), 0, 1)
    n = wear.normals(X, wear.tris(quads))
    n = n * np.sign(n[:, 2].mean())
    return X + n * np.maximum(out, 0).reshape(-1, 1)


def rough(X: np.ndarray, ids: np.ndarray, tie: int) -> float:
    """How sharply the bib is broken: of its corners the worst hundredth, millimetres off the middle of their neighbours."""
    G = X.reshape(*ids.shape, 3)[:tie]
    off = [np.linalg.norm(G[1:-1, 1:-1] - (a + b) / 2, axis=2) for a, b in ((G[2:, 1:-1], G[:-2, 1:-1]), (G[1:-1, 2:], G[1:-1, :-2]))]
    return round(float(np.quantile(np.maximum(*off), 0.99)) * 1000, 2)


def over_wool(X: np.ndarray, quads: np.ndarray, him: dict, shape: tuple[int, int]) -> np.ndarray:
    """The hide swelling out, broadly and never corner by corner, wherever a fold of the tunic still comes through it."""
    wool, out = him['X'], wear.normals(him['X'], him['Q'])
    links, moved, swell = wear.edges(quads), np.zeros_like(X), np.zeros(shape)
    n = wear.eased(wear.normals(X, wear.tris(quads)), links, 12)
    n = n / np.linalg.norm(n, axis=1, keepdims=True) * np.sign(n[:, 2].mean())
    for _ in range(5):
        far, i = cKDTree(wool).query(X + moved, k=6)
        facing = (out[i] * n[:, None]).sum(2) > 0.2  # not the far side of a fold
        need = np.where((far < 0.022) & facing, ((wool[i] - (X + moved)[:, None]) * n[:, None]).sum(2) + OFF - 0.001, 0)
        need = np.sort(need, axis=1)[:, -3].clip(0, 0.006)     # a single edge of a fold asks for nothing
        swell = swell + gaussian_filter(maximum_filter(need.reshape(shape), 3), 3.0, mode='nearest')
        moved = n * gaussian_filter(swell, (6.0, 3.0), mode='nearest').reshape(-1, 1)      # it runs out over a hand's breadth, with no step
    print('LIFTED', int((np.linalg.norm(moved, axis=1) > 0.001).sum()), 'corners, at most', np.linalg.norm(moved, axis=1).max().round(4))
    return X + moved


def filled(X: np.ndarray, ids: np.ndarray) -> np.ndarray:
    """The hollow under the bib's upper edge drawn out to where a hide hung from two straps would go straight; broadly, so that a narrow crease stays."""
    Z = X[:, 2].reshape(ids.shape)
    out, (a, b) = np.zeros(ids.shape), (1, 16)
    t = np.linspace(0, 1, b - a + 1)[:, None]
    out[a : b + 1] = np.maximum(Z[a] * (1 - t) + Z[b] * t + 0.004 * np.sin(np.pi * t) - Z[a : b + 1], 0)
    out = 0.90 * gaussian_filter(out, (1.2, 4.0), mode='nearest')
    print('FILLED at most', round(float(out.max()) * 1000, 1), 'mm')
    return X + np.stack([0 * out, 0 * out, out], -1).reshape(-1, 3)


###############
# Run
###############

FLAT, IDS, TIE = flat_hide()
HIM = worn(FIGURE, BODY, TUNIC)
LAID = laid(FLAT, HIM, TIE) + rumpled(FLAT, TIE)
HUNG, QUADS = fallen(FLAT, IDS, TIE, LAID, HIM)
BENT = set_in(HUNG, FLAT, QUADS, TIE)
FELL = filled(over_wool(BENT, QUADS, HIM, IDS.shape), IDS)
if rough(FELL, IDS, TIE) > 5:
    raise SystemExit(f'Error: the bib is broken into ragged folds, {rough(FELL, IDS, TIE)} mm, limit 5')
print('APRON rough, mm: laid', rough(LAID, IDS, TIE), 'fallen', rough(HUNG, IDS, TIE), 'set', rough(BENT, IDS, TIE), 'lifted', rough(FELL, IDS, TIE))
np.savez_compressed(OUT, X=FELL, hung=HUNG, laid=LAID.reshape(-1, 3), flat=FLAT.reshape(-1, 2), quads=QUADS, ids=IDS, tie=TIE, bib=BIB, at=HIM['tie'])
print('APRON', len(QUADS), 'squares, tied at', round(float(HIM['tie']), 3), 'from', FELL[:, 1].min().round(3), 'to', FELL[:, 1].max().round(3), 'wide', np.ptp(FELL[:, 0]).round(3), 'moved at most', np.linalg.norm(FELL - LAID.reshape(-1, 3), axis=1).max().round(3))