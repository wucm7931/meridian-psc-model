"""Lambda*(zeta) for n=2 detector, gamma=0.9, d0=0.5, S0=0.1; also n sweep at zeta=0.294."""
import math
S0, G, D0 = 0.1, 0.9, 0.5
N = 20000


def gap(Lam, kap, n):
    best = -1e9
    for i in range(1, N + 1):
        S = i / N
        d = G * S / (S + S0)
        m = d / (d + D0)
        y = Lam * m - 1.0
        if y <= 0:
            v = -S
        else:
            v = y ** n / (y ** n + kap ** n) - S
        if v > best:
            best = v
    return best


def lam_star(kap, n, lo=1.0, hi=60.0, tol=1e-4):
    if gap(hi, kap, n) < 0:
        return float("nan")
    while hi - lo > tol:
        mid = 0.5 * (lo + hi)
        if gap(mid, kap, n) >= 0:
            hi = mid
        else:
            lo = mid
    return hi


print("zeta sweep, n=2")
for kap in (0.10, 0.15, 0.20, 0.294, 0.40, 0.50, 0.75, 1.00, 1.50, 2.00, 3.00):
    print("  zeta=%.3f  Lam*=%.4f" % (kap, lam_star(kap, 2)))

print("n sweep, zeta=0.294")
for n in (0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0):
    print("  n=%.1f  Lam*=%.4f" % (n, lam_star(0.294, n)))

print("d0 sweep, n=2, zeta=0.294")
for dd in (0.2, 0.35, 0.5, 0.75, 1.0, 1.5):
    D0 = dd
    print("  d0=%.2f  Lam*=%.4f" % (dd, lam_star(0.294, 2)))
D0 = 0.5

print("gamma sweep, n=2, zeta=0.294")
for gg in (0.3, 0.5, 0.7, 0.9, 1.0):
    G = gg
    print("  gamma=%.2f  Lam*=%.4f" % (gg, lam_star(0.294, 2)))
G = 0.9

print("baseline check n=2 zeta=0.294 ->", round(lam_star(0.294, 2), 4))
print("a_crit at u*=6.8, aPmax=16: Lam=2.3529; a_crit = 2.0755*6.8/16 =", round(2.0755 * 6.8 / 16, 4))