"""Systemdefinisjonen (magasiner, tilsig, pris). Kopiert uendret fra storage-floquet-perf/floquet/system.py."""
from __future__ import annotations

import math
from dataclasses import dataclass, field

TWO_PI = 2 * math.pi


@dataclass
class System:
    n: int
    w: list            # mean inflow share (energy per year), sums to 1
    r: list            # degree of regulation: capacity in years of the reservoir's own mean inflow
    amp: list          # inflow amplitude
    peak: list         # time of peak inflow (fraction of the year)
    ubar: list         # turbine capacity (energy per year)
    eps: list          # individual quadratic cost of release
    nu: list           # inflow noise (energy per sqrt(year))
    gamma: float = 0.5
    a: float = 12.0
    sigma_bar: float = 1.5
    sigma_amp: float = 0.4
    mu_amp: float = 0.3
    rho: float = 0.05
    eta: float = 1.0
    kind: list = field(default_factory=list)
    head: list = field(default_factory=list)          # beta_i; empty = no head effect

    @property
    def C(self):
        return [ri * wi for ri, wi in zip(self.r, self.w)]


def make_system(n: int, head: bool = False) -> System:
    kinds, w, r, amp, peak, ubar = [], [], [], [], [], []
    mountain_r = [1.6, 1.0, 2.2, 0.8]
    coastal_r = [0.30, 0.45, 0.25, 0.35]
    for i in range(n):
        m = i % 2 == 0
        kinds.append("mountain" if m else "coastal")
        w.append((1.3 if m else 0.7) * (1.0 + 0.25 * math.sin(1.7 * i)))
        r.append(mountain_r[(i // 2) % 4] if m else coastal_r[(i // 2) % 4])
        amp.append(0.9 if m else 0.5)
        peak.append(0.45 if m else 0.85)
    tot = sum(w)
    w = [wi / tot for wi in w]
    ubar = [(3.0 if k == "mountain" else 2.0) * wi for k, wi in zip(kinds, w)]
    eps = [0.2 / wi for wi in w]
    nu = [0.12 * wi for wi in w]
    hd = [(0.1 if k == "mountain" else 0.5) for k in kinds] if head else []
    return System(n=n, w=w, r=r, amp=amp, peak=peak, ubar=ubar, eps=eps, nu=nu, kind=kinds, head=hd)
