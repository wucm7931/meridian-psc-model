# -*- coding: utf-8 -*-
"""The second computation for report 51: subject-by-subject consistency, the hard upper bound, and the sigma change the slow end requires."""
import numpy as np

# basic model quantities (v4 convention)
Lam = 2.0755
u_star = 6.8          # mM, increment
sigma0 = 2.9          # mM/s
L = 1.5               # cm, domain length (=2*s)
t_central = 0.015     # s
v_periph = 55.0       # cm/s, peripheral conduction (0.55 m/s)

def c_max_of_L(Lc):
    return Lc / (t_central + Lc / v_periph)

print("== 1. Saturation of c_max with domain length L (t_central=15 ms, v=55 cm/s) ==")
for Lc in (0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0, 10.0, 30.0, 100.0, 1e4):
    print("   L=%8.1f cm -> c_max=%6.2f cm/s" % (Lc, c_max_of_L(Lc)))
print("   asymptotic bound = %.1f cm/s (set by peripheral conduction, independent of L)" % v_periph)
print("   at L=1.5, c_max=%.1f; the three round times 33.6/43.0/57.4 ms give 34.9/45.1/59.5 (archived values)" % c_max_of_L(1.5))

print()
print("== 2. Subject-by-subject consistency: given (tau, c_rep), the interval of D for which c_true<=c_hi ==")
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
t_hi = 0.015
print("   c_hi=45.1 (the upper end of the three round times at L=1.5): c = 1/(1/c_rep - tau/D), the smaller D the larger c")
for nm, tau, cr in rows:
    Dmin = cr * tau                      # D must exceed this value (otherwise the travel time exceeds the total time)
    den = 1.0 / cr - 1.0 / 45.1
    D45 = tau / den if den > 0 else float("inf")
    tag = ""
    if D45 < 3.0:
        tag = "  <-- the required D is too short to be physical (a path of only a few centimetres is impossible)"
    elif Dmin > 30.0:
        tag = "  <-- the required D is long (>30 cm), so the segment measured must be stated"
    print("   %-12s tau=%.3f c_rep=%6.2f -> c_true<=45.1 only for D in (%5.2f, %5.2f) cm%s"
          % (nm, tau, cr, Dmin, D45, tag))

print()
print("== 3. Reports above 55 cm/s: no solution within the model, whatever L and tau ==")
for nm, cr in [("Heilongjiang, 3 cases, needling", 66.0), ("Jiao Shunfa, fastest", 72.0),
               ("Yuchi Jing, single case", 150.0), ("Nagahama, as cited", 120.0)]:
    print("   %-14s %6.1f cm/s  > asymptotic bound 55.0 -> %s" % (nm, cr, "impossible within the model" if cr > v_periph else "possible"))

print()
print("== 4. The sigma the slow end requires (near the small-sigma limit of c = (L/2)*sigma/Delta_u) ==")
print("   closed form c = L/(t_central + Delta_u/sigma), with L=1.5 and Delta_u=6.8")
for c in (0.05, 0.1, 0.5, 1.0, 2.0, 5.0, 16.0):
    # c = L/(t + Du/sigma) -> t + Du/sigma = L/c -> Du/sigma = L/c - t -> sigma = Du/(L/c - t)
    den = L / c - t_central
    sig = u_star / den if den > 0 else float("nan")
    print("   c=%5.2f cm/s -> sigma=%8.3f mM/s  (%.1f x the nominal 2.9)" % (c, sig, sig / sigma0))

print()
print("== 5. Differences between body regions: the four regions of Table 1 against the L-scaling prediction ==")
obs = {"upper limb": 1.65, "lower limb": 1.63, "trunk": 1.06, "head and face": 0.84}
print("   observed ratios (relative to the upper limb):", {k: round(v / obs["upper limb"], 2) for k, v in obs.items()})
for Lc in (1.5, 3.0, 5.0, 8.0):
    print("   L=%4.1f cm -> c=%.1f cm/s" % (Lc, c_max_of_L(Lc)))
print("   Note: in the saturated regime c changes only 1.1-1.2-fold with L, far less than the observed 1.6-2.0-fold")