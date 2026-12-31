# Cloth let down over a body: small steps, one pass of corrections a step (XPBD, Macklin and others 2019). Lengths in metres, seconds, kilograms.
# A sheet is corners joined along its threads: a stretch between neighbours, a slacker one across each square, and a stiffness against bending over three in a row.
# What it falls on is a mesh that may move; it is met by its nearest triangle, from outside.
import numpy as np
from numba import njit, prange

G = -9.81


@njit(cache=True, fastmath=True)
def _near(p, a, b, c):
    """The spot of the triangle nearest p: its two weights."""
    ab, ac, ap = b - a, c - a, p - a
    d1, d2 = (ab * ap).sum(), (ac * ap).sum()
    if d1 <= 0 and d2 <= 0:
        return 0.0, 0.0
    bp = p - b
    d3, d4 = (ab * bp).sum(), (ac * bp).sum()
    if d3 >= 0 and d4 <= d3:
        return 1.0, 0.0
    vc = d1 * d4 - d3 * d2
    if vc <= 0 and d1 >= 0 and d3 <= 0:
        return d1 / (d1 - d3 + 1e-18), 0.0
    cp = p - c
    d5, d6 = (ab * cp).sum(), (ac * cp).sum()
    if d6 >= 0 and d5 <= d6:
        return 0.0, 1.0
    vb = d5 * d2 - d1 * d6
    if vb <= 0 and d2 >= 0 and d6 <= 0:
        return 0.0, d2 / (d2 - d6 + 1e-18)
    va = d3 * d6 - d5 * d4
    if va <= 0 and (d4 - d3) >= 0 and (d5 - d6) >= 0:
        w = (d4 - d3) / ((d4 - d3) + (d5 - d6) + 1e-18)
        return 1.0 - w, w
    k = 1.0 / (va + vb + vc + 1e-18)
    return vb * k, vc * k


@njit(cache=True, fastmath=True)
def _cells(V0, V1, T, lo, n, size, r):
    """Every cell's triangles, those within r of it: where each cell's list begins, and the lists."""
    many = np.zeros(n[0] * n[1] * n[2] + 1, np.int64)
    box = np.zeros((len(T), 6), np.int64)
    for t in range(len(T)):
        for k in range(3):
            a, b = 1e9, -1e9
            for j in range(3):
                a = min(a, V0[T[t, j], k], V1[T[t, j], k])
                b = max(b, V0[T[t, j], k], V1[T[t, j], k])
            box[t, k] = max(0, int((a - r - lo[k]) / size))
            box[t, k + 3] = min(n[k] - 1, int((b + r - lo[k]) / size))
        for x in range(box[t, 0], box[t, 3] + 1):
            for y in range(box[t, 1], box[t, 4] + 1):
                for z in range(box[t, 2], box[t, 5] + 1):
                    many[(x * n[1] + y) * n[2] + z + 1] += 1
    first = np.cumsum(many)
    at = first[:-1].copy()
    out = np.zeros(first[-1], np.int32)
    for t in range(len(T)):
        for x in range(box[t, 0], box[t, 3] + 1):
            for y in range(box[t, 1], box[t, 4] + 1):
                for z in range(box[t, 2], box[t, 5] + 1):
                    c = (x * n[1] + y) * n[2] + z
                    out[at[c]] = t
                    at[c] += 1
    return first, out


@njit(cache=True, fastmath=True, parallel=True)
def _touch(P, V, N, T, lo, n, size, r, first, lists, hit, wts):
    """Each corner's nearest triangle within r, or -1."""
    for i in prange(len(P)):
        c = np.zeros(3, np.int64)
        ok = True
        for k in range(3):
            c[k] = int((P[i, k] - lo[k]) / size)
            ok = ok and 0 <= c[k] < n[k] and P[i, k] >= lo[k]
        hit[i] = -1
        if not ok:
            continue
        cell = (c[0] * n[1] + c[1]) * n[2] + c[2]
        best = r * r
        for q in range(first[cell], first[cell + 1]):
            t = lists[q]
            a, b, d = V[T[t, 0]], V[T[t, 1]], V[T[t, 2]]
            u, v = _near(P[i], a, b, d)
            e = P[i] - (a * (1 - u - v) + b * u + d * v)
            far = (e * e).sum()
            if far < best:
                best, hit[i], wts[i, 0], wts[i, 1] = far, t, u, v


