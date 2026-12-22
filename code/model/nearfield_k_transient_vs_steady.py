# -*- coding: utf-8 -*-
"""
Near-field K+ concentration: transient peak vs steady state -- re-derived from the literature
============================================================

Goal: decide whether the K+ efflux of a single action potential (AP) from a sympathetic varicosity can depolarise the neighbouring
      sensory C-fibre ending (gap 20-150 nm) to its threshold voltage (~26.5 mV, derived from the empirical u_th).

The core question this settles (a criticism of S6):
    "Does activation of the sensory nerve require a steady state?"
    -- Answer: no. The sensory ending reads the **instantaneous K+ peak of a single AP**, not the
    time average of 1 Hz continuous firing (bulk steady state). The two differ by about three orders of magnitude, yet both are
    far below the firing threshold.

    S6's original "near field at the ending ~1-7 nM" is in fact the **bulk steady state of a cylindrical line source** (time average of
    1 Hz firing), not the near-field concentration the ending reads at the instant of a single AP. The near-field instantaneous peak
    should be about 1-9 uM (see (A)). The conclusion (the flux cannot reach the threshold) stands, but the magnitude and the wording
    must be corrected from "nM" to "uM (instantaneous)".

The three concentrations computed (each converted to a depolarisation through Nernst, then compared with the 26.5 mV threshold):
  (A) instantaneous peak of a single AP -- quasi-steady cleft (including lateral escape) -- ~uM   <- the core correction here
  (B) upper bound on the single-AP peak -- instantaneous constraint (no escape)    -- ~0.1-0.5 mM (not a physical bound)
  (C) bulk steady state of 1 Hz firing -- cylindrical line source         -- ~nM   <- the old S6 value (mislabeled as near-field)

Every formula, parameter and unit is traced to the literature (PMIDs in the comments of each section).
Run: python nearfield_k_transient_vs_steady.py
"""

import numpy as np
import sys
from scipy.special import k0

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

print("=" * 84)
print("Near-field K+: transient peak vs steady state (re-derived from the literature)")
print("=" * 84)

# ============================================================================
# 0. physical constants (standard biophysics textbook, Hille, Ion Channels of Excitable Membranes)
# ============================================================================
F      = 96485.0       # Faraday constant [C/mol]
R_gas  = 8.314         # gas constant [J/(mol K)]
T      = 310.0         # body temperature 37 C [K]
# Nernst slope: dE_K = (RT/F) ln([K+]new/[K+]rest)
# R·T/F = 8.314*310/96485 = 0.02671 V = 26.71 mV
NERNST = R_gas * T / F * 1000.0      # [mV] = 26.71

C_m    = 1e-6         # specific membrane capacitance [F/cm2] = 1 uF/cm2 (roughly constant for every excitable membrane)
dV_AP  = 0.100        # action potential amplitude [V] = 100 mV

# --- unit conversion (cgs <-> molar concentration) ---
# 1 mol/cm³ = 1e3 mol/L = 1e3 M = 1e6 mM = 1e9 µM = 1e12 nM
MOL_CM3_TO_mM = 1e6
MOL_CM3_TO_uM = 1e9
MOL_CM3_TO_nM = 1e12

# ============================================================================
# 1. K+ efflux per impulse j [mol/cm2/impulse]
# ============================================================================
# formula (charge conservation, general): Na+ influx = K+ efflux per AP (net charge balance)
#     j = C_m · ΔV_AP / F
#   values: 1e-6 F/cm2 x 0.1 V / 96485 C/mol = 1.036e-12 mol/cm2 = 1.04 pmol/cm2
# independent measurement: Keynes & Ritchie 1965, J Physiol 179:333-367, PMID 5853895
#     rabbit C fibre, 42K tracer, K+ efflux ~1.0 pmol/cm2/impulse.
# the two agree: charge conservation gives the general upper bound and the measurement confirms it independently.
j = C_m * dV_AP / F            # [mol/cm² per impulse]

# ============================================================================
# 2. varicosity geometry [cm] -- from Goyal & Chaudhury 2013, PMID 23535140 [c142]
# ============================================================================
# varicosity: diameter 0.5-2.0 um, length 1-3 um, spacing 2-10 um, more than 25,000 varicosities per axon.
# midpoints taken: diameter 1.0 um (semi-minor axis b_v = 0.5 um), length 2.0 um (semi-major axis a_v = 1.0 um),
# treated as a prolate spheroid.
a_v = 1.0e-4                 # semi-major axis [cm] = 1.0 um
b_v = 0.5e-4                 # semi-minor axis [cm] = 0.5 um
# prolate spheroid surface area: S = 2 pi b^2 + 2 pi (a b/e) arcsin(e), e = sqrt(1 - b^2/a^2)
e   = np.sqrt(1.0 - (b_v / a_v) ** 2)
S_v = 2 * np.pi * b_v**2 + 2 * np.pi * (a_v * b_v / e) * np.arcsin(e)   # [cm²]
# value ~5.4e-8 cm2 = 5.4 um2
Q_b = j * S_v                 # total K+ efflux per varicosity per AP [mol/impulse] ~5.6e-20 mol

# ============================================================================
# 3. cleft geometry g and apposition patch radius R_app [cm]
# ============================================================================
# sympathetic varicosity <-> sensory ending cleft (three independent sources):
#   50–1000 nm  Aalkjær et al. 2021, Physiol Rev 101:495, PMID 33270533 [c49]
#   20–150 nm   Bennett 1996, Prog Neurobiol 50:505, PMID 9015825        [c143]
#   50-100 nm   Luff 1996, Anat Embryol 193:515, PMID 8737808            [c139] (effector side)
# scan over 20/50/100/150 nm.
gaps_nm = np.array([20.0, 50.0, 100.0, 150.0])   # [nm]
gaps_cm = gaps_nm * 1e-7                          # [cm]
R_app   = 0.5e-4                                  # apposition patch radius [cm] = 0.5 um (~b_v)

# ============================================================================
# 4. diffusion coefficient D and clearance rate k
# ============================================================================
# D_free = 1.9e-5 cm2/s: K+ diffusion coefficient in free water (Sykova & Nicholson 2008,
#     Physiol Rev, PMID 18923183, citing D_KCl).
# ECS tortuosity lambda = 1.6, volume fraction alpha = 0.2 (Nicholson & Sykova 1998,
#     Trends Neurosci 21:207, PMID 9610885 [c99]); in ischaemia alpha=0.04, lambda=2.2.
#   effective diffusion D_tort = D_free / lambda^2 = 1.9e-5/2.56 = 7.4e-6 cm2/s
D_free = 1.9e-5              # [cm²/s]
lam_T  = 1.6                 # tortuosity lambda (dimensionless)
D_tort = D_free / lam_T**2   # [cm2/s] effective diffusion after the tortuosity correction
# first-order clearance -k u (lumped: glial uptake + Na/K pump + blood flow):
#   Hoppe 1991, Brain Res 552:106, PMID 1913170 [c112]:t1/2 = 50–100 s
#       -> k = ln2/t1/2 = 0.007-0.014 /s (direct microelectrode measurements, diffusion-dominated)
#   Forstl 1982, Neuroscience 7:3221, PMID 7162635 [c88]: SCG (S6 took tau ~25 s -> 0.04/s)
#   note: k only affects the bulk steady state (C), not the transient peak (A/B) (transient ~ms << clearance ~25-100 s).
k_fast = 0.04                        # Forstl 1982 (SCG, the value S6 used) [1/s]
k_slow = np.log(2.0) / 100.0         # Hoppe 1991 lower bound (t1/2=100 s) [1/s]

