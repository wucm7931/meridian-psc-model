# -*- coding: utf-8 -*-
"""
Reproducible script for Tables 4 and 6 (sigma=2.9 mM/s, Eq. (17) in its original form, t_round included).

Eq. (17): c = L / ( t_round + du_b / sigma ),  du_b = u*(1 - rho)  (the make-up amount of the main text; the main text writes
du = u* = 6.8 mM separately from rho, the two differing only by the position of one (1-rho) factor)
Inversion: du = sigma (L/c - t_round);  rho = 1 - du/u*;  d_b is obtained from u_b = u* - du = P d/(d+d0).

Output:
  (1) du / d_b / rho for the five measured velocities of Table 4;
  (2) the sigma scan of Table 6 (the two endpoints rho=0 and rho=0.968, and the spectral width);
  (3) the relation between the half-way bound rho<=0.5 and 96.8% (for the logarithms of §6.5/§6.6 only).
"""
import math

L = 2.0            # cm, the distance of one step
USTAR = 6.8        # mM
PMAX = 16.0        # mM
D0 = 0.5
SIG = 2.9          # mM/s, the only fitted parameter
T_ROUND = 0.0514   # s, t_central at its 15 ms midpoint plus 2 cm / 0.55 m/s = 51.4 ms


def solve_row(c):
    t_total = L / c
    du = SIG * (t_total - T_ROUND)          # gap
    if du < 0:
        return None
    rho = 1.0 - du / USTAR
    ub = USTAR - du
    if not (0.0 < ub < PMAX):
        return None
    d = D0 * ub / (PMAX - ub)
    return du, d, rho


def c_of_rho(rho, sig=SIG, t_round=T_ROUND):
    return L / (t_round + USTAR * (1.0 - rho) / sig)


if __name__ == "__main__":
    print("== Table 4: five measured velocities, one sigma = %.1f mM/s, t_round = %.1f ms ==" % (SIG, T_ROUND * 1e3))
    print("%8s %12s %8s %9s" % ("c(cm/s)", "du(mM)", "d_b", "rho"))
    for c in (0.84, 1.06, 1.63, 1.65, 15.9):
        du, d, rho = solve_row(c)
        print("%8.2f %12.3f %8.3f %8.2f%%" % (c, du, d, 100 * rho))
    print()
    print("== self-consistency: substituting the inverted rho back into Eq. (17) should recover c ==")
    for c in (0.84, 1.06, 1.63, 1.65, 15.9):
        du, d, rho = solve_row(c)
        print("  c=%-6.2f -> back-substitution gives %.4f  cm/s  (relative difference %.1e)" % (c, c_of_rho(rho), abs(c_of_rho(rho) / c - 1)))

    print()
    print("== Table 6: sigma scan (same t_round) ==")
    print("%10s %10s %12s %8s" % ("sigma", "c(rho=0)", "c(rho=.968)", "spectral width"))
    for sig in (0.22, 0.50, 1.00, 1.50, 2.90, 5.00, 9.00):
        c0 = c_of_rho(0.0, sig)
        c1 = c_of_rho(0.968, sig)
        print("%10.2f %10.2f %12.2f %7.0fx" % (sig, c0, c1, c1 / c0))

    print()
    print("== the half-way bound (§6.5) and round-to-round accumulation (§6.6) ==")
    print("  at rho=0.5, c = %.2f cm/s (the fastest reachable in a single round)" % c_of_rho(0.5))
    print("  the measured 15.9 cm/s needs rho = %.1f%% (above 50%%, hence accumulation over rounds is required)"
          % (100 * (1.0 - SIG * (L / 15.9 - T_ROUND) / USTAR)))

    print()
    print("== window upper bound and fitted value (§6.4) ==")
    sig_hi = 0.84 * USTAR / L
    print("  from the slowest point 0.84 cm/s and rho~0, sigma <= %.2f mM/s (the approximation drops t_round; with t_round it is 2.92); the fitted value %.2f is %.1f%% above that approximation and still lies within the upper bound"
          % (sig_hi, SIG, 100 * (SIG / sig_hi - 1)))