@njit(cache=True, fastmath=True)
def _pairs(P, near, rest, h, most):
    """Corners within near of each other that are not neighbours on the sheet."""
    lo = np.array([P[:, k].min() for k in range(3)]) - near
    n = np.array([int((P[:, k].max() - lo[k]) / near) + 2 for k in range(3)])
    size = 1
    while size < 2 * len(P):
        size *= 2
    head = np.full(size, -1, np.int64)
    nxt = np.full(len(P), -1, np.int64)
    key = np.zeros((len(P), 3), np.int64)
    out = np.zeros((most, 2), np.int32)
    m = 0
    for i in range(len(P)):
        for k in range(3):
            key[i, k] = int((P[i, k] - lo[k]) / near)
        for x in range(-1, 2):
            for y in range(-1, 2):
                for z in range(-1, 2):
                    c = ((key[i, 0] + x) * 73856093 ^ (key[i, 1] + y) * 19349663 ^ (key[i, 2] + z) * 83492791) & (size - 1)
                    j = head[c]
                    while j >= 0:
                        if key[j, 0] == key[i, 0] + x and key[j, 1] == key[i, 1] + y and key[j, 2] == key[i, 2] + z:
                            d = P[i] - P[j]
                            if (d * d).sum() < near * near:
                                e = rest[i] - rest[j]
                                if (e * e).sum() > h * h and m < most:
                                    out[m, 0], out[m, 1] = i, j
                                    m += 1
                        j = nxt[j]
        c = (key[i, 0] * 73856093 ^ key[i, 1] * 19349663 ^ key[i, 2] * 83492791) & (size - 1)
        nxt[i], head[c] = head[c], i
    return out[:m]


@njit(cache=True, fastmath=True)
def _steps(X, U, w, dt, steps, S, L, aS, B, aB, pin, to0, to1, hold, C0, C1, CN, T, hit, wts, lift, mu, pairs, thick, muS, damp, tack):
    n = len(X)
    P = X.copy()
    a1, a2 = aS / (dt * dt), aB / (dt * dt)
    for s in range(steps):
        k = (s + 1) / steps
        for i in range(n):
            if w[i] > 0:
                U[i, 1] += G * dt
            for c in range(3):
                U[i, c] *= damp
                P[i, c] = X[i, c] + U[i, c] * dt
        for q0 in range(len(S)):
            q = q0 if s % 2 else len(S) - 1 - q0
            i, j = S[q, 0], S[q, 1]
            d0, d1, d2 = P[i, 0] - P[j, 0], P[i, 1] - P[j, 1], P[i, 2] - P[j, 2]
            l = (d0 * d0 + d1 * d1 + d2 * d2) ** 0.5 + 1e-12
            f = (l - L[q]) / ((w[i] + w[j] + a1[q]) * l)
            gi, gj = w[i] * f, w[j] * f
            P[i, 0] -= gi * d0; P[i, 1] -= gi * d1; P[i, 2] -= gi * d2      # noqa: E702
            P[j, 0] += gj * d0; P[j, 1] += gj * d1; P[j, 2] += gj * d2      # noqa: E702
        for q in range(len(B)):
            a, b, c = B[q, 0], B[q, 1], B[q, 2]
            m = w[a] + w[c] + 4 * w[b] + a2[q]
            for e in range(3):
                f = (P[a, e] + P[c, e] - 2 * P[b, e]) / m
                P[a, e] -= w[a] * f
                P[c, e] -= w[c] * f
                P[b, e] += 2 * w[b] * f
        for q in range(len(pairs)):
            i, j = pairs[q, 0], pairs[q, 1]
            d = P[i] - P[j]
            l2 = (d * d).sum()
            if l2 < thick * thick:
                l = l2 ** 0.5 + 1e-9
                f = (thick - l) / l / (w[i] + w[j] + 1e-12)
                P[i] += w[i] * f * d
                P[j] -= w[j] * f * d
                slip = (P[i] - X[i]) - (P[j] - X[j])
                slip = slip - d * ((slip * d).sum() / (l * l))
                g = muS / (w[i] + w[j] + 1e-12)
                P[i] -= w[i] * g * slip
                P[j] += w[j] * g * slip
        for q in range(len(pin)):
            i = pin[q]
            if hold[q] > 0:
                for e in range(3):
                    P[i, e] += hold[q] * (to0[q, e] + (to1[q, e] - to0[q, e]) * k - P[i, e])
        k0 = s / steps
        for i in range(n):
            t = hit[i]
            if t < 0 or w[i] == 0:
                continue
            u, v = wts[i, 0], wts[i, 1]
            A, B_, D = T[t, 0], T[t, 1], T[t, 2]
            base = (1 - u - v) * (C0[A] + (C1[A] - C0[A]) * k) + u * (C0[B_] + (C1[B_] - C0[B_]) * k) + v * (C0[D] + (C1[D] - C0[D]) * k)
            nn = (1 - u - v) * CN[A] + u * CN[B_] + v * CN[D]
            nn = nn / ((nn * nn).sum() ** 0.5 + 1e-12)
            far = ((P[i] - base) * nn).sum()
            if far < lift[i]:
                push = min(lift[i] - far, 0.002)
                P[i] += nn * push
                was = (1 - u - v) * (C0[A] + (C1[A] - C0[A]) * k0) + u * (C0[B_] + (C1[B_] - C0[B_]) * k0) + v * (C0[D] + (C1[D] - C0[D]) * k0)
                slip = (P[i] - X[i]) - (base - was)
                slip = slip - nn * (slip * nn).sum()
                l = (slip * slip).sum() ** 0.5
                if l > 0:
                    P[i] -= slip * min(1.0, mu[i] * max(push, tack) / l)
            if P[i, 1] < 0.012:
                P[i, 1] = 0.012
        most = 4.0 * dt
        for i in range(n):
            d = P[i] - X[i]
            l = (d * d).sum() ** 0.5
            if l > most:
                d = d * (most / l)
            for c in range(3):
                U[i, c] = d[c] / dt
                X[i, c] += d[c]
                P[i, c] = X[i, c]


