# -*- coding: utf-8 -*-
"""Operational design for P5: can the antegrade K+ pedestal be measured?
Pure stdlib. Power via Fisher z (correlation) and paired t (difference).
"""
import math

Z_A = 1.959964      # alpha = 0.05 two-sided
Z_B = 0.841621      # power 0.80

print("=" * 72)
print("1. Predicted signal: u_b is an INCREMENT over the 4.0 mM resting level")
print("   (u* = 6.8 mM is likewise an increment: 4.0 + 6.8 = 10.8 mM, the superfusion")
print("    threshold reported for 23/23 terminals)")
print("=" * 72)
P, D0 = 16.0, 0.5
for db in (0.10, 0.15, 0.20, 0.25, 0.274, 0.30, 0.334):
    ub = P * db / (db + D0)
    print(f"   d_b={db:5.3f}  u_b=+{ub:5.2f} mM  ->  absolute "
          f"{4.0+ub:5.2f} mM")

print()
print("=" * 72)
print("2. Charging time: how long does the pedestal exist?")
print("=" * 72)
SIG = (2.86, 5.61, 9.0)
for s in SIG:
    for ub in (4.57, 6.0):
        tau = (ub - 0.0) / s
        print(f"   sigma={s:5.2f} mM/s, rising to {ub:4.2f} mM -> tau_charge"
              f" = {tau:5.2f} s")
print("   (pedestal is present for about one tau_charge before the front arrives)")

print()
print("=" * 72)
print("3. Sample size: correlation design (u_b vs c), alpha=.05, power=.80")
print("=" * 72)
for r in (0.4, 0.5, 0.6, 0.7):
    zr = math.atanh(r)
    n = ((Z_A + Z_B) / zr) ** 2 + 3
    print(f"   r={r:4.2f} -> n = {math.ceil(n)}")

print()
print("=" * 72)
print("4. Sample size: paired design, conservative two-sample formula (r ignored)")
print("=" * 72)
for d in (0.5, 0.8, 1.0, 1.3):
    n = 2 * (Z_A + Z_B) ** 2 / d ** 2
    print(f"   Cohen d={d:4.2f} -> n_pairs = {math.ceil(n)}")

print()
print("=" * 72)
print("5. Screening burden (if only a fraction of subjects report PSC)")
print("=" * 72)
for rate in (0.05, 0.10, 0.20):
    for target in (20, 25, 30):
        print(f"   rate={rate*100:4.0f}% -> to enrol {target}: screen "
              f"{math.ceil(target/rate)} subjects")

print()
print("=" * 72)
print("6. Signal-to-noise against a stated sensor resolution")
print("=" * 72)
for res in (0.02, 0.05, 0.1, 0.2):
    for sig in (2.0, 3.0):
        print(f"   resolution {res:4.2f} mM, SD {sig:3.1f} mM -> "
              f"single-sample SNR {sig/res:6.1f}")

print()
print("=" * 72)
print("7. Time-locked test: expected arrival at a probe 1 cm ahead")
print("=" * 72)
for c in (0.84, 1.65, 5.0, 15.9):
    print(f"   c={c:5.2f} cm/s -> arrival at 1 cm: {1.0/c:5.2f} s;"
          f" +/-50% band = {0.5/c:4.2f}-{1.5/c:4.2f} s")