# ============================================================================
# 5. electrogenic parameters of the sensory ending
# ============================================================================
# class A reference (transduction-layer electrogenesis, not the basis for reaching threshold): Vasylyev & Waxman 2012,
#     J Neurophysiol 108:729, PMID 22572942 [c134] -- free C-fibre ending RMP -60.2 mV,
#     AP threshold -29.8 mV, dV=30.4 mV (Nav1.7 amplifies subthreshold input / Nav1.8 fires the AP).
V_rest = -60.2           # [mV] ending RMP (class A reference)
V_thr  = -29.8           # [mV] AP threshold (class A reference)
# Nav1.7 subthreshold amplification starts at ~5 mV ([c134] abstract "from ~-55 mV"; [c137] Mulcahy 2019 threshold
#   channel, ramp current amplifies small depolarisations). This is a lower threshold for a "just detectable depolarisation":
#   5 mV still needs d[K+]o ~0.8 mM (Nernst), still far above the ~uM instantaneous peak.
dV_Nav17 = 5.0            # [mV] the smallest depolarisation at which Nav1.7 starts amplifying
# membrane time constant tau_m = 110 ms (Bostock 2003, J Physiol 553:649, PMID 12963801 [c135])
tau_m    = 110e-3        # [s]
# duration of the K+ transient tau_pulse ~ repolarisation time (Kv channels open ~2 ms)
tau_pulse = 2e-3         # [s]
# resting [K+]o = 4 mM (midpoint of the 3.5-5 mM interstitial fluid range [c321]; note Forstl 1982 measured 6 mM in SCG neuropil)
# key background: the baseline is already ~4 mM, so any physiologically meaningful [K+]o excursion starts at the uM level,
#   and "nM" can only be a time average or an extreme single-fibre underestimate, never a near-field instantaneous value (the user's intuition, confirmed).
K_rest_mM = 4.0
# threshold voltage dV_th (class B, derived from the empirical u_th rather than V_thr-V_rest):
#   empirical anchor Tkachenko 2023 (Front Cell Neurosci 17:1131643, PMID 36846206):
#   superfusion of the receptive field of mouse skin free C-MH endings with 10.8 mM total [K+]o excited 100% of them, so
#   u_th = 10.8 − 4.0 = 6.8 mM;ΔV_th = NERNST·ln((K_rest+u_th)/K_rest) ≈ 26.5 mV.
u_th_mM = 6.8            # [mM] threshold d[K+]o (empirical anchor)
dV_th   = NERNST * np.log((K_rest_mM + u_th_mM) / K_rest_mM)   # ≈ 26.5 mV

# ============================================================================
# helper functions
# ============================================================================
def nernst_mV(dK_mM):
    """K+ increment dK_mM [mM] -> depolarisation dE_K [mV] (Nernst, 37 C)"""
    return NERNST * np.log((K_rest_mM + dK_mM) / K_rest_mM)

def integrator_filter(dV_mV, tau_pulse_s, tau_m_s):
    """Membrane integrator: a rectangular pulse of amplitude dV and length tau_pulse -> peak displacement dV_peak
    formula (RC membrane, Hille 2001): dV_peak = dV x (1 - exp(-tau_pulse/tau_m))
    when tau_pulse << tau_m: ~ dV x tau_pulse/tau_m."""
    return dV_mV * (1.0 - np.exp(-tau_pulse_s / tau_m_s))

# ============================================================================
# (A) instantaneous peak of a single AP -- quasi-steady cleft (including lateral escape) [core of this revision]
# ============================================================================
# physics: K+ enters a cleft disc of height g and radius R_app at the flux rate j_flux = j/tau_release [mol/cm2/s],
#   and the cleft is laterally open to the bulk ECS. K+ diffuses in two dimensions within the cleft, the lateral escape time
#   tau_lat = R_app^2/(4 D_free) ~0.033 ms, far shorter than the release duration tau_release ~2 ms
#   (release is 60x slower than escape), so the cleft is quasi-steady: release rate = lateral diffusive outflow rate.
# steady two-dimensional diffusion equation (with a uniform volume source j_flux/g):
#   0 = D lap(u) + j_flux/g, with the boundary condition u(R_app) = 0 (bulk)
#   solution (axisymmetric paraboloid): u(r) = (j_flux/g) (R_app^2 - r^2)/(4D)
#   central peak u_0 = (j_flux/g) R_app^2/(4 D_free) = j_flux R_app^2/(4 D_free g)
# units: j_flux[mol/cm2/s] x R_app^2[cm2]/(D[cm2/s] x g[cm]) = [mol/cm3]
print("\n" + "=" * 84)
print("(A) instantaneous peak of a single AP -- quasi-steady cleft (including lateral escape) [the core correction of this revision]")
print("    u_peak = j_flux · R_app² / (4 · D_free · g),   j_flux = j / τ_release")
print("=" * 84)
j_flux = j / tau_pulse              # flux rate during release [mol/cm2/s] (tau_release = 2 ms)
u_A = j_flux * R_app**2 / (4.0 * D_free * gaps_cm)   # [mol/cm³]
print(f"\n  K+ efflux flux rate j_flux = {j_flux:.3e} mol/cm2/s  (j/tau_release, tau_release={tau_pulse*1e3:.0f} ms)")
print(f"  lateral escape time tau_lat = R_app^2/(4D) = {R_app**2/(4*D_free)*1e6:.2f} us  (<< tau_release 2 ms -> quasi-steady holds)")
print(f"  {'gap [nm]':>8} | {'u_peak [uM]':>12} | {'dE_K [mV]':>10} | {'dE_K after filtering [mV]':>15}")
for g_nm, u in zip(gaps_nm, u_A):
    u_uM = u * MOL_CM3_TO_uM            # mol/cm³ → µM
    dV   = nernst_mV(u * MOL_CM3_TO_mM) # mol/cm³ → mM
    dV_f = integrator_filter(dV, tau_pulse, tau_m)
    print(f"  {g_nm:8.0f} | {u_uM:12.2f} | {dV:10.4f} | {dV_f:15.4f}")
u_A_50 = u_A[1]                          # baseline value at g=50 nm [mol/cm3]
print(f"\n  -> instantaneous peak ~1-9 uM (falling as the gap widens), Nernst depolarisation ~0.01-0.08 mV,")
print(f"    after filtering (tau_m=110 ms integration) ~0.0002-0.0014 mV.")

# sensitivity to the release time course: tau_release taken as 0.5-2 ms (the repolarising K+ current is front-loaded, with the peak current in
#   early repolarisation), the instantaneous peak scales as 1/tau_release, i.e. amplified 1-4x accordingly.
print(f"\n  sensitivity to the release time course (g=50 nm, tau_release = 0.5/1.0/2.0 ms):")
for tr in [0.5e-3, 1.0e-3, 2.0e-3]:
    u_tr = (j / tr) * R_app**2 / (4.0 * D_free * gaps_cm[1]) * MOL_CM3_TO_uM
    print(f"    τ_release={tr*1e3:4.1f} ms → u_peak(g=50nm) ≈ {u_tr:5.1f} µM")
