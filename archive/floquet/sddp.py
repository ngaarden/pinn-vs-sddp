"""Rouwenhorst-kjeden og ukemodellens inndata. rouwenhorst og SDDP.__init__, q og price er kopiert uendret fra storage-floquet-perf/floquet/sddp.py.
Selve loeseren der (linprog) er ikke med: her brukes C++-kjernene (ev_sddp.py, fp_sddpcpu.py, sddpcpu.py)."""
from __future__ import annotations

import math

import numpy as np

from .system import TWO_PI, make_system  # noqa: F401  (make_system byttes ut av kaskade.py)

WEEKS = 52


def rouwenhorst(K, phi):
    """Transition matrix and unit-variance states of an AR(1) with autocorrelation phi."""
    p = (1 + phi) / 2
    P = np.array([[p, 1 - p], [1 - p, p]])
    for k in range(3, K + 1):
        Z = np.zeros((k, k))
        Z[:-1, :-1] += p * P
        Z[:-1, 1:] += (1 - p) * P
        Z[1:, :-1] += (1 - p) * P
        Z[1:, 1:] += p * P
        Z[1:-1] /= 2
        P = Z
    xi = np.linspace(-math.sqrt(K - 1), math.sqrt(K - 1), K)
    return P, xi


class SDDP:
    def __init__(self, s, K=5, E=2, n_tan_U=12, n_tan_i=6, seed=0):
        self.s, self.K, self.E = s, K, E
        self.n = s.n
        self.D = 1.0 / WEEKS
        self.delta = math.exp(-s.rho * self.D)
        self.rng = np.random.default_rng(seed)
        # price chain: cyclostationary variance of the OU, v' = sigma(t)^2 - 2 a v (periodic solution)
        ts = np.linspace(0, 1, 2001)
        sig2 = (s.sigma_bar * (1 + s.sigma_amp * np.cos(TWO_PI * ts))) ** 2
        v = 0.0
        for _ in range(30):
            for j in range(2000):
                v += (sig2[j] - 2 * s.a * v) * (ts[1] - ts[0])
        vs = []
        for j in range(2000):
            vs.append(v)
            v += (sig2[j] - 2 * s.a * v) * (ts[1] - ts[0])
        vs = np.array(vs)
        self.Pm, xi = rouwenhorst(K, math.exp(-s.a * self.D))
        self.xs = np.array([math.sqrt(vs[int(w / WEEKS * 2000)]) * xi for w in range(WEEKS)])       # (52, K)
        # inflow scenarios (Gauss-Hermite with E points)
        if E == 1:
            self.ez, self.ep = np.array([0.0]), np.array([1.0])
        elif E == 2:
            self.ez, self.ep = np.array([-1.0, 1.0]), np.array([0.5, 0.5])
        else:
            self.ez, self.ep = np.array([-math.sqrt(3), 0.0, math.sqrt(3)]), np.array([1 / 6, 2 / 3, 1 / 6])
        self.C = np.array(s.C)
        self.ubar = np.array(s.ubar)
        self.eps = np.array(s.eps)
        self.nu = np.array(s.nu)
        self.Umax = float(self.ubar.sum())
        self.tanU = np.linspace(0, self.Umax, n_tan_U)
        self.tani = [np.linspace(0, ub, n_tan_i) for ub in self.ubar]
        self.cuts = [[{"a": [], "b": []} for _ in range(K)] for _ in range(WEEKS)]
        self.beta = np.array(s.head) if s.head else np.zeros(self.n)
        self.hmax = 1.0 + 0.5 * float(np.max(np.abs(self.beta)))

    def q(self, w):
        """mean inflow over week w (energy per year), per reservoir."""
        s = self.s
        t = (w + 0.5) * self.D
        return np.array(s.w) * (1 + np.array(s.amp) * np.cos(TWO_PI * (t - np.array(s.peak))))

    def price(self, w, m):
        t = (w + 0.5) * self.D
        return 1.0 + self.s.mu_amp * math.cos(TWO_PI * t) + self.xs[w, m]
