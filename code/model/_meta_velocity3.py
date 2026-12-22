# -*- coding: utf-8 -*-
"""Corrected version: c increases as D decreases, so c<=c_hi gives a *lower bound* on D.
c(D) matrix plus D_pos_min (positivity) and D_ceiling (the lower bound for c<=45.1) at every point."""
import numpy as np

rows = [
    ("A-090 Hegu", 0.365, 17.004),
    ("A-002 Hegu", 0.638, 12.690),
    ("A-059 Hegu", 0.733, 7.535),
    ("A-089 Hegu", 0.990, 4.380),
    ("A-049 Taiyuan", 1.250, 1.465),
    ("A-047 Mingmen", 1.510, 6.438),
    ("A-037 Hegu", 1.833, 4.160),
    ("A-049 Hegu", 2.540, 9.240),
]
C_HI = 45.1
Ds = [5.0, 10.0, 20.0, 30.0, 40.0, 60.0]


def c_of(cr, tau, D):
    den = 1.0 / cr - tau / D
    return None if den <= 0 else 1.0 / den


print("== c(D) matrix (cm/s; an em dash means that at this D the three quantities are inconsistent, the travel time already exceeding the total time) ==")
hdr = "%-12s %6s %7s | " % ("Subject", "tau", "c_rep") + " ".join("%7.0f" % d for d in Ds)
print(hdr)
for nm, tau, cr in rows:
    cells = []
    for D in Ds:
        v = c_of(cr, tau, D)
        cells.append("   —   " if v is None else "%7.1f" % v)
    print("%-12s %6.3f %7.2f | %s" % (nm, tau, cr, " ".join(cells)))

print()
print("== The two thresholds ==")
print("%-12s %10s %12s %12s" % ("Subject", "D_pos_min", "D_ceiling", "Reading"))
for nm, tau, cr in rows:
    dpos = cr * tau
    den = 1.0 / cr - 1.0 / C_HI
    dceil = tau / den if den > 0 else float("inf")
    tag = "D need only be >= %.1f cm (the ceiling is reached already over a short path)" % dceil
    if dceil > 25:
        tag = "a longer path (>=%.1f cm) is needed to avoid self-contradiction" % dceil
    print("%-12s %10.2f %12.2f  %s" % (nm, dpos, dceil, tag))

print()
print("== Example: A-002, the correction constant versus D ==")
tau, cr = 0.638, 12.690
for D in (8, 10, 12, 15, 20, 30, 40):
    v = c_of(cr, tau, D)
    print("   D=%2d cm -> c=%s (amplified %.2f-fold)"
          % (D, ("%.1f" % v) if v else "no solution", (v / cr) if v else float("nan")))

print()
print("== A-049: the two rows of one subject (Taiyuan 1.465 / Hegu 9.24), c at the same D ==")
for D in (10, 20, 30, 40, 60):
    a = c_of(1.465, 1.250, D)
    b = c_of(9.240, 2.540, D)
    print("   D=%2d: Taiyuan row -> %s ; Hegu row -> %s"
          % (D, ("%.2f" % a) if a else "no solution", ("%.2f" % b) if b else "no solution"))