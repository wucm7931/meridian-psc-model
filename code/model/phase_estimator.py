# -*- coding: utf-8 -*-
"""Phase estimator for a step train: the phase uncertainty of a square-wave fit (Monte Carlo, 40 repeats).

Serves §S1.21.1 (the "step period and phase" criterion of P19/P20). Three groups of results:
 A. When the sampling interval d and the period p stand in an integer ratio, the residual is piecewise constant in phase, so the phase can be located only to within d,
    and the SD is pinned at 0 by the "first minimum": that is degeneracy, not precision (group A reproduces this degeneracy).
 B. When d and p are incommensurate (d=0.7, p=2.0) the phase is resolvable; the noise floor is given,
    and converted into the 95% resolvable limit on Delta phi under a paired design.
 C. The smaller the amplitude, the harder the phase (the difference between A=0.10 and 0.30).

Note: this script gives a **noise floor**. The real c(x) is not an ideal square wave; the reference for the formal criterion is
the test-retest reliability of the same subject, see §S1.21.1 in the main text.
"""
import numpy as np

rng = np.random.default_rng(20261215)


def square(x, p, phi, A, c0):
    t = np.mod(x - phi, p)
    return c0 + np.where(t < p / 2.0, A, -A)


def fit(x, y, p0, A, c0, npmax=0.10, nphi=121, npp=41):
    ps = np.linspace(p0 * (1 - npmax), p0 * (1 + npmax), npp)
    best = (np.inf, 0.0, 0.0)
    for p in ps:
        for phi in np.linspace(0.0, p, nphi, endpoint=False):
            r = np.sum((y - square(x, p, phi, A, c0)) ** 2)
            if r < best[0]:
                best = (r, p, phi)
    _, p, phi = best
    return p, min(phi, p - phi)


def run(d, p, s, L=20.0, A=0.30, c0=1.6, reps=40):
    x = np.arange(0.0, L + 1e-9, d)
    se = s / np.sqrt(3.0)
    out = []
    for _ in range(reps):
        y = square(x, p, 0.0, A, c0) + rng.normal(0.0, se, size=x.size)
        _, phi = fit(x, y, p, A, c0)
        out.append(phi)
    return x.size, np.array(out)


print("== A. p=2.0 cm, d=1.0 cm (integer ratio): the phase is only located to within d, SD is a degenerate value ==")
for s in (0.15, 0.30):
    n, a = run(1.0, 2.0, s)
    print("   points=%2d sigma_res=%.2f -> SD=%.3f cm" % (n, s, a.std(ddof=1)))

print()
print("== B. d=0.7 cm and p=2.0 cm incommensurate: noise floor and paired resolvable limit ==")
for s in (0.10, 0.15, 0.20, 0.30):
    n, a = run(0.7, 2.0, s)
    sd = a.std(ddof=1)
    print("   points=%2d sigma_res=%.2f -> SD=%.3f cm  paired 95%% limit=%.3f cm"
          % (n, s, sd, 1.96 * np.sqrt(2.0) * sd))

print()
print("== C. amplitude dependence (d=0.7, sigma_res=0.15) ==")
for A in (0.10, 0.20, 0.30):
    n, a = run(0.7, 2.0, 0.15, A=A)
    print("  A=%.2f cm/s -> SD=%.3f cm" % (A, a.std(ddof=1)))