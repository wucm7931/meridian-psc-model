# -*- coding: utf-8 -*-
"""
model_v2 · sub-module 01 · sympathetic recruitment and output (computation script)
====================================================
Design document: 01_sympathetic_recruitment.md
Role: compute the class B derived values on the spot from the class A measurements and output the quantities this module hands over:
  · surface area of a single varicosity S_v (class B, from varicosity diameter and length via the prolate spheroid formula)
  · per-AP K+ efflux of a single varicosity Q_b (class B, efflux x S_v)
  · near-field instantaneous peak of source a, u_a_peak (class B, quasi-steady cleft solution)

Design rules (see 00_overview.md §3):
  · every numeric literal carries an inline comment giving the source (PMID/local file) plus the original measured value.
  · class B derived values are always computed on the spot from the class A raw values; results are never hard-coded.
  · unit rules: 1 mol/m3 = 1 mM; 1 pmol/cm2 = 1e-8 mol/m2; 1 um2 = 1e-12 m2.

Run: `python sympathetic_recruitment.py` (depends on common.py in the same directory)
"""

import math
import sys

# The Windows console defaults to GBK and cannot encode characters such as u, superscript 2 or the multiplication sign; stdout is forced to UTF-8.
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

from common import D_free, N_A  # class A · D_free, the free-water KCl diffusion coefficient (Sykova & Nicholson 2008); N_A, the Avogadro constant (SI-defined)

# ----------------------------------------------------------------------
# class A · varicosity geometry (measured values)
#   Goyal & Chaudhury 2013, Auton Neurosci 176:11–31, PMID 23535140:
#   sympathetic varicosities are spindle shaped, diameter d_v = 0.5-2.0 um, length l_v = 1-3 um.
# ----------------------------------------------------------------------
D_V_MIN, D_V_MED, D_V_MAX = 0.5e-6, 1.0e-6, 2.0e-6   # diameter [m], median 1.0 um
L_V_MIN, L_V_MED, L_V_MAX = 1.0e-6, 2.0e-6, 3.0e-6   # length [m], median 2.0 um

# ----------------------------------------------------------------------
# class A (with a caveat) · axonal per-AP K+ efflux (measured value plus the trunk-to-varicosity extrapolation)
#   Keynes & Ritchie 1965, J Physiol 179:333–367, PMID 5853895:
#   mammalian unmyelinated nerve trunk (rabbit vagal C fibre): per-impulse K+ efflux = 1.0 pmol/cm2.
#   WARNING, the assumption: this value was measured on the nerve trunk and is carried over here to the varicosity membrane; that the same axon, same membrane and same AP give the same
#      efflux per unit area is a first-order assumption that has not been verified independently on a swollen varicosity.
#   upper-bound check: charge conservation gives C_m dV/F = 1.04 pmol/cm2 (see [3]), independent of channel type.
# ----------------------------------------------------------------------
J_A_PMOL_CM2 = 1.0                      # pmol/cm2/impulse (the unit of the original report)
J_A = J_A_PMOL_CM2 * 1e-8               # mol/m2 (conversion: 1 pmol/cm2 = 1e-8 mol/m2)

# ----------------------------------------------------------------------
# class A (with a caveat) · time-averaged firing rate (from the burst structure of the microneurogram; no full text available locally, PMID to be added)
#   ~1 burst/s x 1-3 AP per burst ~2 AP/s (main text [a115][a119])
# ----------------------------------------------------------------------
RATE = 2.0                  # AP/s

# ----------------------------------------------------------------------
# class A · AP repolarisation window (half width)
#   Belluzzi & Sacchi 1991, Prog Biophys Mol Biol 55:1–30, PMID 2057576:
#   the half width of a sympathetic postganglionic AP at 37 C is 1.5-2.5 ms -> the midpoint 2 ms is taken.
# ----------------------------------------------------------------------
TAU_RELEASE = 2e-3          # s = 2 ms


