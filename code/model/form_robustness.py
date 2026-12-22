"""Generalized functional-form robustness for the threshold-relay map.

Map (dimensionless):
    d   = g * S / (S + S0)              sympathetic withdrawal depth
    m   = f_src(d, d0)                  BKCa open fraction (saturating)
    y   = Lam * m - 1                   excess over one threshold equivalent
    S'  = f_det(y, kap, n)              detection Hill / alternatives
Bistability iff max_{S in (0,1]} (S' - S) > 0.  Lam* by bisection on Lam.
"""
import math

S0 = 0.1
NGRID = 8000


def f_det(y, kap, n, kind):
    if y <= 0:
        return 0.0
    if kind == "hill1":
        return y / (y + kap)
    if kind == "hill2":
        return y ** 2 / (y ** 2 + kap ** 2)
    if kind == "hill4":
        return y ** 4 / (y ** 4 + kap ** 4)
    if kind == "exp":
        return 1.0 - math.exp(-y / kap)
    if kind == "lin":
        return min(y / kap, 1.0)
    if kind == "log":
        return math.log1p(y / kap)
    raise ValueError(kind)


def f_src(d, d0, kind):
    if d <= 0:
        return 0.0
    if kind == "hill1":
        return d / (d + d0)
    if kind == "hill2":
        return d ** 2 / (d ** 2 + d0 ** 2)
    if kind == "exp":
        return 1.0 - math.exp(-d / d0)
    if kind == "lin":
        return min(d / d0, 1.0)
    raise ValueError(kind)


def gap(Lam, kap, g, d0, kd, ks):
    best = -1e9
    for i in range(1, NGRID + 1):
        S = i / NGRID
        d = g * S / (S + S0)
        m = f_src(d, d0, ks)
        y = Lam * m - 1.0
        v = f_det(y, kap, 2, kd) - S
        if v > best:
            best = v
    return best


def lam_star(kap, g, d0, kd, ks, lo=1.0, hi=120.0, tol=1e-3):
    if gap(hi, kap, g, d0, kd, ks) < 0:
        return float("nan")
    while hi - lo > tol:
        mid = 0.5 * (lo + hi)
        if gap(mid, kap, g, d0, kd, ks) >= 0:
            hi = mid
        else:
            lo = mid
    return hi


print("=== validation ===")
print("zeta=5, gamma=0.4, d0=1.0, hill1/hill1 ->", round(lam_star(5.0, 0.4, 1.0, "hill1", "hill1"), 3))
print("zeta=0.294, gamma=0.9, d0=0.5, hill1/hill1 ->", round(lam_star(0.294, 0.9, 0.5, "hill1", "hill1"), 3))
print("zeta=0.294, gamma=0.9, d0=0.25, hill1/hill1 ->", round(lam_star(0.294, 0.9, 0.25, "hill1", "hill1"), 3))
print("zeta=0.294, gamma=0.9, d0=1.0, hill1/hill1 ->", round(lam_star(0.294, 0.9, 1.0, "hill1", "hill1"), 3))

print("\n=== 24 combos at zeta=0.294, gamma=0.9, d0=0.5 ===")
DETS = ["hill1", "hill2", "hill4", "exp", "lin", "log"]
SRCS = ["hill1", "hill2", "exp", "lin"]
vals = []
for kd in DETS:
    row = []
    for ks in SRCS:
        v = lam_star(0.294, 0.9, 0.5, kd, ks)
        row.append(v)
        if not math.isnan(v):
            vals.append(v)
    print(f"{kd:6s} " + "  ".join(f"{('nan' if math.isnan(x) else format(x,'.2f')):>7s}" for x in row))

print(f"\nfinite {len(vals)}/24, range {min(vals):.2f}-{max(vals):.2f}")
print("\n=== zeta sweep, gamma=0.9, d0=0.5, hill1/hill1 ===")
for kap in (0.15, 0.294, 0.5, 1.0, 2.0, 5.0):
    print(f"  zeta={kap:5.3f}  Lam*={lam_star(kap, 0.9, 0.5, 'hill1', 'hill1'):7.3f}")