print("  -> plausible instantaneous peak ~1-34 uM (tau_release 0.5-2 ms, gap 20-150 nm), always of order uM.")

# ============================================================================
# (B) upper bound on the single-AP peak -- instantaneous constraint (no escape) [not a physical bound]
# ============================================================================
# if the whole per-AP efflux j [mol/cm2] were confined instantaneously within a cleft of height g (escape taken as 0,
# i.e. release treated as a delta function and the measurement taken before any lateral escape), then:
#     u_inst = j / g   [mol/cm² / cm = mol/cm³]
# unit check: j[mol/cm2]/g[cm] = mol/cm3. This value is reachable only if tau_release << tau_lat;
# in reality tau_release (2 ms) >> tau_lat (0.03 ms), so it is a **non-physical upper bound**, useful only as an anchor.
print("\n" + "=" * 84)
print("(B) upper bound on the single-AP peak -- instantaneous constraint (no lateral escape, not a physical bound)")
print("    u_inst = j / g")
print("=" * 84)
u_B = j / gaps_cm                 # [mol/cm³]
print(f"\n  {'gap [nm]':>8} | {'u_inst [mM]':>12} | {'ΔE_K [mV]':>10}")
for g_nm, u in zip(gaps_nm, u_B):
    u_mM = u * MOL_CM3_TO_mM       # mol/cm³ → mM
    dV   = nernst_mV(u_mM)
    print(f"  {g_nm:8.0f} | {u_mM:12.3f} | {dV:10.2f}")
print(f"\n  -> upper bound ~0.07-0.52 mM (dE_K ~0.6-4.3 mV), still below dV_th = {dV_th:.1f} mV.")
print("    This value holds only if the cleft were fully sealed (no lateral escape); the real cleft is open,")
print("    and escape (0.03 ms) is far faster than release (2 ms), so (B) overestimates by tau_release/tau_lat ~60x and is unusable.")

# ============================================================================
# (C) bulk steady state of 1 Hz firing -- cylindrical line source (the old S6 value, mislabeled as "near field")
# ============================================================================
# formula: steady solution of the cylindrically symmetric diffusion equation with first-order clearance (Frankenhaeuser & Hodgkin 1956,
#   J Physiol 131:341, PMID 13320339 [c89], the diffusion model; see also the Nicholson reviews):
#     u(r) = (S / 2πD) · K0(r / λ),  λ = sqrt(D / k)
# where the line-source strength S = Q_b f/d_s [mol/cm/s] (K+ source per cm of axon per unit time),
#   f = firing frequency [1/s] and d_s = varicosity spacing [cm].
# this is the time average (steady state) of the bulk field outside the bundle under 1 Hz firing, **not** the single-AP instantaneous peak.
print("\n" + "=" * 84)
print("(C) bulk steady state of 1 Hz firing -- cylindrical line source (= the old 'near field' value of S6)")
print("    u(r) = (S/2πD)·K0(r/λ),  S = Q_b·f/d_s,  λ = sqrt(D/k)")
print("=" * 84)
f    = 1.0                        # baseline firing frequency [1/s]
d_s  = 5e-4                       # varicosity spacing [cm] = 5 um (midpoint of the 2-10 um range of Goyal & Chaudhury 2013)
S_line = Q_b * f / d_s            # line-source strength [mol/cm/s]
print(f"\n  total K+ efflux per varicosity Q_b = {Q_b:.3e} mol/AP")
print(f"  line-source strength S = Q_b f/d_s = {S_line:.3e} mol/cm/s")
for kname, kk in [("Förstl 1982 (k=0.04/s)", k_fast), ("Hoppe 1991 (k=0.007/s)", k_slow)]:
    for Dname, D in [("D_free", D_free), ("D_tort", D_tort)]:
        lam = np.sqrt(D / kk)
        r   = b_v                      # varicosity surface (the read-out point ~20-150 nm away, i.e. r ~ a)
        u   = (S_line / (2 * np.pi * D)) * k0(r / lam)   # [mol/cm³]
        u_nM = u * MOL_CM3_TO_nM       # mol/cm³ → nM
        dV   = nernst_mV(u * MOL_CM3_TO_mM)
        print(f"  {kname:22s} | {Dname:7s} | λ={lam*1e4:5.1f} µm | "
              f"u(r=a)={u_nM:6.2f} nM | ΔE_K={dV:.2e} mV")
print(f"\n  -> bulk steady state ~6-7 nM (dE_K ~5e-5 mV), about three orders of magnitude below the instantaneous peak (A).")
print("    This is where S6's original 'near field at the ending ~1-7 nM' came from: a bulk time average, not a near-field instantaneous value at the ending.")

# ============================================================================
# overall conclusion (quoting the computed values rather than hard-coded numbers)
# ============================================================================
u_A_uM   = u_A_50 * MOL_CM3_TO_uM       # instantaneous peak at g=50 nm [uM]
dA_raw   = nernst_mV(u_A_50 * MOL_CM3_TO_mM)          # raw depolarisation from the instantaneous peak at g=50 nm [mV]
dA_filt  = integrator_filter(dA_raw, tau_pulse, tau_m) # after filtering [mV]
gap_raw  = dV_th / dA_raw               # raw shortfall factor
gap_filt = dV_th / dA_filt              # shortfall factor after filtering
# d[K+]o needed for the 5 mV Nav1.7 subthreshold amplification (Nernst inverted: dV = NERNST ln((K0+x)/K0) -> x)
dK_Nav17 = K_rest_mM * (np.exp(dV_Nav17 / NERNST) - 1.0)   # [mM] ≈ 0.82 mM

print("\n" + "=" * 84)
print("Overall conclusion")
print("=" * 84)
print(f"""
  (1) Does activation need a steady state? -- No.
     The ending reads the single-AP instantaneous peak (A) of ~{min(u_A)*MOL_CM3_TO_uM:.0f}-{max(u_A)*MOL_CM3_TO_uM:.0f} uM
     (g=20-150 nm), not the bulk steady state (C) of ~6 nM. The two differ by ~3 orders of magnitude, yet both are far below the firing threshold.
     The baseline is [K+]o = 4 mM, so a near-field instantaneous value of ~uM is the sensible order (the user's intuition, confirmed); ~nM is the
     time average of a single fibre firing at 1 Hz, not the instantaneous value the ending reads.

  (2) Depolarisations from the three concentrations (raw / after the tau_m=110 ms integrator):
     (A) instantaneous peak   g=50 nm {u_A_uM:.1f} uM  -> {dA_raw:.3f} mV / {dA_filt:.4f} mV after filtering
     (B) instantaneous upper bound ~0.07-0.52 mM -> ~0.6-4.3 mV (not a physical bound)
     (C) bulk steady state ~6 nM       -> ~5e-5 mV
     Threshold voltage dV_th = {dV_th:.1f} mV (derived from the empirical u_th=6.8 mM; class A reference RMP {V_rest} -> threshold {V_thr} mV, [c134])

  (3) Conclusion: the K+ flux of a single varicosity -- instantaneous peak or steady state -- cannot reach the firing threshold.
     - At g=50 nm the instantaneous peak (A) is ~{gap_raw:.0f}x (raw) short of the AP threshold (~{dV_th:.1f} mV), and ~{gap_filt:.0f}x after the integrator.
     - Even the lower Nav1.7 limit (~5 mV subthreshold amplification) needs d[K+]o ~{dK_Nav17:.2f} mM, still ~2-3 orders of magnitude
       above the ~uM instantaneous peak, so the flux cannot even reach a "just detectable depolarisation".
     - Reaching the mM threshold requires a "store event": many cells releasing in synchrony in a confined space (high impedance in the lesion /
       a damaged needle source), which is exactly where §2.2 of the main text rests its claim that the source must be a collective event -- a single varicosity is never the source.

  (4) Correction to S6: replace "near field at the ending ~1-7 nM" with
     "single-AP instantaneous peak ~1-9 uM (quasi-steady cleft including lateral escape); bulk steady state ~6 nM".
     The conclusion is unchanged, but the near-field magnitude is corrected from nM to uM (instantaneous), and the shortfall from "4-6 orders of magnitude" to
     "~2-3 orders (raw) for the instantaneous peak / ~4-5 orders after integration; ~6 orders for the bulk steady state".
          """)