def varicosity_area(r: float, c: float) -> float:
    """class B · surface area of a single varicosity S_v (prolate spheroid formula).

    measured values -> formula: a varicosity is close to a prolate spheroid, with equatorial radius r = d_v/2 and polar radius c = l_v/2.
      S_v = 2 pi r^2 + 2 pi (r c/e) arcsin(e),  e = sqrt(1 - r^2/c^2)
    source: geometric model plus Goyal & Chaudhury 2013 (PMID 23535140).
    """
    e = math.sqrt(1.0 - (r / c) ** 2)                 # eccentricity (dimensionless)
    term = 2.0 * math.pi * r ** 2 + 2.0 * math.pi * (r * c / e) * math.asin(e)
    return term


def q_per_ap(S_v: float) -> float:
    """class B · per-AP K+ efflux of a single varicosity Q_b = j_a S_v.

    measured values -> formula: axonal per-AP efflux j_a (Keynes & Ritchie 1965, PMID 5853895)
      x surface area of one varicosity S_v (prolate spheroid, Goyal & Chaudhury 2013, PMID 23535140).
    """
    return J_A * S_v                              # [mol/AP]


def instantaneous_peak(j_a: float, a: float, tau_release: float) -> float:
    """class B · instantaneous peak of source a, u_inst (surface steady state of a 3D spherical source during the AP repolarisation window).

    measured values -> formula: u_inst = j_inst a/D_free, with j_inst = j_a/tau_release.
    parameter sources: j_a (Keynes & Ritchie 1965, PMID 5853895),
      a = 0.5 um (varicosity radius, Goyal & Chaudhury 2013, PMID 23535140),
      tau_release = 2 ms (AP repolarisation duration, standard physiology, citation to be added locally),
      D_free (Sykova & Nicholson 2008, PMID 18923183).
    Note: this peak lasts only ~2 ms and is low-pass filtered by the ending membrane (tau_m ~110 ms, see the note in §4.4 of the design document),
      so it is not used in the threshold criterion. Returns [mol/m3].
    """
    j_inst = j_a / tau_release                     # [mol/m2/s] instantaneous flux during the repolarisation window
    return j_inst * a / D_free


def time_averaged_u(Q_b: float, rate: float, r: float) -> float:
    """class B · time-averaged near-field concentration of source a, u_a^ss (3D steady point source).

    measured values -> formula: u_a^ss = Phi_a/(4 pi D_free r), with Phi_a = Q_b rate.
    parameter sources: Q_b (§4.2, item [2] of this script),
      rate ~2 AP/s (microneurogram [a115][a119], citation to be added locally),
      r = 0.5-2 um (the ending's read-out distance, sub-document 03),
      D_free (Sykova & Nicholson 2008, PMID 18923183).
    Note: the clearance length lambda_D ~218 um is >> r, so the exponential decay term is neglected. Returns [mol/m3], with 1 mol/m3 = 1 mM.
    """
    phi_a = Q_b * rate                              # [mol/s] time-averaged source strength
    return phi_a / (4.0 * math.pi * D_free * r)


def compute():
    """Returns the quantities this module hands over (see 01_sympathetic_recruitment.md §5).

    · S_v: surface area of one varicosity [m2]
    · Q_b: per-AP K+ efflux of one varicosity [mol/AP]
    · u_a_ss: time-averaged near-field concentration of source a [mol/m3 = mM], keyed by read-out distance r in {0.5, 1.0, 2.0} um
    """
    r_med = D_V_MED / 2.0
    c_med = L_V_MED / 2.0
    S_v = varicosity_area(r_med, c_med)
    Q_b = q_per_ap(S_v)
    u_a_ss = {r_um: time_averaged_u(Q_b, RATE, r_um * 1e-6) for r_um in (0.5, 1.0, 2.0)}
    return {"S_v": S_v, "Q_b": Q_b, "u_a_ss": u_a_ss}


