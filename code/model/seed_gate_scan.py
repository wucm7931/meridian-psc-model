# -*- coding: utf-8 -*-
"""
seed_gate_scan.py -- the lower limit of the ignition seed: S_seed^min(h) and h_sense(S_seed)

Question: acupuncture and qigong are two ways of starting up the same bistable system. Acupuncture supplies a large seed (S_seed=0.8,
"a strong kick"); qigong/meditation/sham laser have no damaged source, so the seed comes only from the resting tonic K+ efflux and spontaneous afferent traffic.
The h_sense=0.253 of the four-regime spectrum was computed with the acupuncture seed. This script answers two mutually inverse questions:

  (1) given a health h, what is the smallest seed S_seed^min(h) needed for ignition?
  (2) if the seed is only S_seed, what is the lowest health h_sense(S_seed) that can still be lit?

Mechanism: the ignition criterion G(S_seed,h)>0 is equivalent to a_eff(h) p(d(S_seed)) > u*.
A smaller seed -> a smaller d -> a smaller p -> a larger a_eff required -> a higher h.

Parameters are exactly those of fig_lambda_h.py / S1.9 (placeholder functions, Lambda*=2.0755 convention).
Output: an on-screen table (cited in §4 of the main text and in S1.9).
"""
import sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

u_star = 6.8; k0 = 0.01; alpha_a = 0.5625; P_max = 16.0; Z0 = 1.0; Zinf = 0.05
phi = 0.5; eps_u = 5.0; d0 = 0.5; d_cns = 0.0; K = 2.0; S0 = 0.1
h0 = 10.0; gamma = 0.9; n = 2.0
LAM_STAR = 2.0755


def Z(h):       return (1.0 + (Zinf / Z0) * h) / (1.0 + h)
def k_tot(h):   return k0 * phi * (1.0 + eps_u * h / (h + 1.0)) + k0 * (1.0 - phi) / Z(h)
def a_eff(h):   return alpha_a * Z(h) / k_tot(h)
def P_eff(h):   return P_max * h / (h + h0)
def d_of(S):    return d_cns + (1.0 - d_cns) * gamma * S / (S + S0)
def p_of(d, h): return P_eff(h) * d / (d + d0)


def ignite(S, h):
    """Ignition criterion: does the detector-side concentration a_eff p cross the near-field threshold u*."""
    return a_eff(h) * p_of(d_of(S), h) - u_star


def h_sense_of(S, lo=1e-4, hi=1e4, N=200000):
    """Given a seed, find the lowest h that can be lit.

    ignite(S,h) is not monotonic in h (at high h, a_eff falls and Lambda turns back down), so endpoint bisection cannot be used;
    instead a logarithmic grid scan finds the **first** grid point that turns from negative to positive, then bisection refines it within the bracketing interval.
    """
    import math
    if ignite(S, hi) > 0:
        pass                      # a high h may still allow ignition; the lowest crossing is still the one reported
    prev_h = lo; prev_v = ignite(S, prev_h)
    for i in range(1, N + 1):
        h = math.exp(math.log(lo) + (math.log(hi) - math.log(lo)) * i / N)
        v = ignite(S, h)
        if prev_v <= 0 and v > 0:
            a, b = prev_h, h
            for _ in range(200):
                m = 0.5 * (a + b)
                if ignite(S, m) > 0: b = m
                else: a = m
            return 0.5 * (a + b)
        prev_h, prev_v = h, v
    return float("inf")


def s_min_of(h, lo=1e-6, hi=1.0):
    """Given h, bisect for the smallest seed that ignites."""
    if ignite(hi, h) <= 0:
        return float("nan")      # even a full seed cannot ignite at this h (Lambda too low)
    if ignite(lo, h) > 0:
        return lo
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if ignite(mid, h) > 0: hi = mid
        else: lo = mid
    return 0.5 * (lo + hi)


print("=" * 74)
print("(0) baseline reproduction: S_seed = 0.8 (acupuncture)")
print("    h_sense = %.4f   (reported as 0.253 in §4.8 of the main text and in S1.9)" % h_sense_of(0.8))
print()
print("(1) h_sense(S_seed): the smaller the seed, the higher the health needed to ignite")
print("    %-10s %-12s %-14s" % ("S_seed", "h_sense", "Λ(h_sense)"))
for S in (0.8, 0.6, 0.4, 0.3, 0.2, 0.15, 0.1, 0.07, 0.05, 0.03, 0.02, 0.01):
    h = h_sense_of(S)
    Lam = a_eff(h) * P_eff(h) / u_star if h != float("inf") else float("nan")
    print("    %-10.2f %-12.4f %-14.3f" % (S, h, Lam))
print()
print("(2) S_seed^min(h): for a subject at that health, the smallest seed that ignites")
print("    %-10s %-14s %-10s %-12s" % ("h", "S_seed^min", "Λ(h)", "range"))
for h, tag in ((0.253, "low end"), (0.5, ""), (0.9, ""), (1.27, "Lambda peak"),
               (2.0, ""), (3.0, ""), (3.37, "high end")):
    S = s_min_of(h)
    Lam = a_eff(h) * P_eff(h) / u_star
    print("    %-10.3f %-14.4f %-10.3f %-12s" % (h, S, Lam, tag))
print()
print("(3) reading: the S_seed^min at h=1.27 (the Lambda peak) is the model upper bound on the 'qigong-type minimum seed' --")
print("    if a practitioner at h~1.27 is clinically seen to develop propagated sensation, that person's actual seed cannot be below this value;")
print("    conversely, if the person is observed not to ignite, the seed lies below it.")