# ============================================================================
# (D) the full flux (adding source b, the VSMC, and the endothelial non-source geometric negative result -- (A)(B)(C) above cover only the varicosity of source a)
# ============================================================================
# the "three K+ sources" of S6:
#   (a) sympathetic varicosity AP -> K+ (repolarising Kv)       -- already computed above, ~1-9 uM instantaneously
#   (b) vascular smooth muscle (VSMC) relaxation -> K+ (BKCa) -- added in this section
#   endothelial EDH (SK/IK, not a source, removed from the source table)      -- added in this section (Edwards 1998, myoendothelial space at mM levels)
#   (c) cell damage -> K+ (only near a needle track)   -- the dam-break trigger, reaching mM, not summed into the resting flux
print("\n" + "=" * 84)
print("(D) the full flux (adding source b, the VSMC, and the endothelial non-source geometric negative result)")
print("=" * 84)

# --- source (b): K+ efflux from VSMC relaxation (Ca2+ sparks -> BKCa -> STOC cyclical current) ---
# [revised 2026-08-22, aligned with source_b_full_field.py] the old model j_VSMC = C_m dV_hyp/F
#   (net charge of one 25 mV hyperpolarisation = the capacitive lower bound 0.26 pmol/cm2) **underestimated by ~22x**: the K+ efflux is a BKCa
#   tonic **cyclical current** (continuously offsetting the inward leak, not a single displacement), of the order of the STOC cyclical current.
#   dV_hyp = 25 mV (amplitude of the BKCa-mediated hyperpolarisation; EDH is typically 10-30 mV, Nelson & Quayle 1995,
#   PMID 7733230 [c100]).I_STOC = 250 pA × 100 ms(Benham & Bolton 1986, PMID 2442353
#   [c163] largest STOC) -> per STOC Q_STOC = 25 pC -> j_STOC = Q_STOC/(F S_VSMC) ~5.6 pmol/cm2.
dV_hyp  = 25e-3                     # [V] = 25 mV
j_hyp   = C_m * dV_hyp / F          # [mol/cm2] capacitive lower bound (net charge of one 25 mV step) = 0.26 pmol/cm2
# VSMC surface area (Smirnov & Aaronson 1992, PMID 1284312, human mesenteric artery VSMC: capacitance ~46 pF ->
#   46e-12 F / 1e-2 F/m2 = 4600 um2; a direct measurement, not a geometric lower bound. The old 1131 um2 underestimated it ~4x):
S_VSMC  = 4.6e-5                    # surface area [cm2] = 4600 um2
I_STOC  = 250e-12                   # [A] peak STOC current (Benham & Bolton 1986 [c163], largest)
T_STOC  = 100e-3                    # [s] STOC duration
Q_STOC  = I_STOC * T_STOC           # [C] = 2.5e-11 C = 25 pC
j_STOC  = Q_STOC / (F * S_VSMC)     # [mol/cm2] charge moved per STOC = 5.6 pmol/cm2 ~22x the capacitive lower bound
print(f"\n  source (b) VSMC: STOC cyclical current (Ca2+ sparks -> BKCa), {Q_STOC*1e12:.0f} pC per STOC -> "
      f"{j_STOC*1e12:.2f} pmol/cm²")
print(f"         = {j_STOC/j_hyp:.0f}x the capacitive lower bound C_m dV_hyp/F = {j_hyp*1e12:.2f} pmol/cm2"
      f"(cyclical current vs single displacement)")
print(f"         VSMC surface area ~{S_VSMC*1e8:.0f} um2 (46 pF, human mesenteric), total K+ per STOC = "
      f"{Q_STOC/F:.2e} mol = {Q_STOC/F/Q_b:.0f}x the varicosity Q_b")
# read-out distance for source b (anchored to measurements on 2026-08-22, Luff 2000 [c167] PMID 10602088): the K+ of source b is released
#   from the **VSMC surface**, and the sensory ending is an **SP+ sensory C-fibre varicosity** at **0.4-2 um** from the VSMC
#   (in most cases; SP- sympathetic varicosities lie closer, <1 um; SP+ endings form no junction with the SMC, so diffusion is at the um scale rather than across an nm cleft),
#   and **not the 50 nm cleft of source a** (that one is the nerve-nerve apposition between sympathetic varicosity and sensory ending [c49]).
#   the read-out point is scanned over 0.4/1/2 um, with the representative value 1 um (the midpoint of the measured range).
g_b_smc = 1.0e-4                     # [cm] = 1 um read-out point for source b (VSMC surface -> SP+ sensory varicosity, Luff 2000 [c167])
# the concentration at this 1 um point comes from the full cylindrical-source reaction-diffusion field (source_b_full_field.py):
#   STOC peak (J_stoc=56 pmol/cm2/s, uniform cylindrical convention) = 99 uM; near-cluster upper bound of a transient point source (1 um) = 865 uM.
# the old "u_VSMC_inst = j_STOC/g(50 nm)" treated source b as a cleft source apposed at 50 nm, which is the wrong geometry (an overestimate of ~2.6x).

# --- endothelium (not a source): SK/IK -> K+ (EDH) ---
# Edwards 1998 (Nature 396:269, PMID 9834033 [c125]): ACh -> endothelial SKCa/IKCa -> K+ efflux,
#   myoendothelial space [K+] 4.6->11.6 mM (**the local myoendothelial value**, mM level).
# mechanism review [c123] Garland & Dora 2017 (PMID 26752699): endothelial [Ca2+]i up -> SKCa/IKCa -> hyperpolarisation -> K+ efflux.
# key geography: the myoendothelial space lies **under the endothelium** (intimal side), while the sensory ending lies in the **adventitia/media** ([c49], alongside varicosities and
#   VSMCs), and the two are separated by the full thickness of the media (a few um to tens of um in arterioles). So the mM myoendothelial value,
#   once diluted by diffusion and clearance across the media, arrives at the sensory ending at the ~uM level (the same order as (b), not mM).
print(f"\n  endothelium (not a source) EDH: Edwards 1998, myoendothelial [K+] 4.6->11.6 mM (**mM locally at the myoendothelial space**,"
      f"[c125] PMID 9834033)")
print("         but the sensory ending lies in the adventitia/media ([c49]) and does not read the myoendothelial space directly, so by the time it arrives at the ending it is diluted to ~uM.")

