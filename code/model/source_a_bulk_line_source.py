# -*- coding: utf-8 -*-
"""
Source a, bulk line-source steady state -- the second tier of the "two-tier computation model" of §S6 §C (a negative result)
=====================================================================

[where this script sits in the model]
  It corresponds to the second tier of §C, "the flux cannot reach the threshold (negative result)", in 10_S6_charging_model.md:
  rebuilding the "silent state" (healthy resting tissue, neither pathological nor damaged nor an acupoint) bottom-up as the steady-state concentration u_bulk
  of sympathetic-varicosity K+ efflux in the bulk extracellular space (ECS), showing that it cannot reach the
  PSC threshold u_th = 6.8 mM -- that is, the quantitative answer to "there is no PSC in a healthy person" (the negative result is the silent base).

[the two-tier computation model (aligned with §S6 §C)]
  tier 1 (soma and channel level):
    the five-conductance Hodgkin-Huxley model of BSW 1991, checking the RMP, the cleft d[K+]
    and the per-AP charge of the channel model; used only as a channel check, not as the single-varicosity source term.
  tier 2 (this script, the population bulk line source) -- six steps bottom-up:
    [1] Q_b  = j_a x S_v                    per-AP K+ of one varicosity (anchor: axonal efflux)
    [2] n_b  = varicosity density x fibre count   varicosity line density (Luff 1987 x fibres per bundle)
    [3] rate = 0.33 Hz (measured mean firing rate)  resting single-fibre firing rate (Macefield & Wallin 1999)
    [4] Phi  = Q_b x n_b x rate            line-source strength (mol K+ per metre per second)
    [5] u(r) = Phi/(2 pi D_eff) x K0(r/lambda_D)    steady state of a cylindrical line source (K0 solution)
    [6] sigma_eff = k x u(r)               effective net charging rate (steady state u(r) = sigma_eff/k)

[why a cylindrical line source (K0 solution) rather than a 0D well-mixed model]
  The sympathetic bundle is a 1-D line running along the arteriole (about 40 fibres, radius ~15 um). The K+ released by a single varicosity
  diffuses two-dimensionally across the section while being removed by first-order clearance (rate k). The steady state of this "line source + diffusion
  + clearance" system is not a 0D approximation that spreads the source uniformly over some radius (which errs by 1-2 orders of magnitude because the dilution
  radius is chosen arbitrarily); it has the closed form u(r) = Phi/(2 pi D_eff) K0(r/lambda_D),
  where lambda_D = sqrt(D_eff/k) is the diffusion-clearance length and K0 is the modified Bessel function of the second kind of order zero.

[design rules (00_overview.md §3)]
  · every numeric literal carries an inline comment giving the source (PMID/local file) plus the original measured value.
  · class B derived values are always computed on the spot from the class A raw values; results are never hard-coded.
  · unit rules: 1 mol/m3 = 1 mM; 1 pmol/cm2 = 1e-8 mol/m2; 1 um2 = 1e-12 m2.

Run: `python source_a_bulk_line_source.py` (depends on common.py in the same directory)
"""

import math
import sys

# The Windows console defaults to GBK and cannot encode characters such as u, superscript 2 or the multiplication sign; stdout is forced to UTF-8.
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

# class A/B · shared tissue parameters (single source of truth, see the comments in common.py)
#   D_eff = D_free/lambda^2 = 7.42e-10 m2/s (D_free corrected for tortuosity, the physically correct value);
#   K_CLEAR = k = 0.01 /s (class C main value, range [0.003, 0.04], anchored on muscle and spinal cord).
from common import D_eff, K_CLEAR, N_A, NERNST, K_REST

# ----------------------------------------------------------------------
# class A · axonal per-AP K+ efflux (measured value plus the assumption extrapolating from trunk to varicosity)
#   Keynes & Ritchie 1965, J Physiol 179:333–367, PMID 5853895:
#   mammalian unmyelinated nerve trunk (rabbit vagal C fibre): per-impulse K+ efflux = 1.0 pmol/cm2.
#   WARNING: this value was measured on the nerve trunk, and carrying it over to the varicosity membrane (same axon, same membrane, same AP, so the same efflux per unit area)
#      is a first-order assumption that has not been verified independently on a swollen varicosity; the upper bound is fixed by charge conservation, C_m dV/F ~1.04 pmol/cm2.
# ----------------------------------------------------------------------
J_A_PMOL_CM2 = 1.0               # pmol/cm2/impulse (the unit of the original report)
J_A = J_A_PMOL_CM2 * 1e-8        # mol/m2 (conversion: 1 pmol/cm2 = 1e-8 mol/m2)

