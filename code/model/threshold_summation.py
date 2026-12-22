# -*- coding: utf-8 -*-
"""
Quantitative accounting of the threshold-summation question (pure stdlib)
====================================
Question: a sensory ending is a tree with many branches and many varicosities. Is reaching threshold a matter of "multi-branch voltage summation"?
      Would summation lower the threshold at branch tips or varicosities?
      If summation holds, is it legitimate for the model to use u* = 6.8 mM as a "point threshold"?

This script gives three quantities:
  A. the spatial constant lambda_m of the ending (cable theory) -- which sets the **spatial scale** of summation
  B. a numerical reproduction of the early v12 "N_eff dilution" convention (u* = 0.29-0.38 mM) and why it is void
  C. the acceptable boundary between a field threshold and a point threshold: the upper limit on the outstretched membrane fraction phi_out

Units: lengths in cm internally, output in um / mM.
"""

import math

# ---- constants (class A, consistent with the main text) ------------------------------------------
NERNST = 26.71      # mV, RT/F @ 37 C
K_REST = 4.0        # mM, interstitial resting [K+]o [c321]
U_STAR = 6.8        # mM, upper bound on the near-field threshold of a single ending [c217]
LAM_STAR = 2.075    # bistability threshold Lambda (working point zeta=0.294, gamma=0.9, d0=0.5)
LAM_WORK = 16.0 / 6.8   # working point Lambda = 2.3529
SHELL = 30.0        # um, upper limit on the near-field shell thickness (the store constraint, see sigma_peak_check.py)


def lam_m(d_um, Rm, rho_i=100.0):
    """Spatial constant of an unmyelinated ending, lambda = sqrt(Rm d/(4 rho_i)), in cm.

    d_um: ending diameter [um]; Rm: specific membrane resistance [ohm cm2]; rho_i: axoplasmic resistivity [ohm cm].
    Derivation: r_m = Rm/(pi d), r_i = 4 rho_i/(pi d2) -> lambda = sqrt(r_m/r_i)
    """
    d = d_um * 1e-4          # um -> cm
    return math.sqrt(Rm * d / (4.0 * rho_i))


def old_dilution(n_eff):
    """The void v12 convention: spreading the fibre-level depolarisation over the number of endings n_eff and then inverting for a concentration threshold."""
    dv = NERNST * math.log((K_REST + U_STAR) / K_REST)     # 26.5 mV
    dv_eff = dv / n_eff
    return K_REST * (math.exp(dv_eff / NERNST) - 1.0), dv


def main():
    print("=" * 72)
    print("A. the spatial constant of the ending: the scale of summation")
    print("=" * 72)
    print("  d(um)   Rm(ohm cm2)   lambda(um)")
    for d_um in (0.10, 0.15, 0.20):
        for Rm in (1000.0, 2000.0, 5000.0):
            print("  %5.2f   %8.0f      %7.1f" % (d_um, Rm, lam_m(d_um, Rm) * 1e4))
    lmin = lam_m(0.10, 1000.0) * 1e4
    lmax = lam_m(0.20, 5000.0) * 1e4
    print("  -> range %.0f-%.0f um (1-2 orders of magnitude smaller than the 1-20 mm tree domain)" % (lmin, lmax))

    print()
    print("=" * 72)
    print("B. reproduction of the early v12 N_eff dilution convention (now void)")
    print("=" * 72)
    for n in (11, 12, 14):
        u, dv = old_dilution(n)
        print("  N_eff=%2d  dV=%.1f mV -> dV/N=%.2f mV -> u*=%.3f mM" % (n, dv, dv / n, u))
    print("  why it is void, reason 1 (the correct one): spreading the voltage over N and then inverting for a concentration assumes that N endings")
    print("                     are in parallel with equal weight onto one trigger zone and are spaced less than lambda apart; given lambda ~100 um,")
    print("                     endings spread over millimetres do not fall in the same summation window.")
    print("  why it is void, reason 2 (the v12 wording was too strong): saying that 'there is no summation within a single fibre' is wrong, since the tree is electrically continuous.")
    print("                     The correct statement is that summation is **local** (window 2 lambda) and the threshold is set by the most sensitive patch.")

    print()
    print("=" * 72)
    print("C. summation window versus tree domain: can summation span the whole ending")
    print("=" * 72)
    lam_ref = 100.0
    print("  effective summation length = 2 lambda ~ %.0f um (exponential weighting with lambda on each side)" % (2 * lam_ref))
    for tree in (1000, 5000, 20000):
        print("    tree domain %5d um -> window/domain = %.2f%%" % (tree, 100 * 2 * lam_ref / tree))
    print("  -> summation covers only 1%-20% of the tree domain: multi-branch summation is **local**, not an average over the whole tree")

    print()
    print("  why the dilution cannot be linear in 1/(1-phi_out):")
    print("  (i) the elevated region runs along the vessel axis co-extensively with the ending, so axial summation is **complete**, with no dilution;")
    print("  (ii) the distal tree loads the ending through its input conductance, and the input conductance of a semi-infinite cable converges")
    print("       (each extra lambda adds one negligible parallel element), so the loading factor is bounded (under 2x) and")
    print("       does not grow linearly with the tree domain;")
    print("  (iii) the decisive point: the 6.8 mM of [c217] was measured with the **whole ending and the entire receptive field raised at once**,")
    print("       so summation, loading and branch geometry are **already included in the 6.8**.")

    print()
    print("=" * 72)
    print("D. the only factor that would break the point-threshold usage: spatial non-uniformity (transduction outside the shell)")
    print("=" * 72)
    margin = LAM_STAR / LAM_WORK
    phi_max = 1.0 - margin
    print("  Lambda*/Lambda = %.4f / %.4f = %.4f" % (LAM_STAR, LAM_WORK, margin))
    print("  if the reading is a field average, with a fraction phi_out of the membrane outside the shell, the local threshold rises by 1/(1-phi_out)")
    print("  the feasibility requirement is phi_out < %.1f%% (transduction inside the shell above %.1f%%)" % (100 * phi_max, 100 * margin))
    print("  if the reading is the most sensitive patch (min), since the ending is electrogenic itself with Nav1.7/1.8 distributed along it [c134],")
    print("  then this constraint does not bind: the threshold is set by the membrane pressed against the vessel wall (0.4-2 um [c167]).")
    print("  the difference between the two readings mirrors the 13.4%% margin of this paper, so the reading must be stated in the main text.")

    print()
    print("=" * 72)
    print("E. conclusions")
    print("=" * 72)
    print("  u* = %.1f mM is unchanged (no parameter tuning)" % U_STAR)
    print("  (1) summation is local: a window of 2 lambda ~200 um << the 1-20 mm tree domain")
    print("  (2) the threshold is of the min type: local electrogenesis, not a whole-tree average")
    print("  (3) the 6.8 already includes the summation and loading of the whole ending (whole receptive field superfused [c217])")
    print("  (4) the remaining condition: the transducing membrane must lie within the near-field shell, which the near-field convention already requires (Methods §4)")
    print("  (5) the direction: a lower threshold at branch tips and varicosities -> a lower u* -> a higher Lambda -> the model is easier to satisfy,")
    print("      consistent with '6.8 is an upper bound on the threshold', so this effect makes the model conservative rather than optimistic")


if __name__ == "__main__":
    main()