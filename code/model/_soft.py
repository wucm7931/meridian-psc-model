"""Soft ReLU of width delta in the detector: G(0) and a_crit(delta).
Normalisation: x = a*Pmax*m(S) - u*, so a_crit should be 0.882 at delta=0."""
import numpy as np
u = 6.8; G = 0.9; S0 = 0.1; D0 = 0.5; K = 2.0; n = 2.0; Pmax = 16.0
S = np.linspace(1e-6, 0.999, 60001)


def softplus(x, d):
    z = x / d
    return np.where(z > 40.0, x, d * np.log1p(np.exp(np.minimum(z, 40.0))))


def gap(a, d):
    dd = G * S / (S + S0)
    m = dd / (dd + D0)
    x = a * Pmax * m - u
    y = softplus(x, d) if d > 0 else np.maximum(x, 0.0)
    D = y ** n / (y ** n + K ** n)
    return float(np.max(D - S))


def acrit(d):
    ag = np.linspace(0.0, 1.30, 261)
    prev = gap(0.0, d)
    for a in ag[1:]:
        cur = gap(a, d)
        if prev < 0 <= cur:
            lo, hi = a - 0.005, a
            for _ in range(50):
                mid = 0.5 * (lo + hi)
                if gap(mid, d) >= 0:
                    hi = mid
                else:
                    lo = mid
            return hi
        prev = cur
    return float("nan")


lines = ["delta(mM)  G(0)        a_crit    Lam_crit(=a_crit*16/6.8)"]
for d in (0.0, 0.1, 0.2, 0.5, 1.0, 2.0, 3.0, 5.0, 7.0):
    if d == 0:
        g0 = 0.0
    else:
        y0 = d * np.log1p(np.exp(-u / d))
        g0 = y0 ** n / (y0 ** n + K ** n)
    ac = acrit(d)
    lines.append("%.3f      %.6f    %.4f    %.4f" % (d, g0, ac, ac * 16 / 6.8))
open("_soft_out.txt", "w", encoding="utf-8").write("\n".join(lines))
print("\n".join(lines))