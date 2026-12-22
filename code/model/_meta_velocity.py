# -*- coding: utf-8 -*-
"""A convention audit of the PSC-speed literature: the computational part (for report 51).

Three groups of calculations:
 A. Hu Xianglong 1987 Table 3 (8 subjects, mean of 10 trials each, reporting both the latency tau and the reported speed c_rep)
    Tests the time-budget form c_rep = D/(tau + D/c*): taking reciprocals on both sides, 1/c_rep should be a straight line in tau,
    with slope = 1/D and intercept = 1/c*. If the linearity holds, then the phenomenon the literature treats as a biological
    law, "the longer the latency the slower the speed", follows entirely from one arithmetic identity and needs no second mechanism.
 B. Feasibility constraint: any reported triple (c_rep, D, tau) must satisfy D > c_rep*tau (otherwise the travel time exceeds the total time).
    This gives, in reverse, the minimum D that each report requires when it reports a fast value.
 C. Convention correction, by example: the short-range slow value (Zhu Bing, palm-to-wrist 0.6 cm/s) inverted for tau; the correction magnitude at the slow end (0.1 cm/s).
"""
import numpy as np

# ---------- A. Hu Xianglong Table 3 ----------
name = ["A-090", "A-002", "A-059", "A-089", "A-049a", "A-047", "A-037", "A-049b"]
tau = np.array([0.365, 0.638, 0.733, 0.990, 1.250, 1.510, 1.833, 2.540])
crep = np.array([17.004, 12.690, 7.535, 4.380, 1.465, 6.438, 4.160, 9.24])


def lin(x, y):
    n = len(x)
    sx, sy = x.sum(), y.sum()
    sxx = (x * x).sum()
    sxy = (x * y).sum()
    slope = (n * sxy - sx * sy) / (n * sxx - sx * sx)
    inter = (sy - slope * sx) / n
    pred = slope * x + inter
    ss_res = ((y - pred) ** 2).sum()
    ss_tot = ((y - y.mean()) ** 2).sum()
    return slope, inter, 1 - ss_res / ss_tot


print("== A. Regression of 1/c_rep on tau (Hu Xianglong 1987 Table 3) ==")
print("the original 8 points:")
for nm, t, c in zip(name, tau, crep):
    print("  %-6s tau=%5.3f s  c_rep=%7.3f cm/s  1/c_rep=%.5f" % (nm, t, c, 1 / c))

y = 1.0 / crep
slope, inter, r2 = lin(tau, y)
print("  slope=%.5f 1/(cm s) -> D=%.1f cm; intercept=%.5f -> c*=%.1f cm/s; R^2=%.3f"
      % (slope, 1 / slope, inter, 1 / inter, r2))

keep = np.array([True, True, True, True, False, True, True, True])  # drop A-049 Taiyuan (an anomaly in the original itself)
slope2, inter2, r22 = lin(tau[keep], y[keep])
print("the 7 points left after dropping A-049 (Taiyuan, an anomaly the original does not explain):")
print("  slope=%.5f -> D=%.1f cm; intercept=%.5f -> c*=%.1f cm/s; R^2=%.3f"
      % (slope2, 1 / slope2, inter2, 1 / inter2, r22))

# with D and c* fitted on the 7 points, back-calculate c_rep for each point and look at the residuals
pred = 1.0 / (slope2 * tau + inter2)
print("  7-point model back-calculation vs report (cm/s):")
for nm, t, c, p in zip(name, tau, crep, pred):
    print("    %-6s %.3f vs %.3f  deviation %+6.1f%%" % (nm, p, c, 100 * (p - c) / c))

# Spearman (rank correlation, no scipy)
def rank(a):
    o = np.argsort(a)
    r = np.empty_like(o, dtype=float)
    r[o] = np.arange(len(a), dtype=float)
    return r


rs = np.corrcoef(rank(tau), rank(crep))[0, 1]
print("  Spearman(tau, c_rep) = %.3f(n=8)" % rs)
rs2 = np.corrcoef(rank(tau[keep]), rank(crep[keep]))[0, 1]
print("  Spearman after dropping the anomaly = %.3f (n=7)" % rs2)

# ---------- B. Feasibility constraint ----------
print()
print("== B. Feasibility constraint D > c_rep * tau: the minimum measurement distance each reported fast value requires ==")
rows = [
    ("Heilongjiang, 3 cases (needling)", 66.0, 2.54),
    ("Jiao Shunfa, 93 subjects (fastest)", 72.0, 2.54),
    ("Shaanxi, 20 cases (fastest)", 46.0, 2.54),
    ("Jishan, 12 cases (faradic current)", 45.0, 2.54),
    ("Fujian 2013 (10-15)", 15.0, 2.54),
    ("Hu Xianglong Table 3 fastest (17.0)", 17.004, 0.365),
    ("Zhu Bing wrist-to-elbow (2.5)", 2.5, 12.0),
]
for nm, c, t in rows:
    print("  %-26s c_rep=%6.1f cm/s, tau=%5.2f s -> D must exceed %6.1f cm"
          % (nm, c, t, c * t))

# ---------- C. Convention correction ----------
print()
print("== C. Correction examples ==")


def c_true_from_rep(cr, D, t):
    den = 1.0 - cr * t / D
    return None if den <= 0 else cr / den


print("  Zhu Bing palm-to-wrist: c_rep=0.6, wrist-to-elbow c=2.5, take D=8 cm and invert for tau:")
D, c_h = 8.0, 2.5
t_impl = D * (1 / 0.6 - 1 / c_h)
print("    tau = D(1/c_rep - 1/c) = %.1f s (the same segment where Zhu Chongbin measured 5.0-19.7 s)" % t_impl)

print("  correction magnitude at the slow end (tau=1.0 s, D=10 cm):")
for c in (0.05, 0.1, 0.5, 1.0, 2.0, 5.0, 10.0):
    v = c_true_from_rep(c, 10.0, 1.0)
    print("    c_rep=%5.2f -> c=%s" % (c, ("%.2f" % v) if v else "no solution (D too small)"))

print("  the fast end under correction (tau=1.0 s, various D):")
for D in (8.0, 10.0, 20.0, 40.0, 55.0):
    v = c_true_from_rep(15.9, D, 1.0)
    print("    D=%4.1f cm -> c=%s" % (D, ("%.1f" % v) if v else "no solution (that reported value is impossible)"))

print()
print("  Fujian 2013: D=50-60 cm, c_rep=10-15 cm/s -> upper bound on tau:")
for D in (50.0, 60.0):
    for c in (10.0, 15.0):
        print("    D=%4.0f, c_rep=%4.0f -> tau < %.1f s" % (D, c, D / c))