# ----------------------------------------------------------------------
# class A · varicosity geometry (measured values)
#   Goyal & Chaudhury 2013, Auton Neurosci 176:11–31, PMID 23535140:
#   sympathetic varicosities are spindle shaped, diameter d_v = 0.5-2.0 um and length l_v = 1-3 um (midpoints taken).
# ----------------------------------------------------------------------
D_V_MED = 1.0e-6                 # median diameter 1.0 um [m]
L_V_MED = 2.0e-6                 # median length 2.0 um [m]

# ----------------------------------------------------------------------
# class A · mean resting firing rate of a single sympathetic fibre (measured value, quoted directly)
#   Macefield & Wallin 1999, J Physiol 516:293-301, PMID 10066942 (main text [c97]):
#   resting (high-MSNA group) single-unit mean firing rate = 0.33 +/- 0.04 Hz, i.e. about 0.33 AP per fibre per second;
#   the structure is 35% cardiac-cycle participation with 78% of firing bins containing a single spike (s_avg ~1).
#   WARNING: this rate is a "fibre firing rate", not a vesicle release probability: the repolarising K+ efflux occurs on every
#      AP that invades the varicosity, with no vesicle-probability gating (a design rule, see sub-design 01 §2).
#   (the p_fire = 0.21 of the older Macefield 1994, PMID 7707244, has been replaced by the 1999 version,
#     see 03_hypotheses_grid_psc_ref.md [c97]-backup.)
# ----------------------------------------------------------------------
RATE = 0.33                      # Hz = AP/s (resting single-fibre mean firing rate, measured directly)

# ----------------------------------------------------------------------
# class C · varicosity line density (placeholder, to be anchored)
#   Luff SE, McLachlan EM, Hirst GDS 1987, J Comp Neurol 257:578–594,
#     PMID 3693598: sympathetic varicosity density 7.6-9.5 per 100 um per fibre (8.0 taken).
#   the fibre count per periarteriolar sympathetic bundle, N_FIBERS ~ 40, is a model placeholder (class C, to be anchored:
#   "how many varicosities each sensory ending faces" needs serial ultrathin-section counting, and no precise figure is available locally).
#   -> n_b = 8 varicosities per 100 um per fibre x 40 fibres = 3.2e6 varicosities/m.
# ----------------------------------------------------------------------
N_VAR_100UM = 8.0                # varicosities per 100 um per fibre (Luff 1987, midpoint of 7.6-9.5)
N_FIBERS = 40.0                  # fibres per bundle (class C placeholder, to be anchored)

# ----------------------------------------------------------------------
# class B · sensory-ending activation threshold u_th (the threshold d[K+]o, computed on the spot rather than hard-coded)
#   empirical anchor (Tkachenko 2023, PMID 36846206): superfusing the receptive field of mouse skin free C-MH endings with
#     10.8 mM total [K+]o excited 100% of them (23/23) -> u_th = total threshold - K_REST = 10.8 - 4.0 = 6.8 mM.
#   (the old Nernst inversion of 30.4 mV -> 8.5 mM is abandoned: it assumed a distal DRG axon and K+ selectivity, overestimating by ~25%.)
#   unit rule: 1 mol/m3 = 1 mM -> 6.8 mM = 6.8 mol/m3.
# ----------------------------------------------------------------------
U_TH = round(10.8 - K_REST, 1)                    # mol/m³ = 6.8 mM


def varicosity_area(r: float, c: float) -> float:
    """class B · surface area of a single varicosity S_v (prolate spheroid formula).

    measured values -> formula: a varicosity is close to a prolate spheroid, with equatorial radius r = d_v/2 and polar radius c = l_v/2.
      S_v = 2 pi r^2 + 2 pi (r c/e) arcsin(e),  e = sqrt(1 - r^2/c^2)
    source: geometric model plus Goyal & Chaudhury 2013 (PMID 23535140).
    """
    e = math.sqrt(1.0 - (r / c) ** 2)                 # eccentricity (dimensionless)
    return 2.0 * math.pi * r ** 2 + 2.0 * math.pi * (r * c / e) * math.asin(e)


