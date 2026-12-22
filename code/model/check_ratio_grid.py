# -*- coding: utf-8 -*-
"""The two-dimensional grid of the source-to-threshold ratio in §9.2: four readings of the source x three values of eta_near.

Use: §9.2 of the main text claims that "the least favourable corner is still 1.72-fold". This script produces a reproducible grid and corners,
and exits non-zero when the ratio falls below 1, so it can serve as a gate.
token: src=1.17,1.72;eta=10,17,26
"""
import sys

# the four readings of the source side (net increment in mM), see §9.2 of the main text
SRC = {
    "Zhou / most conservative (the in vivo value, uncorrected)": 1.17,
    "Zhou / corrected with recovery 0.38": 3.08,
    "Wang / 61.5 mV per dec": 3.80,
    "Wang / 58 mV per dec": 4.20,
}
ETA = (10, 17, 26)          # eta_near: the reduction factor from the near-field to the interstitial threshold
U_STAR = 6.8                # u*, mM (near-field threshold)
U_EFF = {e: U_STAR / e for e in ETA}


def main():
    print("u_eff (mM): " + ", ".join("eta=%d -> %.3f" % (e, U_EFF[e]) for e in ETA))
    print()
    hdr = "%-26s" % "net source (mM)" + "".join("%10s" % ("eta=%d" % e) for e in ETA)
    print(hdr)
    print("-" * len(hdr))
    lo, hi, lo_tag = float("inf"), 0.0, ""
    for name, s in SRC.items():
        cells = []
        for e in ETA:
            r = s / U_EFF[e]
            cells.append("%10.2f" % r)
            if r < lo:
                lo, lo_tag = r, "%s, eta=%d" % (name, e)
            hi = max(hi, r)
        print("%-26s" % ("%s (%.2f)" % (name, s)) + "".join(cells))
    print()
    print("grid range: %.2f - %.2f fold" % (lo, hi))
    print("least favourable corner: %.2f fold  (%s)" % (lo, lo_tag))
    print("main-text convention, eta=17 row: %.2f - %.2f" % (SRC["Zhou / most conservative (the in vivo value, uncorrected)"] / U_EFF[17],
                                              SRC["Wang / 58 mV per dec"] / U_EFF[17]))
    if lo <= 1.0:
        print("FAIL: the least favourable corner is <= 1, so the inequality of §9.2 does not hold")
        return 1
    print("OK: the least favourable corner is still above 1, the sign does not flip")
    return 0


if __name__ == "__main__":
    sys.exit(main())