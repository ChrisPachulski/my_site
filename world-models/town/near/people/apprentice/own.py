"""What the smith's boy at the bellows has: his belt and the strip round his wrist are the small boy's (people/knot-d), and so is the way his tunic is painted, here of red wool with a yellow-brown band at neck, sleeves
and hem, a patch of the same brown low on his left, and the soot of the place instead of flour. His left hand lies on his hip and presses the blouse in as the tall man's does (people/shopper)."""
###############
# imports
###############
import importlib.util
import json
import os
import sys
from collections.abc import Callable

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
from paint import grain, rgb  # noqa: E402
from shape import TUNIC_AT  # noqa: E402
from wear import smooth  # noqa: E402


def lent_by(who: str) -> object:
    """People/WHO/own.py."""
    spec = importlib.util.spec_from_file_location('own_lent_by_' + who.replace('-', '_'), os.path.join(HERE, '..', who, 'own.py'))
    module = importlib.util.module_from_spec(spec)
    sys.path.insert(0, os.path.dirname(spec.origin))
    spec.loader.exec_module(module)
    return module


BOY = lent_by('knot-d')
SEEDS = 5000
OCHRE, SOOT = '#9a6a34', '#2f241d'
# what is another colour on him: the even ground of his face and his freckles, which he has none of; the patch and its soil; what has settled on shoulders, hem and seat; the cord at his neck
DYES = {'#cba686': '#b58a68', '#8f5f42': '#a97f5f', '#6a4c33': OCHRE, '#85745c': '#6b4a2b', '#a8987c': '#c9a977', '#85786a': '#5d3a30', '#8c7a5c': '#6d4534', '#8e7d63': '#6a4031', '#968a74': OCHRE}
BOY.rgb = lambda c: rgb(DYES.get(c, c))
BOY.grain = lambda *a, seed=0, **k: grain(*a, seed=seed + SEEDS, **k)
# metres from his middle and down from the shoulder, half its width and height
BOY.PATCH = (0.088, 0.735, 0.042, 0.056)
# metres wide: the band at his hem, at the ends of his sleeves, round the slit
BAND = (0.016, 0.014, 0.012)


def sooty(base: np.ndarray, a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """In front: where he wipes his hands, and dust of charcoal over his belly."""
    slow, fine = grain(a.shape, 18, seed=SEEDS + 11), grain(a.shape, 4, seed=SEEDS + 12)
    for x, y, wide, tall, much in ((-0.105, 0.540, 0.040, 0.050, 0.34), (0.090, 0.520, 0.036, 0.040, 0.22), (0.020, 0.300, 0.080, 0.060, 0.14)):
        base = BOY.over(base, SOOT, much * np.exp(-(((a - x) / wide) ** 2 + ((b - y) / tall) ** 2)) * smooth(slow + 0.8 * fine, -0.7, 1.5))
    return base


BOY.marked = sooty


###############
# called by shape.py and paint.py
###############
def pieces(b: dict, J: dict, share: Callable, X: np.ndarray, Q: np.ndarray, folder: str, size: float) -> dict:
    """The blouse pressed in under his hand, then belt and wrist strap; no purse, and the lashes everybody has, for his hair is dark."""
    lent_by('shopper').pressed(b, share, X, Q)
    out = BOY.pieces(b, J, share, X, Q, folder, size)
    return {n: p for n, p in out.items() if n in ('girdle', 'band')}


def skin(P: np.ndarray, N: np.ndarray, W: np.ndarray, names: list, J: dict, on: np.ndarray) -> tuple:
    """The small boy's knees, elbows and dusty shins; soot on both hands, most on the one that holds the pole, and a smear of it on his cheek."""
    up, tint, laid, much, dull = BOY.skin(P, N, W, names, J, on)
    cloud, fine = grain(on.shape, 16, seed=SEEDS + 21)[on], grain(on.shape, 4, seed=SEEDS + 22)[on]
    eye, dark = J['eye.L'], np.zeros(len(P))
    for g, most in (('R', 0.30), ('L', 0.20)):
        E, H = J['lowerarm01.' + g], J['wrist.' + g]
        t = ((P - E) @ (H - E)) / ((H - E) @ (H - E))
        dark = np.maximum(dark, most * (W[:, names.index('hand.' + g)] + 0.5 * W[:, names.index('forearm.' + g)] * smooth(t, 0.6, 1.0)) * smooth(cloud + 0.6 * fine, -1.3, 1.5))
    x, y = P[:, 0] - eye[0] - 0.012, P[:, 1] - eye[1] + 0.036
    smear = np.exp(-(((x + 0.5 * y) / 0.017) ** 2 + ((y - 0.5 * x) / 0.0060) ** 2)) * W[:, names.index('head')] * smooth(P[:, 2], eye[2] - 0.05, eye[2] - 0.02)
    dark = np.maximum(dark, 0.22 * smear * smooth(fine + 0.6 * cloud, -1.2, 1.0))
    # soot lies over whatever colour was there
    both = much + dark * (1 - much)
    laid = (laid * (much * (1 - dark))[:, None] + rgb(SOOT) * dark[:, None]) / np.maximum(both, 1e-6)[:, None]
    return up, tint, laid, both.clip(0, 1), np.maximum(dull, 0.5 * dark)


def banded(s: dict, col: np.ndarray, high: np.ndarray, x: np.ndarray, y: np.ndarray, k: float) -> None:
    """A band of yellow-brown wool woven into the edges of his tunic: hem, sleeves and neck, front and back."""
    cut, room = json.loads(str(s['cut'])), float(s['room'])
    for front, (c, t) in zip((True, False), TUNIC_AT):
        r = (slice(int((t - 0.004) * k), int((t + cut['long'] / room + 0.008) * k)), slice(int((c - cut['sleeve'] / room - 0.002) * k), int((c + cut['sleeve'] / room + 0.002) * k)))
        a, b = (x[r] - c) * room, (y[r] - t) * room
        cloud, line = grain(a.shape, 24, seed=SEEDS + 31 + front), grain(a.shape, 1.1, seed=SEEDS + 33 + front)
        there = (col[r].sum(-1) > 0.01).astype(float)
        hem, sleeve = smooth(cut['long'] - b, BAND[0] + 0.001, BAND[0]), smooth(cut['sleeve'] - np.abs(a), BAND[1] + 0.001, BAND[1]) * smooth(b, cut['deep'] + 0.004, cut['deep'])
        neck = smooth(np.hypot(np.maximum(np.abs(a) - cut['slit'], 0), b), BAND[2] + 0.001, BAND[2])
        on = np.maximum(np.maximum(hem, sleeve), neck) * there
        # the threads' light and dark under it stay
        grey = (col[r] / np.maximum(rgb('#7e2f22'), 0.02)).mean(-1).clip(0.55, 1.35)
        wool = rgb(OCHRE) * (0.5 + 0.5 * grey)[..., None] * (1 + 0.06 * cloud + 0.05 * line)[..., None]
        col[r] = col[r] * (1 - on[..., None]) + wool * on[..., None]
        high[r] += 0.0003 * on


def paint(s: dict, col: np.ndarray, high: np.ndarray, x: np.ndarray, y: np.ndarray, k: float) -> tuple:
    """The small boy's sheet in this one's dyes, then the bands."""
    col, high = BOY.paint(s, col, high, x, y, k)
    banded(s, col, high, x, y, k)
    return col, high
