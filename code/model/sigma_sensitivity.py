# -*- coding: utf-8 -*-
"""sigma sensitivity: c as sigma varies, to see how wide the range is over which the qualitative conclusion (separation of the two bands) holds."""
L = 0.02          # m, two domains
tr = 0.0514       # s, t_round: same convention as Table 4 (t_c = midpoint of 8-21 ms = 15 ms, plus 2 cm / 55 cm/s)
du = 6.8          # mM
print(" sigma   rho=0    rho=0.217  rho=0.499  rho=0.505  rho=0.968   (cm/s)")
for s in (0.15, 0.22, 0.30, 0.50, 1.0, 1.5, 2.0, 2.9, 5.0, 9.0):
    row = []
    for rho in (0.0, 0.217, 0.499, 0.505, 0.968):
        c = L / (tr + du * (1 - rho) / s)
        row.append("%8.2f" % (c * 100))
    print("%6.2f  %s" % (s, "  ".join(row)))

print()
print("Criterion: the slow band (needs 0.84) and the fast band (needs 15.9) differ 19-fold.")
for s in (0.30, 0.50, 0.80, 1.0, 1.2, 1.5, 2.0):
    c0 = L / (tr + du / s) * 100
    c1 = L / (tr + du * (1 - 0.968) / s) * 100
    print("  sigma=%.2f -> c(rho=0)=%.2f cm/s, c(rho=.968)=%.2f cm/s, band ratio=%.1fx"
          % (s, c0, c1, c1 / c0))