def k0(x: float) -> float:
    """K0(x): modified Bessel function of the second kind of order zero (the special function at the heart of the cylindrical line-source steady state).

    It appears in the steady state of "two-dimensional line source plus first-order clearance", u(r) = Phi/(2 pi D) K0(r/lambda).
    The polynomial approximation of Abramowitz & Stegun 1964 §9.8 is used (|eps| < 1.5e-7):
      0 < x <= 2:  K0(x) = -ln(x/2) I0(x) - gamma + sum a_k (x/2)^(2k)
      x >= 2:      sqrt(x) exp(x) K0(x) = sum b_k (2/x)^k
    The parameters are only read up to r/lambda_D <~ 2, for which the principal branch (x <= 2) suffices; the x > 2 branch is for extrapolation.
    """
    if x <= 2.0:
        # I0(x) (modified Bessel of the first kind, order zero), A&S 9.8.1
        t = x / 3.75
        t2 = t * t
        i0 = (1.0 + 3.5156229 * t2 + 3.0899424 * t2 ** 2 + 1.2067492 * t2 ** 3
              + 0.2659732 * t2 ** 4 + 0.0360768 * t2 ** 5 + 0.0045813 * t2 ** 6)
        y = x / 2.0
        y2 = y * y
        # K₀(x),A&S 9.8.5(γ = 0.57721566)
        return (-math.log(y) * i0
                + (-0.57721566 + 0.42278420 * y2 + 0.23069756 * y2 ** 2
                   + 0.03488590 * y2 ** 3 + 0.00262698 * y2 ** 4
                   + 0.00010750 * y2 ** 5 + 0.00000740 * y2 ** 6))
    else:
        # K₀(x),A&S 9.8.6
        t = 2.0 / x
        poly = (1.25331414 - 0.07832358 * t + 0.02189568 * t ** 2
                - 0.01062446 * t ** 3 + 0.00587872 * t ** 4
                - 0.00251540 * t ** 5 + 0.00053208 * t ** 6)
        return math.exp(-x) / math.sqrt(x) * poly


def bulk_line_source_profile():
    """Returns the intermediate quantities of the cylindrical line-source steady state u(r) = Phi/(2 pi D_eff) K0(r/lambda_D).

    Returns a dict:
      S_v       surface area of one varicosity [m2]
      Q_b       per-AP K+ of one varicosity [mol/AP]
      n_b       varicosity line density [/m]
      rate      resting firing rate [AP/s]
      Phi       line-source strength [mol/(m s)]
      lambda_D  diffusion-clearance length [m]
      prefactor Phi/(2 pi D_eff) [mol/m3 = mM]
    """
    r_med = D_V_MED / 2.0
    c_med = L_V_MED / 2.0
    S_v = varicosity_area(r_med, c_med)              # [1] area of a single varicosity
    Q_b = J_A * S_v                                  # per-AP K+ of a single varicosity
    n_b = N_VAR_100UM / 100e-6 * N_FIBERS            # [2] varicosity line density
    rate = RATE                                      # [3] resting firing rate (measured directly)
    Phi = Q_b * n_b * rate                           # [4] line-source strength
    lambda_D = math.sqrt(D_eff / K_CLEAR)            # diffusion-clearance length
    prefactor = Phi / (2.0 * math.pi * D_eff)        # concentration scale (the coefficient in front of K0)
    return {"S_v": S_v, "Q_b": Q_b, "n_b": n_b, "rate": rate,
            "Phi": Phi, "lambda_D": lambda_D, "prefactor": prefactor}


def compute():
    """Quantities handed to other modules (from which 04_meridian_gradient reads; nothing is hard-coded).

    Returns the steady cylindrical line-source solution u(r) = Phi/(2 pi D_eff) K0(r/lambda_D) for read-out distances outside the bundle,
    r in {10, 30, 90, 272} um, giving the bulk concentration and the effective net charging rate, plus
    a summary value at the "bundle edge" (r = 10 um, the largest bulk value, nearest the bundle).

    · u_bulk: {distance um: concentration [mol/m3 = mM]}
    · sigma_eff: {distance um: k u [mol/m3/s]}
    · u_bulk_edge: concentration at the bundle edge, r = 10 um [mol/m3] (a conservative representative value -- if even the largest
      bulk value is far below threshold, the negative result is robust at every distance)
    · prefactor / lambda_D: the two scale parameters of the full solution
    """
    p = bulk_line_source_profile()
    read_um = (10.0, 30.0, 90.0, 272.0)
    u_bulk = {}
    sigma_eff = {}
    for r_um in read_um:
        u = p["prefactor"] * k0(r_um * 1e-6 / p["lambda_D"])
        u_bulk[r_um] = u
        sigma_eff[r_um] = K_CLEAR * u
    return {
        "u_bulk": u_bulk,
        "sigma_eff": sigma_eff,
        "u_bulk_edge": u_bulk[10.0],     # bundle edge, r = 10 um (the largest bulk value)
        "prefactor": p["prefactor"],
        "lambda_D": p["lambda_D"],
    }