if __name__ == "__main__":
    print("=" * 64)
    print("Sub-module 01 · sympathetic recruitment and output -- computed output")
    print("=" * 64)

    # ---- class B · surface area of a single varicosity (median geometry) ----
    r_med = D_V_MED / 2.0        # 0.5 µm
    c_med = L_V_MED / 2.0        # 1.0 µm
    S_v = varicosity_area(r_med, c_med)
    S_v_min = varicosity_area(D_V_MIN / 2.0, L_V_MIN / 2.0)
    S_v_max = varicosity_area(D_V_MAX / 2.0, L_V_MAX / 2.0)
    print(f"\n[1] surface area of a single varicosity S_v (prolate spheroid, r={r_med*1e6:.2f} um, c={c_med*1e6:.2f} um)")
    print(f"    S_v = {S_v*1e12:.2f} um2   (range {S_v_min*1e12:.2f}-{S_v_max*1e12:.2f} um2)")
    print(f"    against the bare constant 1.13 um2 of v1: the median ratio is {S_v*1e12/1.13:.2f}x")

    # ---- class B · per-AP K+ efflux of a single varicosity ----
    Q_b = q_per_ap(S_v)
    print(f"\n[2] per-AP K+ efflux of a single varicosity Q_b = j_a S_v")
    print(f"    j_a = {J_A_PMOL_CM2} pmol/cm²/impulse (Keynes & Ritchie 1965)")
    print(f"    Q_b = {Q_b:.3e} mol/AP   (against 1.13e-20 in v1, ratio = {Q_b/1.13e-20:.2f}x)")
    print(f"    ~ Q_b N_A = {Q_b*N_A:.2e} K+ ions per AP (the ion count of one varicosity in one AP, not a free parameter)")

    # ---- class B · independent capacitive check ----
    C_M = 1e-2                     # F/m2, specific membrane capacitance 1 uF/cm2 (standard physiology, no single PMID)
    DV_AP = 0.1                    # V, AP amplitude ~100 mV (standard physiology)
    F = 96485.0                    # C/mol, Faraday constant (SI-defined)
    j_a_check = C_M * DV_AP / F    # mol/m²
    print(f"\n[3] independent capacitive check of the per-AP efflux, j_a' = C_m dV/F")
    print(f"    j_a' = {j_a_check*1e8:.2f} pmol/cm2  (against Keynes & Ritchie's 1.0, relative difference "
          f"{abs(j_a_check/J_A - 1.0)*100:.1f}%)")

    # ---- class B · instantaneous peak of source a (for clarification only, not used in the threshold criterion) ----
    A_V = r_med                    # 0.5 um, varicosity radius (Goyal & Chaudhury 2013)
    u_inst = instantaneous_peak(J_A, A_V, TAU_RELEASE)
    print(f"\n[4a] instantaneous peak of source a, u_inst = j_inst a/D_free (during the 2 ms AP repolarisation window)")
    print(f"     u_inst = {u_inst*1e3:.2f} mM  (lasting only ~2 ms, low-pass filtered by the ending membrane at tau_m ~110 ms)")

    # ---- class B · time-averaged near-field concentration of source a (used in the threshold criterion) ----
    u_a_ss = compute()["u_a_ss"]
    print(f"\n[4b] time-averaged near-field concentration of source a, u_a^ss = Phi_a/(4 pi D_free r), with rate={RATE:.0f} AP/s")
    for r_um in (0.5, 1.0, 2.0):
        u = u_a_ss[r_um]                       # mol/m³ ≡ mM
        print(f"     r = {r_um:4.1f} µm  →  u_a^ss = {u*1e6:5.2f} nM   ({u*1e3:.4f} µM)")
    u_05 = u_a_ss[0.5]
    U_TH = 6.8                                  # mM = 6.8 mol/m3 (the threshold of module 03; printed for comparison, do not change the value)
    print(f"     -> the time average is of order nM, about {math.log10(U_TH/u_05):.0f} orders of magnitude below u_th = 6.8 mM")

    print("\n" + "=" * 64)
    print("Handed over: S_v, Q_b and u_a^ss (2-9 nM); N remains to be anchored (see §6 of the design document).")
    print("=" * 64)