# --- sum of the full flux (a + b; the endothelium, once diluted, is of the same order) ---
u_a_mid = u_A[1] * MOL_CM3_TO_uM            # varicosity instantaneous value at g=50 nm [uM] ~3.4
u_b_eff = 99.0                              # STOC peak at the 1 um read-out point on the VSMC [uM] (cylindrical convention of source_b_full_field.py)
#   geometric correction (2026-08-22, Luff 2000 [c167]): the old u_b_eff = 8.6 x 22 ~187 uM used the g=50 nm **cleft**
#   (the source-a convention), which is wrong: the K+ of source b leaves the VSMC surface and the SP+ sensory varicosity lies 0.4-2 um from the VSMC,
#   so the read-out point should be 1 um (99 uM in the cylindrical convention). The near-cluster upper bound of a transient point source (1 um) is ~865 uM, see full_field [3.5].
u_total = u_a_mid + u_b_eff                  # total near-field flux [uM] ~102
# threshold (single convention): u_th = 6.8 mM (the empirical concentration anchor of Tkachenko 2023, total [K+]o 10.8 minus K_rest)
u_th = 6.8e3                                 # full threshold 6.8 mM -> dV_th = 26.71 ln(10.8/4.0) ~26.5 mV [uM]
print(f"\n  full near-field flux (a+b: source a, the varicosity at the g=50 nm cleft; source b, the VSMC at the 1 um read-out point [Luff 2000, 0.4-2 um]):"
      f"varicosity ~{u_a_mid:.1f} uM + VSMC ~{u_b_eff:.1f} uM ~ {u_total:.0f} uM")
print(f"  -> about {u_th/u_total:.0f}x short of the full threshold of 6.8 mM (dV_th ~26.5 mV).")
print(f"  (the old C dV convention, 'ordinary skin ~170x', is abandoned; with the 22x STOC cyclical current plus the 1 um read-out point"
      f"the corrected source b is ~{u_b_eff:.0f} uM, and with the varicosity added ~{u_total:.0f} uM.)")
print(f"  -> conclusion (direction unchanged): after adding source (b) (with the endothelium as a non-source) the full flux is of order {u_total:.0f} uM,"
      f"still about {u_th/u_total:.0f}x below the full threshold,")
print("     so it still cannot reach the mM threshold; crossing it still requires a 'store event' (dam break / resonance).")

# ============================================================================
# (E) meridian density: near-field scaling (user's correction -- density means more varicosities and shorter mean distance, scaling the near field rather than the bulk)
# ============================================================================
# the user's correction: why does density rise? It comes from a greater sympathetic and vascular supply, showing up as
#   (i) more varicosities -> more varicosities facing each sensory ending, N_boutons up (more near-field sources)
#   (ii) a shorter mean distance -- but **the two distances are kept separate** (the user's further correction of 2026-08-22):
#       source a = the varicosity-to-ending cleft g_a (20-150 nm [c49]); source b = the VSMC-to-ending read-out point g_b
#       (0.4-2 um, measured, Luff 2000 [c167]) -- both are near-field and scale as 1/g, but g_a is not g_b,
#       so the scaling cannot share a single "gap g".
# both are **near-field** effects (the ending reads the sources within its own cleft), not (merely) a bulk regional average.
# the previous version scaled "density" as a bulk quantity, which is wrong: density first changes the **local coupling** of the ending (number of sources plus distance),
#   not the regional total. The near field scales as N_boutons x (1/g), and both rise with density.
print("\n" + "=" * 84)
print("(E) meridian density: near-field scaling (density = more varicosities + smaller gaps, not a bulk effect)")
print("=" * 84)

# --- anchoring factors (with literature support) ---
# density (revised 2026-08-23; the old 4.8x is dropped):
#   the old 4.8x was the PCV occurrence rate at acupoints 87.5% versus 18.1% off them (Alvarez-Prats 2019, PMID 31015854),
#   but occurrence rate is not density (Poisson gives ~10x, clustering less than 4.8, direction unknown), and only acupoints were compared with points 4 cm away (meridian segments were not measured).
#   split into two coefficients:
#   · 1.5x along the meridian = the average along the line (acupoints 3.0 x an acupoint share along the meridian of ~0.15-0.33 plus ~1.0 between acupoints)
#   · 3.0x at acupoints = the local microvessel density at acupoints (a conservative placeholder; Liu 2014/Hsiu 2007 report only "significantly higher" without a factor;
#     no difference among CV3/4/5/7 on the Ren meridian, PMC8099720, so no extra amplification along the segment)
#   also: vascularisation is a proxy, and varicosities scaling with vessels is still an assumption (the user: density = greater sympathetic and vascular supply -> more varicosities).
density_x  = 1.5    # meridian coefficient (main value, PSC conducting along the meridian)
dens_point = 3.0    # acupoint coefficient (local upper limit at the needle site, printed for comparison only)
# recruitment: attention and intent recruit extra varicosities, lower bound ~1.5x (PMID 31347763), VA 0->90% (PMID 15049717).
recruit_x = 2.0

# --- near-field baseline (source a varicosity + source b VSMC, ordinary skin) ---
# the two distances (the user's correction of 2026-08-22): source a = the varicosity-to-ending cleft, 20-150 nm [c49];
#   source b = VSMC surface to SP+ sensory varicosity, 0.4-2 um (measured, Luff 2000 [c167], represented by 1 um)
#   -- **not the same g**.
u_a_mid   = u_A[1] * MOL_CM3_TO_uM   # a single varicosity at g=50 nm ~3.4 uM (Section A)
u_b_eff   = 99.0                      # STOC peak at the 1 um read-out point of a single VSMC (cylindrical convention, see section (D) / full_field)
u_near_base = u_a_mid + u_b_eff       # ~102 uM (the old g=50 nm figure of 190 uM is void)

# --- near-field scaling (density -> more varicosities and vessels; recruitment -> more varicosities firing) ---
# source (a), the varicosity: x density (more varicosities facing the ending) x recruitment (more of them firing)
u_a_dens = u_a_mid * density_x * recruit_x
# source (b), the VSMC: x density (more vessels); recruitment is a varicosity firing event and is not multiplied into the VSMC directly (conservative, no downstream NA amplification added)
u_b_dens = u_b_eff * density_x
u_near_dens = u_a_dens + u_b_dens     # near field (density + recruitment)
u_near_point = u_a_mid * dens_point * recruit_x + u_b_eff * dens_point   # 3.0x local upper limit at acupoints
print(f"  near field in ordinary skin (a+b: source a at the g=50 nm cleft + source b at the 1 um read-out point [Luff 2000, 0.4-2 um]):"
      f"{u_near_base:.0f} uM (varicosity {u_a_mid:.1f} + VSMC {u_b_eff:.1f})")
print(f"  density {density_x:.1f}x (varicosities + vessels) + recruitment {recruit_x:.1f}x (varicosity firing) -> "
      f"near field ~{u_near_dens:.0f} uM")
print(f"  acupoints {dens_point:.1f}x (local upper limit): near field ~{u_near_point:.0f} uM (the needle site, not the main value for conduction along the meridian)")
print(f"  -> about {u_th/u_near_dens:.1f}x short of the full threshold of 6.8 mM (near field, raw, the anchored part).")

