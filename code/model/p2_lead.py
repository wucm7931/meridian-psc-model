# -*- coding: utf-8 -*-
"""Timing quantities for P2: the same chemical step (charging time) also gives the perfusion lead within a domain.

No new parameters are introduced; everything follows from the five speeds of Table 4 and the established constants:
    charge_i = L/c_i - t_round
    lead_i   = charge_i - tau_v        (tau_v is the vascular response latency, calibrated experimentally, not supplied by the model)
    lead_i * c_i = L * charge_i/(t_round+charge_i)  in (0.59, 0.98) L
"""
L_CM = 2.0            # segment pitch (cm)
T_ROUND = 0.0514      # s
DU = 6.8              # mM
SIGMA = 2.9           # mM/s

SPEEDS = [0.84, 1.06, 1.63, 1.65, 15.82]     # cm/s, Table 4
RHOS = [0.0065, 0.217, 0.499, 0.505, 0.968]  # Table 4

print("c(cm/s)  rho     charge=L/c-t_round   (1-rho)Du/sigma   lead*c(cm)   /L")
for c, rho in zip(SPEEDS, RHOS):
    charge = L_CM / c - T_ROUND
    alg = DU * (1 - rho) / SIGMA
    prod = charge * c
    print("%7.2f  %.4f  %8.4f s          %8.4f s        %7.4f     %.3f"
          % (c, rho, charge, alg, prod, prod / L_CM))

print()
print("resolvable lead (seconds) at tau_v=0:", ", ".join("%.3f" % (L_CM / c - T_ROUND) for c in SPEEDS))
print("product interval: %.3f-%.3f cm = %.2f-%.2f L"
      % (min((L_CM / c - T_ROUND) * c for c in SPEEDS),
         max((L_CM / c - T_ROUND) * c for c in SPEEDS),
         min((L_CM / c - T_ROUND) * c for c in SPEEDS) / L_CM,
         max((L_CM / c - T_ROUND) * c for c in SPEEDS) / L_CM))
print()
print("For the inverse problem: if lead and c are measured, then charge = lead + tau_v, and it should also be given independently by c,")
print("consistency criterion charge_pred = L/c - t_round; the difference between the two is the model error (pre-registered +/-30%).")
for c in SPEEDS:
    print("  c=%5.2f -> charge_pred=%.4f s, upper limit on tau_v allowed by the measured lead=%.4f s"
          % (c, L_CM / c - T_ROUND, L_CM / c - T_ROUND - 0.2))