# Cloth let down over a body: small steps, one pass of corrections a step (XPBD, Macklin and others 2019). Lengths in metres, seconds, kilograms.
# A sheet is corners joined along its threads: a stretch between neighbours, a slacker one across each square, and a stiffness against bending over three in a row.
# What it falls on is a mesh that may move; it is met by its nearest triangle, from outside.
import numpy as np
from numba import njit, prange

G = -9.81


@njit(cache=True, fastmath=True)
def _near(px, py, pz, ax, ay, az, bx, by, bz, cx, cy, cz):
    """The spot of the triangle a b c nearest p: its two weights. In plain numbers, as all of these loops are: a small array made for every corner at every step was most of their time, and made by many threads
    at once it broke the memory (31 December 2026)."""
    ux, uy, uz, vx, vy, vz = bx - ax, by - ay, bz - az, cx - ax, cy - ay, cz - az
    qx, qy, qz = px - ax, py - ay, pz - az
    d1, d2 = ux * qx + uy * qy + uz * qz, vx * qx + vy * qy + vz * qz
    if d1 <= 0 and d2 <= 0:
        return 0.0, 0.0
    qx, qy, qz = px - bx, py - by, pz - bz
    d3, d4 = ux * qx + uy * qy + uz * qz, vx * qx + vy * qy + vz * qz
    if d3 >= 0 and d4 <= d3:
        return 1.0, 0.0
    vc = d1 * d4 - d3 * d2
    if vc <= 0 and d1 >= 0 and d3 <= 0:
        return d1 / (d1 - d3 + 1e-18), 0.0
    qx, qy, qz = px - cx, py - cy, pz - cz
    d5, d6 = ux * qx + uy * qy + uz * qz, vx * qx + vy * qy + vz * qz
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
def _touch(P, V, N, T, lo, n, size, r, first, lists, hit, wts, part, one, heeds):
    """Each corner's nearest triangle within r of those whose part is this one, or -1; and -1 for whoever does not heed it."""
    for i in prange(len(P)):
        px, py, pz = P[i, 0], P[i, 1], P[i, 2]
        hit[i] = -1
        if not heeds[i]:
            continue
        x, y, z = int((px - lo[0]) / size), int((py - lo[1]) / size), int((pz - lo[2]) / size)
        if not (px >= lo[0] and py >= lo[1] and pz >= lo[2] and 0 <= x < n[0] and 0 <= y < n[1] and 0 <= z < n[2]):
            continue
        cell = (x * n[1] + y) * n[2] + z
        best = r * r
        for q in range(first[cell], first[cell + 1]):
            t = lists[q]
            if part[t] != one:
                continue
            a, b, d = T[t, 0], T[t, 1], T[t, 2]
            u, v = _near(px, py, pz, V[a, 0], V[a, 1], V[a, 2], V[b, 0], V[b, 1], V[b, 2], V[d, 0], V[d, 1], V[d, 2])
            k = 1 - u - v
            ex, ey, ez = px - (V[a, 0] * k + V[b, 0] * u + V[d, 0] * v), py - (V[a, 1] * k + V[b, 1] * u + V[d, 1] * v), pz - (V[a, 2] * k + V[b, 2] * u + V[d, 2] * v)
            far = ex * ex + ey * ey + ez * ez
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
                            if (P[i, 0] - P[j, 0]) ** 2 + (P[i, 1] - P[j, 1]) ** 2 + (P[i, 2] - P[j, 2]) ** 2 < near * near:
                                if (rest[i, 0] - rest[j, 0]) ** 2 + (rest[i, 1] - rest[j, 1]) ** 2 + (rest[i, 2] - rest[j, 2]) ** 2 > h * h and m < most:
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
            d0, d1, d2 = P[i, 0] - P[j, 0], P[i, 1] - P[j, 1], P[i, 2] - P[j, 2]
            l2 = d0 * d0 + d1 * d1 + d2 * d2
            if l2 < thick * thick:
                l = l2 ** 0.5 + 1e-9
                f = (thick - l) / l / (w[i] + w[j] + 1e-12)
                gi, gj = w[i] * f, w[j] * f
                P[i, 0] += gi * d0; P[i, 1] += gi * d1; P[i, 2] += gi * d2      # noqa: E702
                P[j, 0] -= gj * d0; P[j, 1] -= gj * d1; P[j, 2] -= gj * d2      # noqa: E702
                s0, s1, s2 = (P[i, 0] - X[i, 0]) - (P[j, 0] - X[j, 0]), (P[i, 1] - X[i, 1]) - (P[j, 1] - X[j, 1]), (P[i, 2] - X[i, 2]) - (P[j, 2] - X[j, 2])
                f = (s0 * d0 + s1 * d1 + s2 * d2) / (l * l)
                s0, s1, s2 = s0 - d0 * f, s1 - d1 * f, s2 - d2 * f
                g = muS / (w[i] + w[j] + 1e-12)
                gi, gj = w[i] * g, w[j] * g
                P[i, 0] -= gi * s0; P[i, 1] -= gi * s1; P[i, 2] -= gi * s2      # noqa: E702
                P[j, 0] += gj * s0; P[j, 1] += gj * s1; P[j, 2] += gj * s2      # noqa: E702
        for q in range(len(pin)):
            i = pin[q]
            if hold[q] > 0:
                for e in range(3):
                    P[i, e] += hold[q] * (to0[q, e] + (to1[q, e] - to0[q, e]) * k - P[i, e])
        k0 = s / steps
        for one in range(len(hit)):                           # out of each thing it heeds, one after the other
            for i in range(n):
                t = hit[one, i]
                if t < 0 or w[i] == 0:
                    continue
                u, v = wts[one, i, 0], wts[one, i, 1]
                A, B_, D = T[t, 0], T[t, 1], T[t, 2]
                a, c = 1 - u - v, 1 - k
                b0 = a * (C0[A, 0] * c + C1[A, 0] * k) + u * (C0[B_, 0] * c + C1[B_, 0] * k) + v * (C0[D, 0] * c + C1[D, 0] * k)
                b1 = a * (C0[A, 1] * c + C1[A, 1] * k) + u * (C0[B_, 1] * c + C1[B_, 1] * k) + v * (C0[D, 1] * c + C1[D, 1] * k)
                b2 = a * (C0[A, 2] * c + C1[A, 2] * k) + u * (C0[B_, 2] * c + C1[B_, 2] * k) + v * (C0[D, 2] * c + C1[D, 2] * k)
                n0, n1, n2 = a * CN[A, 0] + u * CN[B_, 0] + v * CN[D, 0], a * CN[A, 1] + u * CN[B_, 1] + v * CN[D, 1], a * CN[A, 2] + u * CN[B_, 2] + v * CN[D, 2]
                l = (n0 * n0 + n1 * n1 + n2 * n2) ** 0.5 + 1e-12
                n0, n1, n2 = n0 / l, n1 / l, n2 / l
                far = (P[i, 0] - b0) * n0 + (P[i, 1] - b1) * n1 + (P[i, 2] - b2) * n2
                if far < lift[i]:
                    push = min(lift[i] - far, 0.002)
                    P[i, 0] += n0 * push; P[i, 1] += n1 * push; P[i, 2] += n2 * push      # noqa: E702
                    g = k - k0                                 # how far what it lies on has moved in this step
                    m0 = (a * (C1[A, 0] - C0[A, 0]) + u * (C1[B_, 0] - C0[B_, 0]) + v * (C1[D, 0] - C0[D, 0])) * g
                    m1 = (a * (C1[A, 1] - C0[A, 1]) + u * (C1[B_, 1] - C0[B_, 1]) + v * (C1[D, 1] - C0[D, 1])) * g
                    m2 = (a * (C1[A, 2] - C0[A, 2]) + u * (C1[B_, 2] - C0[B_, 2]) + v * (C1[D, 2] - C0[D, 2])) * g
                    s0, s1, s2 = P[i, 0] - X[i, 0] - m0, P[i, 1] - X[i, 1] - m1, P[i, 2] - X[i, 2] - m2
                    f = s0 * n0 + s1 * n1 + s2 * n2
                    s0, s1, s2 = s0 - n0 * f, s1 - n1 * f, s2 - n2 * f
                    l = (s0 * s0 + s1 * s1 + s2 * s2) ** 0.5
                    if l > 0:
                        f = min(1.0, mu[i] * max(push, tack) / l)
                        P[i, 0] -= s0 * f; P[i, 1] -= s1 * f; P[i, 2] -= s2 * f      # noqa: E702
                if P[i, 1] < 0.012:
                    P[i, 1] = 0.012
        most = 4.0 * dt
        for i in range(n):
            d0, d1, d2 = P[i, 0] - X[i, 0], P[i, 1] - X[i, 1], P[i, 2] - X[i, 2]
            l = (d0 * d0 + d1 * d1 + d2 * d2) ** 0.5
            f = most / l if l > most else 1.0
            d0, d1, d2 = d0 * f, d1 * f, d2 * f
            U[i, 0], U[i, 1], U[i, 2] = d0 / dt, d1 / dt, d2 / dt
            X[i, 0] += d0; X[i, 1] += d1; X[i, 2] += d2      # noqa: E702
            P[i, 0], P[i, 1], P[i, 2] = X[i, 0], X[i, 1], X[i, 2]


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

    def run(self, frames, collider, pins=None, lift=0.004, mu=0.45, thick=None, damp=0.9995, every=5, steps=25, dt=1 / 60, say=None, muS=0.12, reach=0.022, tack=0.0004, parts=None):
        """collider(f): (V, triangles) at frame f. pins(f): (corners, where to, how firmly 0..1) at frame f.
        parts: (which part of the collider each triangle is, 0 up; [which corners heed that part, ...]), where a body lies against itself, as an arm against the breast: by the nearest
        triangle of all, a corner in such a fold is pushed out of the one into the other and stays there. Unsaid it is all one part, heeded by all."""
        thick = thick or self.h * 0.72
        n = len(self.X)
        lift = np.broadcast_to(np.asarray(lift, float), (n,)).copy()
        mu = np.broadcast_to(np.asarray(mu, float), (n,)).copy()
        V0, T = collider(0)
        part, heeds = parts or (np.zeros(len(T), int), [np.ones(n, bool)])
        part, heeds = np.asarray(part, np.int64), np.asarray(heeds, bool)
        hit, wts = np.full((len(heeds), n), -1, np.int64), np.zeros((len(heeds), n, 2))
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
                for one in range(len(heeds)):
                    _touch(self.X, C0, N, T, lo, dims, size, reach, first, lists, hit[one], wts[one], part, one, heeds[one])
                pairs = _pairs(self.X, thick * 1.5, self.rest, self.h * 1.6, n * 24) if thick > 0 else np.zeros((0, 2), np.int32)
                _steps(self.X, self.U, self.w, dt / steps, every, self.S, self.L, self.aS, self.B, self.aB, np.asarray(b[0], np.int64), a[1] + (b[1] - a[1]) * k0, a[1] + (b[1] - a[1]) * k1, np.asarray(b[2], float), C0, C1, N, T, hit, wts, lift, mu, pairs, thick, muS, damp, tack)
            V0 = V1
            if say and f % say == 0:
                e = np.linalg.norm(self.X[self.S[:, 0]] - self.X[self.S[:, 1]], axis=1) / self.L
                print('FRAME', f, 'stretch', np.percentile(e, [1, 50, 99]).round(3), 'speed', np.linalg.norm(self.U, axis=1).mean().round(3), 'low', self.X[:, 1].min().round(3), flush=True)
        return self.X