# --- unanchored factor (qualitative): shorter distances -> near field scales as 1/g (**the two distances kept separate**) ---
# source a cleft g_a: varicosity to ending, 150->20 nm = 7.5x (20 nm being the smallest synaptic cleft, a physical upper bound)
# source b read-out point g_b: VSMC to SP+ sensory varicosity, baseline 0.4-2 um (anchored by Luff 2000 [c167]); but
#   whether the VSMC-to-ending distance is shorter on meridians than off acupoints still lacks a single PMID (it needs EM quantification at meridian-specific sites).
# TODO [to check]: an anatomical quantification of the mean VSMC-to-ending distance at acupoints and meridians versus off them, to anchor the meridian scaling of g_b.
gap_a_max     = 150.0 / 20.0          # the 7.5x multiplies source a (the cleft) only; the meridian shortening of source b is unanchored and is not applied yet
u_near_gapmax = u_a_dens * gap_a_max + u_b_dens
print(f"\n  unanchored: source a cleft g_a, 150->20 nm = {gap_a_max:.1f}x (multiplies the source-a varicosity only);"
      f"the source b read-out point g_b has an anchored baseline (Luff 2000, 0.4-2 um), its meridian shortening is unanchored and is not applied yet.")
print(f"    If it were included (the most favourable case), the near field would be ~{u_near_gapmax:.0f} uM, still ~{u_th/u_near_gapmax:.1f}x short of the full threshold of 6.8 mM.")
print(f"  -> anchored conclusion: density x recruitment narrows the near-field shortfall from ~{u_th/u_near_base:.0f}x (ordinary skin) to ~{u_th/u_near_dens:.1f}x (1.5x along the meridian, where source b already dominates).")
print(f"    A narrower source a cleft (unanchored, upper bound {gap_a_max:.1f}x) narrows it at most to ~{u_th/u_near_gapmax:.2f}x; none of the four conventions")
print(f"    (ordinary {u_near_base:.0f} / meridian {u_near_dens:.0f} / acupoint {u_near_point:.0f} / cleft upper bound {u_near_gapmax:.0f} uM) crosses the full threshold of 6.8 mM; a literature anchor is still needed for the meridian shortening of the source a cleft (the source b read-out point is anchored by Luff 2000).")
print(f"  -> conclusion (closer to threshold after the STOC cyclical correction, direction unchanged): density x recruitment is **near-field** scaling (number of sources plus distance),")
print(f"    source b (~{u_b_dens:.0f} uM) dominates, and the meridian value of ~{u_near_dens:.0f} uM is still ~{u_th/u_near_dens:.1f}x short of the full threshold of 6.8 mM;")
print(f"    no near-field convention crosses the threshold, and crossing it still requires a 'store event' (dam break / resonance).")
# [c151] Dodge 1994 (PMID 7923638) partly anchors the "sympathetic -> vessel (SMC)" leg of gap_factor:
#   EM quantification of rabbit ear artery (peripheral) versus middle cerebral artery (central): releasable varicosities (bare varicosities within <1 um of the SMC)
#   density 18 versus 2.8 per 500 um of perimeter (6.4x peripherally); mean varicosity-SMC gap 1.18+/-0.06 versus 4.95+/-0.23 um
#   (4.2x tighter peripherally); close appositions under 500 nm 25% versus 3% (8x peripherally). So peripheral neurovascular coupling is both denser and closer.
#   WARNING: this anchors only the "sympathetic -> vessel (SMC)" leg (the arterial NEJ), not the "sensory -> sympathetic" leg (the sensory ending to sympathetic varicosity gap,
#   still lacks a single PMID); and it concerns rabbit ear artery (not human skin meridians, not capillaries). It does, however, set a quantitative precedent for "tightness peripherally".
#   mind the scale: a varicosity-SMC gap of 1.18 um is an order of magnitude larger than the 20-150 nm sensory cleft (NA diffusing at the um scale versus K+ across a synapse at the nm scale).
print(f"  [c151] Dodge 1994 (PMID 7923638) partly anchors the 'sympathetic -> vessel' leg of gap_factor: releasable varicosity density")
print(f"    18 versus 2.8 per 500 um of perimeter (6.4x peripherally), varicosity-SMC gap 1.18 versus 4.95 um (4.2x tighter peripherally),")
print(f"    close appositions under 500 nm 25% versus 3% (8x peripherally) = an EM precedent for a peripheral neurovascular coupling that is both denser and closer.")
print(f"    WARNING: the 'sensory -> sympathetic' leg is still missing (the sensory ending to sympathetic varicosity gap has no single PMID); and the data are from rabbit ear artery, not skin meridians.")

# --- the bulk dimension of higher density (the user's addition): more release capacity + less clearance = the precondition for a store event ---
# the previous section treated density as near-field scaling (more varicosities, smaller gaps). The user adds that density also has a **bulk** dimension:
#   higher density = (i) a higher total local K+ release capacity (sources per volume proportional to vessel and varicosity density)
#          (ii) more cells, vessels and structure -> higher ECS tortuosity lambda -> lower effective diffusion D_eff = D/lambda^2
#             -> less diffusive clearance pressure (K+ escapes less readily and is retained longer).
#   This is exactly the **precondition** for a store event (dam break / resonance): turning the local tissue into a better K+ reservoir (more sources, slower leakage).
#   The difference from a dam break lies in magnitude: the rise in lambda from density is small (unanchored, estimated ~1.3-1.6x), whereas
#   the shutdown of clearance in a dam break is large (k from 4.6 to 0.4e-3 /s, ~1000x, Sykova, ischaemia).
# order of magnitude: density 1.5x (meridian) / 3.0x (acupoint) x clearance ~1.5-2x (higher lambda) ~ 2-6x bulk scaling -> does not close the uM-to-mM gap (~5 orders);
#   closing it still requires a dam break (clearance shutdown) or resonance (synchronous whole-cell K+ stores). Density lowers the threshold; it does not shut the gate itself.
print(f"\n  [user's addition, bulk dimension] higher density also has a bulk effect: (i) more release capacity (source density proportional to vessels and varicosities)")
print(f"    (ii) less clearance (more structure -> higher lambda -> lower D_eff) = the precondition for a store event (more sources, slower leakage), the same physics as a dam break but smaller in magnitude:")
print(f"    density ~1.5x (meridian) / ~3.0x (acupoint) x clearance ~1.5-2x ~ 2-6x bulk scaling, which does not close the uM-to-mM gap (~5 orders).")
print(f"    WARNING: the rise in lambda from density is unanchored (tortuosity at acupoints has not been measured directly), so this is an estimate pending evidence.")

