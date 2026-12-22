# -*- coding: utf-8 -*-
"""
Data source for the placeholder-parameter summary table of §11.4.

A. Fixed-point model (same implementation as _lam_sweep.py): Lambda* moves with S0, which fixes the feasible window of "self-sustaining" behaviour.
B. Constitution-axis model (same implementation as _hsweep.py): h_sense and the Lambda(h) peak move with alpha_a / phi / eps_u / h0.
token: S0_win=0.5;h_sense_win=0.2
"""
import numpy as np

# ---------- A. fixed-point model ----------
S0_A, G_A, D0_A = 0.1, 0.9, 0.5
N = 20000
LAM_WORK = 16.0 / 6.8   # 2.3529


def gap(Lam, kap, n):
    best = -1e9
    for i in range(1, N + 1):
        S = i / N
        d = G_A * S / (S + S0_A)
        m = d / (d + D0_A)
        y = Lam * m - 1.0
        if y <= 0:
            v = -S
        else:
            v = y ** n / (y ** n + kap ** n) - S
        if v > best:
            best = v
    return best


def lam_star(kap=0.294, n=2.0, lo=1.0, hi=60.0, tol=1e-3):
    if gap(hi, kap, n) < 0:
        return float("nan")
    while hi - lo > tol:
        mid = 0.5 * (lo + hi)
        if gap(mid, kap, n) >= 0:
            hi = mid
        else:
            lo = mid
    return hi


print("== A. dependence of Lambda* on S0 (all else d0=0.5, gamma=0.9, zeta=0.294, n=2) ==")
print("working point Lambda = %.4f" % LAM_WORK)
s0_last_ok = None
for s0 in (0.02, 0.03, 0.05, 0.10, 0.15, 0.20, 0.30, 0.50):
    S0_A = s0
    L = lam_star()
    ok = "self-sustaining" if L <= LAM_WORK else "not self-sustaining"
    print("  S0=%.2f  Lam*=%.4f  margin %+6.1f%%  %s" % (s0, L, 100 * (LAM_WORK - L) / L, ok))
    if L <= LAM_WORK:
        s0_last_ok = s0
print("  largest S0 that still sustains (this grid): %s" % s0_last_ok)
S0_A = 0.1

# ---------- B. constitution-axis model ----------
u, k0, P_max = 6.8, 0.01, 16.0
Z0, Zinf, h0b, gam = 1.0, 0.05, 10.0, 0.9
alpha_a, phi, eps_u = 0.5625, 0.5, 5.0
LS = 2.0755


def Z(h):
    return (1 + (Zinf / Z0) * h) / (1 + h)


def k_tot(h):
    return k0 * phi * (1 + eps_u * h / (h + 1)) + k0 * (1 - phi) / Z(h)


def a_eff(h):
    return alpha_a * Z(h) / k_tot(h)


def Lam(h):
    return a_eff(h) * P_max * (h / (h + h0b)) / u


hs = np.logspace(-3, 3, 60000)


def h_sense():
    L = Lam(hs)
    idx = np.argmax(L)
    cross = [hs[i] for i in range(len(hs) - 1) if (L[i] - LS) * (L[i + 1] - LS) < 0]
    return (hs[idx], L[idx]), cross


def report(tag, **kw):
    global alpha_a, phi, eps_u, h0b
    keep = (alpha_a, phi, eps_u, h0b)
    alpha_a = kw.get("alpha_a", alpha_a)
    phi = kw.get("phi", phi)
    eps_u = kw.get("eps_u", eps_u)
    h0b = kw.get("h0", h0b)
    (hp, Lp), cr = h_sense()
    print("  %-16s peak h=%.3f Lam=%.3f  interval with Lam>Lam* = %s"
          % (tag, hp, Lp, " / ".join("%.3f" % c for c in cr) if cr else "none"))
    alpha_a, phi, eps_u, h0b = keep


print()
print("== B. shape parameters of the four regimes (Lam* = %.4f; the baseline lam_sense is in _hsweep.py) ==" % LS)
report("baseline")
print("  --- alpha_a ---")
for v in (0.35, 0.45, 0.5625, 0.70, 0.90):
    report("alpha_a=%.4g" % v, alpha_a=v)
print("  --- phi ---")
for v in (0.20, 0.35, 0.50, 0.65, 0.80):
    report("phi=%.4g" % v, phi=v)
print("  --- eps_u ---")
for v in (1.0, 3.0, 5.0, 8.0, 12.0):
    report("eps_u=%.4g" % v, eps_u=v)
print("  --- h0 ---")
for v in (5.0, 7.0, 10.0, 14.0, 20.0):
    report("h0=%.4g" % v, h0=v)