if __name__ == "__main__":
    print("=" * 72)
    print("Source a, bulk line-source steady state (tier 2 of the two-tier computation model of §S6 §C, a negative result)")
    print("=" * 72)

    p = bulk_line_source_profile()

    # ---- [1] single-varicosity area and per-AP K+ (the tier 2 anchor, consistent with sub-design 01 §4) ----
    print("\n[1] per-AP K+ efflux of one varicosity Q_b = j_a x S_v")
    print(f"    S_v = {p['S_v'] * 1e12:.2f} um2  (prolate spheroid, d=1.0 / l=2.0 um, Goyal 2013)")
    print(f"    j_a = {J_A_PMOL_CM2} pmol/cm²/impulse  (Keynes & Ritchie 1965)")
    print(f"    Q_b = {p['Q_b']:.3e} mol/AP  (~{p['Q_b'] * N_A:.2e} K+ ions per AP)")

    # ---- [2] varicosity line density ----
    print("\n[2] varicosity line density n_b = 8 per 100 um per fibre x 40 fibres")
    print(f"    n_b = {p['n_b']:.2e} varicosities/m  (Luff 1987 x the N_FIBERS=40 placeholder)")

    # ---- [3] resting firing rate ----
    print("\n[3] resting firing rate (measured directly, Macefield & Wallin 1999 [c97])")
    print(f"    rate = {RATE:.2f} Hz  (0.33 +/- 0.04 Hz; 35% cardiac participation, 78% single spikes)")

    # ---- [4] line-source strength ----
    print("\n[4] line-source strength Phi = Q_b x n_b x rate")
    print(f"    Φ = {p['Phi']:.3e} mol/(m·s)")

    # ---- [5] steady state of the cylindrical line source (K0 solution) ----
    print("\n[5] steady state of the cylindrical line-source reaction-diffusion problem, u(r) = Phi/(2 pi D_eff) x K0(r/lambda_D)")
    print(f"    D_eff = {D_eff:.3e} m2/s  (D_free/lambda^2, tortuosity-corrected)")
    print(f"    λ_D   = √(D_eff/k) = {p['lambda_D'] * 1e6:.0f} µm  (k = {K_CLEAR} s⁻¹)")
    print(f"    Phi/(2 pi D_eff) = {p['prefactor'] * 1e6:.2f} nM  (concentration scale)")
    print("\n    distance r    K0(r/lambda_D)   u_bulk(r)      sigma_eff = k u_bulk")
    read_points = (10.0, 30.0, 90.0, 272.0)   # um: from just outside the bundle out to the clearance length lambda_D
    for r_um in read_points:
        r = r_um * 1e-6
        kk = k0(r / p["lambda_D"])
        u = p["prefactor"] * kk              # mol/m³ ≡ mM
        sigma = K_CLEAR * u                  # mol/m3/s = effective net charging rate
        print(f"    r = {r_um:5.0f} µm   {kk:10.3f}    {u * 1e6:8.2f} nM      "
              f"{sigma * 1e6:6.3f} nM/s")

    # ---- [6] the negative-result verdict ----
    print("\n[6] negative-result verdict: u_bulk << u_th = 6.8 mM")
    u_min = p["prefactor"] * k0(272e-6 / p["lambda_D"])
    u_max = p["prefactor"] * k0(10e-6 / p["lambda_D"])
    orders_min = math.log10(U_TH / u_max)
    orders_max = math.log10(U_TH / u_min)
    print(f"    u_bulk ≈ {u_min * 1e6:.1f}–{u_max * 1e6:.1f} nM  "
          f"(distances {read_points[0]:.0f}-{read_points[-1]:.0f} um)")
    print(f"    about {orders_min:.1f}-{orders_max:.1f} orders of magnitude below threshold -> the flux cannot reach the threshold")
    print(f"    (k·u_th = {K_CLEAR * U_TH * 1e3:.2f} µM/s,"
          f"σ_eff ≈ {K_CLEAR * u_min * 1e6:.3f}–{K_CLEAR * u_max * 1e6:.3f} nM/s,"
          f"a shortfall of about {math.log10((K_CLEAR * U_TH) / (K_CLEAR * u_max)):.1f}"
          f"to {math.log10((K_CLEAR * U_TH) / (K_CLEAR * u_min)):.1f} orders of magnitude)")

    # ---- robustness notes ----
    print("\n" + "-" * 72)
    print("Robustness notes (the conclusion is independent of the free parameters)")
    print("  · u_bulk is proportional to n_b and hence to N_FIBERS: even with N_FIBERS = 40 x 10 = 400 (the placeholder enlarged a further")
    print("    10x), u_bulk ~51-416 nM, still about 4.2-5.1 orders of magnitude below 6.8 mM.")
    print("  · over the range k in [0.003, 0.04]: lambda_D grows as k falls (slower clearance -> further diffusion -> more dilute), so the")
    print("    negative result is robust across the whole range (see memo_k_clearance_muscle.md).")
    print("  · D_eff is the tortuosity-corrected value (physically correct); the uncorrected D_free upper bound gives a smaller concentration and an even more robust conclusion.")
    print("=" * 72)