# ============================================================================
# (F) the capillary wall: K+ sensing and conduction, not a (major) source (the user's follow-up: how much K+ does the capillary wall supply during vasodilatation)
# ============================================================================
# literature (verified online, three complementary lines):
#   (i)   Jackson 2017 Microcirculation 24:e12319, PMID 27652592 -- the authoritative review of endothelial Kir,
#         providing three quantitative anchors (A1-A3, below).
#   (ii)  Longden 2017 Nat Neurosci 20:717, PMID 28319610 -- repolarisation of active neurons releases K+
#         ([K+]o -> ~10 mM), which is sensed by **capillary endothelial Kir2.1**, causing hyperpolarisation that is conducted **retrogradely for mm** along the endothelium
#         through gap junctions (an electrical syncytium) -> upstream arteriolar dilatation (functional hyperaemia).
#   (iii) Longden, Hill-Eubanks & Nelson 2016, J Cereb Blood Flow Metab 36:492,
#         PMID 26661232 -- capillary endothelium **lacks SK/IK (Ca2+-activated K+ channels)**, so it cannot release K+ through SK/IK the way
#         arteriolar endothelium does (a non-source, Edwards 1998).
#
# the three quantitative anchors of Jackson 2017 (PMID 27652592):
#   A1. capillary and microvascular endothelial RMP ~-30 to -40 mV (the main text's "intact pressurised vessels
#       ~30-40 mV"), so taking dV_cap = 5-10 mV below is reasonable.
#   A2. **only ~144 functional Kir channels per endothelial cell** (rat mesenteric artery, Sonkusare 2016 data)
#       -- so few channels that even with all of them open the K+ efflux is minute -> a capillary is not an effective K+ source.
#   A3. **a K+ sensing threshold of ~8-10 mM** (interstitial K+ accumulation in active tissue is "on the order of 8-10 mM";
#       3-5 -> 8-15 mM converts into hyperpolarisation) -- this is the [K+]o needed to activate capillary Kir,
#       which is ~1-2 orders of magnitude above the near-field instantaneous peak of this model (~81 uM ordinary / ~127 uM at 1.5x along the meridian).
#       => two conclusions: (a) a capillary is a **downstream sensing element that reads mM**, not a source that produces uM;
#       (b) near-field uM transients cannot even activate capillary Kir, supporting the claim that crossing the threshold requires a bulk dam break or resonance.
#   WARNING: subtype correction -- capillary endothelium expresses Kir2.1 (the obligatory subunit, knockout abolishes the current) plus Kir2.2/2.3 mRNA
#      (Jackson 2017, main text); the precise wording is "has Kir2.x and **no SK/IK**", not "Kir2.1 only".
#
# quantitative treatment (charge conservation, as for sources b and c):
#   dV_cap = 5-10 mV of hyperpolarisation (produced by the Kir outward current as [K+]o goes from 3 to 15 mM, small in amplitude):
#   j_cap = C_m dV_cap/F -- the K+ efflux needed to hyperpolarise an EC by 5-10 mV.
print("\n" + "=" * 84)
print("(F) the capillary wall: K+ sensing and conduction, not a (major) source")
print("=" * 84)

dV_cap = np.array([5e-3, 10e-3])        # capillary EC hyperpolarisation of 5-10 mV (Jackson 2017 / Longden 2017, small amplitude)
j_cap  = C_m * dV_cap / F               # K+ efflux [mol/cm2] (charge conservation)
print(f"  capillary EC hyperpolarisation dV_cap = 5-10 mV (RMP -30 to -40 mV -> more negative; Jackson 2017)")
print(f"  j_cap = C_m·ΔV_cap/F = {j_cap[0]*1e12:.2f}–{j_cap[1]*1e12:.2f} pmol/cm²")
print(f"  -> 1/{j/j_cap[0]:.0f} to 1/{j/j_cap[1]:.0f} of the varicosity's {j*1e12:.2f} pmol/cm2;"
      f"1/{j_STOC/j_cap[0]:.0f} to 1/{j_STOC/j_cap[1]:.0f} of the VSMC's {j_STOC*1e12:.2f} pmol/cm2.")
print(f"  anchored by channel counts (Jackson 2017): a microvascular EC carries only ~144 functional Kir channels,")
print(f"    and ECs have a high membrane resistance of 2-100 Gohm, so a few channels can shift the membrane potential, which shows that Kir acts as")
print(f"    a 'membrane-potential modulator' (a hyperpolarisation amplifier) rather than a route for bulk K+ efflux; conversely, a capillary is not a K+ source.")
# consistency of the K+ sensing threshold (Jackson 2017, A3): capillary Kir needs ~8-10 mM, against the near-field uM
K_sense_lo, K_sense_hi = 8.0, 10.0      # [mM] interstitial K+ accumulation in active tissue (Jackson 2017, main text)
print(f"  K+ sensing threshold ~{K_sense_lo:.0f}-{K_sense_hi:.0f} mM (Jackson 2017) versus the near-field instantaneous"
      f"{u_total:.0f} uM (ordinary) / {u_near_dens:.0f} uM (meridian):")
print(f"    ~{K_sense_lo*1e3/u_total:.0f}-{K_sense_hi*1e3/u_total:.0f}x higher (ordinary),"
      f"~{K_sense_lo*1e3/u_near_dens:.0f}-{K_sense_hi*1e3/u_near_dens:.0f}x higher (meridian).")
