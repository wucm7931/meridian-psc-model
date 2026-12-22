# -*- coding: utf-8 -*-
"""
model_v2 · shared physical constants and tissue parameters (single source of truth)
=====================================================
Design rules (see 00_overview.md §3):
  · every numeric literal carries an inline comment giving the source (PMID/local file) plus the original measured value.
  · derived values (class B) are computed on the spot from the raw values; results are never hard-coded.
  · unit rules: 1 mol/m3 = 1 mM; 1 pmol/cm2 = 1e-8 mol/m2; 1 um2 = 1e-12 m2.

The physical constants (F, R, T) are SI-defined and not literature measurements; the rest are literature values (class A)
or quantities derived from class A (class B). Imported by the sub-module scripts.
"""

# ----------------------------------------------------------------------
# physical constants (SI-defined, no literature)
# ----------------------------------------------------------------------
F      = 96485.0          # Faraday constant [C/mol]
R_gas  = 8.314            # gas constant [J/(mol K)]
T      = 310.0            # body temperature 37 C [K]
N_A    = 6.02214076e23    # Avogadro constant [/mol] (SI-defined, used to convert ion counts)

# ----------------------------------------------------------------------
# class B · Nernst factor (derived from R/T/F)
#   formula: dV = (R T/F) ln([K]2/[K]1); x1000 converts V to mV
# ----------------------------------------------------------------------
NERNST = R_gas * T / F * 1000.0     # = 26.71 mV (RT/F natural-log slope, 37 C)

# ----------------------------------------------------------------------
# class A · free-water KCl diffusion coefficient
#   original measurement: D_KCl = 1.9e-5 cm2/s (Sykova & Nicholson 2008, Physiol Rev
#   88:1277–1340, PMID 18923183)
# ----------------------------------------------------------------------
D_free = 1.9e-9            # m²/s(= 1.9e-5 cm²/s)

# ----------------------------------------------------------------------
# class A · ECS tortuosity
#   original measurement: lambda = 1.6 (brain ECS; Nicholson & Sykova 1998, Trends Neurosci
#   21:207–215, PMID 9610885)
# ----------------------------------------------------------------------
lam_T  = 1.6

# ----------------------------------------------------------------------
# class B · effective diffusion coefficient (derived, D_eff = D_free / lambda^2)
# ----------------------------------------------------------------------
D_eff  = D_free / lam_T**2     # = 7.42e-10 m²/s = 742 µm²/s

# ----------------------------------------------------------------------
# class C · ECS volume fraction (local porosity at the source-b read-out point): conservative lower bound 0.30
#   physics: alpha is the diffusible fluid fraction at the read-out point 0.4-2 um outside the arteriole (inside the perivascular cuff),
#   not the porosity of the tissue as a whole. u_b is proportional to 1/alpha, so a smaller alpha gives a larger u_b.
#   three lines of geometric evidence (local full texts, see 02 §6):
#     (i) Negrini 2001, PMID 11704543 (rabbit lung): the perivascular interstitial cuff around ~30 um arterioles is on average
#        25.1+/-7.1 um thick (about 1.7x the vessel radius), so the read-out point lies in an open cuff, not in stacked brain parenchyma.
#     (ii) Hahn 2025, PMID 41085930 (skin): interstitial volume is 50% of skin mass (muscle only 10%),
#        so the skin interstitium is open and the brain ECS alpha=0.2-0.24 is a poor analogy.
#     (iii) Benias 2018, PMID 29588511 (human, dermis plus vessel adventitia): the adventitia is not a dense collagen wall
#        but a fluid-filled interstitial space (collagen bundles lined by cells on one side and exposed to fluid on the other), so the local alpha tends above 0.3.
#   conclusion: all three papers give structural geometry only and none gives a dimensionless porosity, so the true alpha is above 0.30 with no direct measurement;
#   0.30 is taken as the conservative lower bound (the upper end of brain ECS): alpha up gives u_b down, so a lower bound overestimates source b,
#   and the conclusion is robust if u_b(alpha=0.30) is still below 6.8 mM. Sensitivity is handled in the sub-modules.
# ----------------------------------------------------------------------
ALPHA  = 0.30

# ----------------------------------------------------------------------
# class C · first-order clearance rate constant (placeholder: main value 0.01 /s, range [0.003, 0.04] /s)
#   anchors: in vivo muscle recovery tau ~270-360 s (Nielsen 2003, PMID 14634198) gives k ~0.003-0.004 /s;
#         muscle-pump net clearance slope dR/d[K+] = Vmax Km/([K+]+Km)^2 = 0.09x3.8/7.7^2 ~ 0.006 /s
#         (Lo 2004, PMID 15277205); spinal cord normal 4.6e-3 /s (Sykova 1994, PMID 8113325).
#   upper reference: K+ decay after electrical stimulation in isolated SCG, tau ~25 s gives k = 0.04 /s
#         (Förstl et al. 1982, Neuroscience 7:3221–3229, PMID 7162635).
#   the headline predictions (silence / independent charging / speed) are robust to k, see memo_k_clearance_muscle.md.
# ----------------------------------------------------------------------
K_CLEAR = 0.01               # /s (main value; range 0.003-0.04)

# ----------------------------------------------------------------------
# class A · resting extracellular K+
#   interstitial resting [K+]o = 3.5-5 mM (Bennet 2021 [c321] Clin Transl Med 11:e461, the human interstitial fluid
#   ISF K+ range; the midpoint 4.0 mM is taken). Corroboration: MacLean 2000 PMID 10712273.
# ----------------------------------------------------------------------
K_REST  = 4.0                # mM

# ----------------------------------------------------------------------
# class A · specific membrane capacitance
#   standard physiology: C_m = 1 uF/cm2 (textbook value, no single PMID)
# ----------------------------------------------------------------------
C_M     = 1e-2               # F/m²(= 1 µF/cm²)