def normals(V, T):
    f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    N = np.zeros_like(V)
    for k in range(3):
        np.add.at(N, T[:, k], f)
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)


def tris(F):
    F = np.asarray(F)
    return F if F.shape[1] == 3 else np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]])


class Sheet:
    """rest: each corner's place on the flat cloth (its panel as the third number, so that two that lie on each other are not neighbours); runs: rows of three corners along a thread;
    across: the squares' diagonals. weight: kg a square metre; bend: newton metres; give: how far a thread stretches, m/N; skew: a square's diagonal."""

    def __init__(self, X, rest, links, runs, across, h, weight=0.30, bend=6e-5, give=2e-6, skew=6e-3, mass=None):
        self.X, self.U, self.rest, self.h = X.astype(float).copy(), np.zeros_like(X, float), rest.astype(float), h
        self.w = np.full(len(X), 1.0 / (weight * h * h)) if mass is None else 1.0 / mass
        S = np.concatenate([links, across])
        self.S = S.astype(np.int32)
        self.L = np.concatenate([np.full(len(links), h), np.full(len(across), h * 2 ** 0.5)])
        self.aS = np.concatenate([np.full(len(links), give), np.full(len(across), skew)])
        r = np.random.default_rng(3).permutation(len(S))      # in no order, or it pulls to one side
        self.S, self.L, self.aS = self.S[r], self.L[r], self.aS[r]
        self.B = runs.astype(np.int32)
        self.aB = np.full(len(runs), h * h / bend)

    def run(self, frames, collider, pins=None, lift=0.004, mu=0.45, thick=None, damp=0.9995, every=5, steps=25, dt=1 / 60, say=None, muS=0.12, reach=0.022, tack=0.0004):
        """collider(f): (V, triangles) at frame f. pins(f): (corners, where to, how firmly 0..1) at frame f."""
        thick = thick or self.h * 0.72
        n = len(self.X)
        lift = np.broadcast_to(np.asarray(lift, float), (n,)).copy()
        mu = np.broadcast_to(np.asarray(mu, float), (n,)).copy()
        hit, wts = np.full(n, -1, np.int64), np.zeros((n, 2))
        V0, T = collider(0)
        for f in range(frames):
            V1, T = collider(f + 1)
            lo = np.minimum(V0.min(0), V1.min(0)) - 0.05
            size = 0.02
            dims = ((np.maximum(V0.max(0), V1.max(0)) + 0.05 - lo) / size).astype(np.int64) + 1
            first, lists = _cells(V0, V1, T, lo, dims, size, reach)
            N = normals((V0 + V1) / 2, T)
            a = pins(f) if pins else (np.zeros(0, int), np.zeros((0, 3)), np.zeros(0))
            b = pins(f + 1) if pins else a
            for s in range(0, steps, every):
                k0, k1 = s / steps, (s + every) / steps
                C0, C1 = V0 + (V1 - V0) * k0, V0 + (V1 - V0) * k1
                _touch(self.X, C0, N, T, lo, dims, size, reach, first, lists, hit, wts)
                pairs = _pairs(self.X, thick * 1.5, self.rest, self.h * 1.6, n * 24) if thick > 0 else np.zeros((0, 2), np.int32)
                _steps(self.X, self.U, self.w, dt / steps, every, self.S, self.L, self.aS, self.B, self.aB, np.asarray(b[0], np.int64), a[1] + (b[1] - a[1]) * k0, a[1] + (b[1] - a[1]) * k1, np.asarray(b[2], float), C0, C1, N, T, hit, wts, lift, mu, pairs, thick, muS, damp, tack)
            V0 = V1
            if say and f % say == 0:
                e = np.linalg.norm(self.X[self.S[:, 0]] - self.X[self.S[:, 1]], axis=1) / self.L
                print('FRAME', f, 'stretch', np.percentile(e, [1, 50, 99]).round(3), 'speed', np.linalg.norm(self.U, axis=1).mean().round(3), 'low', self.X[:, 1].min().round(3), flush=True)
        return self.X
