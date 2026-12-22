# -*- coding: utf-8 -*-
"""High-precision recomputation of Lambda*: independent of the grids and tolerances of earlier scripts.
G(S) = y^2/(y^2+zeta^2), y = max(0, Lam*m(S)-1), m = d/(d+d0), d = g*S/(S+S0)
At a given Lam, maximise [G(S)-S] over S by "dense grid + golden section", then bisect on Lam to 1e-9.
"""
import math

G_, S0, D0, ZETA = 0.9, 0.1, 0.5, 2.0 / 6.8


def Gfun(S, Lam):
    if S <= 0:
        return 0.0
    d = G_ * S / (S + S0)
    m = d / (d + D0)
    y = Lam * m - 1.0
    if y <= 0:
        return 0.0
    y2 = y * y
    return y2 / (y2 + ZETA * ZETA)


def gap(S, Lam):
    return Gfun(S, Lam) - S


def maxgap(Lam, N=200001):
    best, Sb = -1e9, 0.0
    for i in range(1, N + 1):
        S = i / N
        v = gap(S, Lam)
        if v > best:
            best, Sb = v, S
    # golden-section refinement
    lo, hi = max(1e-9, Sb - 1.0 / N), min(1.0, Sb + 1.0 / N)
    gr = (math.sqrt(5) - 1) / 2
    for _ in range(200):
        c = hi - gr * (hi - lo)
        d = lo + gr * (hi - lo)
        if gap(c, Lam) > gap(d, Lam):
            hi = d
        else:
            lo = c
    S = 0.5 * (lo + hi)
    return gap(S, Lam), S


lo, hi = 1.5, 3.0
for _ in range(80):
    mid = 0.5 * (lo + hi)
    v, S = maxgap(mid)
    if v >= 0:
        hi = mid
    else:
        lo = mid
Lam = 0.5 * (lo + hi)
v, S = maxgap(Lam)
print("Lambda* = %.9f   (4 digits=%.4f)  S*=%.6f  gap=%.3e" % (Lam, Lam, S, v))
print("difference from 2.07552 in §12.1 of the main text: %.2e; from the 2.0754 baseline of Table 12: %.2e" % (Lam - 2.07552, Lam - 2.0754))
for L0 in (2.0754, 2.0755, 2.07552, 2.0756, 2.0757):
    v, S = maxgap(L0)
    print("  Lam=%.5f  max(G-S)=%+.3e  S=%.6f" % (L0, v, S))
print()
print("Derived quantities (using the 9-digit root):")
LamD = Lam
print("  a_crit = Lam/2.3529 = %.6f" % (LamD / 2.352941176470588))
print("  margin (on Lam) = %.4f%%" % (100 * (2.352941176470588 - LamD) / 2.352941176470588))
print("  margin (on Lam*) = %.4f%%" % (100 * (2.352941176470588 - LamD) / LamD))
print("  2.0755*u* (4 digits) = %.2f mM" % (2.0755 * 6.8))
print("  Lam*.u*   = %.2f mM" % (LamD * 6.8))
print("  relative difference from Lam_prop 2.0886 = %.3f%%" % (100 * (2.0886 - LamD) / LamD))