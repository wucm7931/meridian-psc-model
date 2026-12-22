# -*- coding: utf-8 -*-
"""
Feasible region: expanding the "13.4% margin" from a single point into a region of the (u*, a) plane
============================================================
Criterion: Lambda > Lambda*(zeta),  Lambda = aP/u*,  zeta = K/u*
Solve point by point: a_crit(u*) = Lambda*(K/u*) u* / P

Two readings:
  (i)  K fixed (the saturation of detection is a property of the transducer, in mM)
  (ii) zeta fixed (the softness of detection is a ratio, so when u* changes K changes in proportion)
For each, the largest u* allowed at a=1 and a_crit at u*=6.8.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import feasibility_scan as fs

P = 16.0
G = 0.9
D0 = 0.5
S0 = 0.1
K_REF = 2.0
ZETA_REF = K_REF / 6.8


def a_crit(u, K=None, kap=None):
    if kap is None:
        kap = K / u
    lam = fs.lam_star(kap, G, D0, S0)
    return lam * u / P, lam, kap


def bisect_umax(K=K_REF, a=1.0, lo=1.0, hi=15.0):
    """largest u* with a_crit <= a (a_crit decreases as u* rises, for K fixed... check)

    The root finder uses Brent's method: one lambda_star evaluation takes about 0.4 s, and a fixed 80-step bisection needs 160 evaluations
    (about 4 min for the four K values), while Brent needs only about 8-10, converging to 1e-9 in u.
    """
    f = lambda u: a_crit(u, K=K)[0] - a
    flo, fhi = f(lo), f(hi)
    if flo * fhi > 0:
        return None, flo, fhi
    try:
        from scipy.optimize import brentq
        um = brentq(f, lo, hi, xtol=1e-9, rtol=1e-12, maxiter=60)
    except ImportError:                      # fall back to bisection when scipy is missing (slower, same solution)
        for _ in range(80):
            m = 0.5 * (lo + hi)
            if f(lo) * f(m) <= 0:
                hi = m
            else:
                lo = m
        um = 0.5 * (lo + hi)
    return um, flo, fhi


print("=" * 74)
print("A. a_crit(u*): K fixed at 2 mM")
print("=" * 74)
print("  u*(mM)   zeta    Lambda*   a_crit   distance from a=1")
for u in (2, 3, 4, 5, 6.8, 8, 9, 10.8, 12):
    a, lam, kap = a_crit(u, K=K_REF)
    print("  %5.1f  %7.3f  %8.3f  %8.3f   %+7.1f%%" % (u, kap, lam, a, 100 * (a - 1)))

print()
print("=" * 74)
print("B. zeta fixed at 0.294 (K changes in proportion when u* changes)")
print("=" * 74)
print("  u*(mM)   K(mM)   Lambda*   a_crit   distance from a=1")
for u in (4, 5, 6.8, 8, 10.8):
    a, lam, kap = a_crit(u, kap=ZETA_REF)
    print("  %5.1f  %6.2f  %8.3f  %8.3f   %+7.1f%%" % (u, ZETA_REF * u, lam, a, 100 * (a - 1)))

print()
print("=" * 74)
print("C. the largest u* allowed at a = 1")
print("=" * 74)
for K in (1.0, 2.0, 3.0, 4.0):
    um, flo, fhi = bisect_umax(K=K, a=1.0)
    print("  K = %.1f mM -> u*_max = %s mM   (f(1)=%+.3f, f(15)=%+.3f)"
          % (K, ("%.2f" % um) if um else "no solution", flo, fhi))

print()
print("=" * 74)
print("D. the working point and the two level curves")
print("=" * 74)
a, lam, kap = a_crit(6.8, K=K_REF)
print("  u*=6.8, K=2 -> zeta=%.3f, Lambda*=%.4f, a_crit=%.4f" % (kap, lam, a))
print("  Lambda=1 line (no-signal boundary): a = u*/P = %.4f at u*=6.8" % (6.8 / P))
print("  Lambda=Lambda* line: a = %.4f at u*=6.8" % a)
print("  between the two lines lies the narrow band with signal but no self-sustainment: a in [%.4f, %.4f]" % (6.8 / P, a))
print()
print("  d0/gamma/S0 fixed: %.2f/%.2f/%.2f" % (D0, G, S0))
print("  if a=1 is enforced, u* <= %.2f mM is required" % bisect_umax(K=K_REF, a=1.0)[0])