print(f"    => the capillary reads the mM level (the bulk dam-break regime), and a near-field uM value cannot even reach capillary Kir.")
# how is that 8-10 mM reached? (the user's follow-up) -- bulk synchronous firing plus a ceiling, not single-cell near field
#   Heinemann & Lux 1977, Brain Res 120:231, PMID 832122 [c148]: synchronous or repetitive stimulation of cat cortex raised
#   extracellular K+ to a "ceiling" of ~10.2 mequiv/l (~10 mM), reached when active glial uptake plus the reduced release at high K+
#   (lower driving force) balance release against uptake in a steady-state ceiling.
#   Sykova 1983 [c84] (PMID 6139844): cortex at rest 2.8-3.4 -> up to 10.2 mM -> above 12 mM triggers spreading depression.
#   mechanism = **bulk synchronous release** (many cells extruding K+ during AP repolarisation at once) accumulating in a restricted ECS faster than clearance
#   (glial Na/K pump plus diffusion) can remove it -> the "store event" of this model (dam break / resonance), not the uM near field of a single varicosity.
print(f"  how 8-10 mM is reached: bulk synchronous firing plus a ceiling, not single-cell near field --")
print(f"    Heinemann & Lux 1977 [c148] (PMID 832122): synchronous cortical stimulation -> K+ rises to a ceiling")
print(f"    of ~10.2 mequiv/l, balanced by active glial uptake plus reduced release at high K+; Sykova 1983 [c84]: cortex")
print(f"    2.8-3.4 -> 10.2 mM, with more than 12 mM triggering spreading depression. = the 'store event' of this model (bulk synchrony + confinement + lagging clearance).")
# key caveat: the ceiling is a CNS (cortical) value; in peripheral nerve at 36 C it rarely exceeds 1 mM (Hoppe 1991 [c112])
print(f"  WARNING: but 10-12 mM is a CNS cortical value: peripheral nerve at 36 C rarely exceeds 1 mM (Hoppe 1991 [c112],")
print(f"    a temperature-dependent value, only a few mM at 22 C). Meridians are **peripheral** tissue, so the 8-10 mM needed for capillary Kir is even harder")
print(f"    to reach there (the peripheral ceiling is ~1 mM, still below the full threshold of 6.8 mM), which again supports the claim that crossing the threshold requires a bulk store.")
# graded K+ vasodilatation (the user's follow-up: is the warming at Laogong a capillary dilatation signal):
#   K+ vasodilatation is **graded**, with more than the single 8-10 mM capillary Kir route:
#   Burns & Cohen 2004 [c149] (PMID 15280082): in hamster cremaster arterioles, K+ from 5 to 20 mM dilates them, and
#   ouabain (Na/K-ATPase block) largely abolishes both the hyperpolarisation and the dilatation, while Ba2+ (Kir block) only shortens the time course ->
#   **the Na/K-ATPase is the main driver (low threshold, Km ~1-2 mM) and Kir a higher-threshold secondary route (setting the time course and kinetics)**.
#   implication: peripheral warming at Laogong (intent -> sympathetic -> local K+ of ~1-2 mM) can be driven by the Na/K-ATPase,
#   without needing 8-10 mM for capillary Kir -- "capillary Kir is out of reach peripherally" is not "there is no K+ vasodilatation peripherally".
print(f"  graded K+ vasodilatation (Burns & Cohen 2004 [c149], PMID 15280082):")
print(f"    the main route of K+ dilatation is the Na/K-ATPase (abolished by ouabain, low threshold, Km ~1-2 mM), while Kir (8-10 mM)")
print(f"    only sets the time course and kinetics (Ba2+ block merely shortens it). So peripheral warming at Laogong (~1-2 mM) can be driven by the Na/K-ATPase")
print(f"    without needing 8-10 mM for capillary Kir -- 'capillary Kir is out of reach' is not 'there is no K+ vasodilatation peripherally'.")
# the warming phenomenon itself is documented, so do not mark it "to check": intent -> skin sympathetic -> self-regulation of skin temperature =
#   [c72] Taub & Emurian 1976 (PMID 990346): a single feedback site, learnt in four training sessions, 2.2 F on average (up to 6.5 F),
#   and 9-14 F of bidirectional control within 15 min after training = trainable modulation of skin sympathetic vasomotor output by intent (the phenomenon is anchored).
#   what remains **to check is the mechanism**: [K+]o at that site during intent has not been measured directly, so K+-driven and neural (autonomic) dilatation are not separated.
print(f"  the warming phenomenon itself is documented (not 'to check'): [c72] Taub & Emurian 1976 (PMID 990346)")
print(f"    intent and biofeedback -> 2.2 F (up to 6.5 F) of skin temperature self-regulation, 9-14 F within 15 min after training = trainable")
print(f"    modulation of skin sympathetic vasomotor output by intent. WARNING: only the mechanism remains to be checked: [K+]o during intent has not been measured, so")
print(f"    K+ driving (Na/K-ATPase) and neural (autonomic) dilatation are not separated; ouabain, Ba2+ or autonomic blockade,")
print(f"    or a skin K+ microelectrode (with sweat contamination controlled), would be needed to settle it.")
# redundancy caveat (Joyner & Wilkins 2007 [c152], PMID 17640934): vasodilatation has **no single obligatory factor** --
#   a century of research on exercise hyperaemia (skeletal muscle flow up 100x) has found no obligatory factor: single, double or triple blockade of NO, adenosine, ATP or KATP leaves hyperaemia intact.
#   K+ (Na/K-ATPase/Kir) is one of many redundant factors, not obligatory. Two constraints apply: (i) sympathetic withdrawal alone gives only ~3x (an upper bound), and
#   (ii) humans have no cholinergic sympathetic vasodilator nerve. So "warming at Laogong = K+-driven" should be phrased as "one candidate mechanism", not "the main route" or "obligatory".
#   WARNING: the redundancy argument actually supports the multi-source architecture of this model ("three K+ sources plus the non-ionic ATP/P2X route"); multiple sources are necessary, not a defect.
print(f"  [c152] Joyner & Wilkins 2007 (PMID 17640934), redundancy caveat: vasodilatation has **no single obligatory factor** --")
print(f"    more than 100 years of work on exercise hyperaemia has found no obligatory factor (single, double or triple blockade of NO, adenosine, ATP or KATP leaves it intact). So K+")
print(f"    (Na/K-ATPase/Kir) is **one** redundant factor, not obligatory; and sympathetic withdrawal gives only ~3x, humans have no")
print(f"    cholinergic sympathetic vasodilator nerve -> 'K+-driven warming at Laogong' should be phrased as 'one candidate mechanism', not 'the main route' or 'obligatory'.")
print(f"    WARNING: the redundancy argument actually supports the multi-source architecture of this model ('three K+ sources plus ATP/P2X'): multiple sources are necessary, not a defect.")
print(f"  conclusion: the K+ efflux from the capillary wall is ~0.05-0.1 pmol/cm2 (only ~144 Kir channels per cell), about")
print(f"    ~1/10-1/20 of the varicosity's, and it is a **response (an amplifier) to neuronal K+** (the real source, ~10 mM) rather than an independent source.")
print(f"    a capillary = a K+ sensing and electrical conduction element ('K+ initiation plus electrical conduction', Longden 2017) that")
print(f"    **does not constitute a new source of extracellular K+ accumulation** and is therefore not added to the sum of the three sources.")
# [c150] Poli 2026 (PMID 41609600, cardiac NVU) adds: sympathetic varicosities **appose the capillary endothelium directly** (EM, Fig. 1C,
#   with endothelial COMT expression) = direct anatomical evidence for the last hop of "sensory nerve -> sympathetic -> vessel (capillary)" (in heart, not skin).
#   But the communication on the capillary side is **adrenergic, NA -> endothelium/pericytes** (synaptic-like or paracrine spillover, which the authors do not distinguish),
#   not K+ -- complementary to "no SK/IK in capillaries = not a K+ source": the capillary is a sympathetic target whose end effector is adrenergic.
#   WARNING: the causal direction is counter-intuitive: sympathetic **loss** raises capillary density while lowering calibre (compensatory remodelling, 155.8 -> 196.4 per area),
#   so "sympathetic-vascular density up" should be phrased as sympathetic **innervation density** up, not as "sympathetic input increases capillary **number**".
print(f"  [c150] Poli 2026 (PMID 41609600, cardiac NVU) adds: EM shows sympathetic varicosities apposing the capillary endothelium directly")
print(f"    (Fig. 1C, with endothelial COMT expression) = direct anatomical evidence for the last hop of 'sensory nerve -> sympathetic -> vessel (capillary)'.")
print(f"    But the communication on the capillary side is adrenergic, NA -> endothelium/pericytes (not K+), which complements 'no SK/IK in capillaries = not a K+ source':")
print(f"    the capillary is a sympathetic target and the end effector is adrenergic. WARNING: the causal direction is counter-intuitive -- sympathetic loss raises capillary")
print(f"    density while lowering calibre (compensatory remodelling, 155.8 -> 196.4 per area), so 'sympathetic-vascular density up' should be phrased as")
print(f"    sympathetic **innervation density** up, not 'sympathetic input raises capillary **number**'.")

# ============================================================================
# appendix: scaling to a whole bundle of ~40 fibres (sums the bulk only; it does not change the instantaneous peak a single ending reads)
# ============================================================================
print("=" * 84)
print("Appendix: scaling to a whole bundle of ~40 fibres firing in synchrony")
print("=" * 84)
N_fib = 40
u_bulk_40 = S_line * N_fib / (2 * np.pi * D_free) * k0(b_v / np.sqrt(D_free / k_fast)) * MOL_CM3_TO_nM
print(f"  bulk steady state x 40 fibres ~{u_bulk_40:.0f} nM (still nM, ~6 orders below threshold).")
print("  The instantaneous peak (A) does not scale with the number of fibres: each sensory ending reads the cleft of the varicosity it faces,")
print("  and 40 varicosities do not share one cleft (they are 2-10 um apart and each is independent).")
