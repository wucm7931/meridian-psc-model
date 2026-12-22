# -*- coding: utf-8 -*-
"""
Potassium source b: full reaction-diffusion field recomputed -- closing the three-tier staircase loop
============================================================

Goal (after the user's correction of 2026-08-21): close the loop on the full field of **potassium source b** (K+ efflux from the BKCa-mediated relaxed state of vascular smooth muscle) for the "three-tier staircase" (ending integrator + clearance + density), answering:
"Does density x recruitment cross the threshold (u_th = 6.8 mM, the full threshold)?"

The old assumption that has been overturned (and that this script corrects head-on):
  the old "source b = 8.6 uM" came from the capacitive lower bound C dV/F, i.e. 0.26 pmol/cm2, the net charge of one 25 mV hyperpolarisation.
  That is a **conceptual error**: the K+ efflux is a **sustained cyclical current** (each STOC must keep offsetting the inward leak), not a single displacement. One STOC moves ~5.6 pmol/cm2, ~22x the capacitive lower bound.

The physical chain (anchored to the literature, see each section): Ca2+ sparks -> BKCa -> STOC (250 pA x 100 ms x ~1 Hz)
  -> K+ efflux -> hyperpolarisation -> relaxation. This is **the relaxation mechanism itself, the tonic main source** (not NA-driven).

Unit rules: 1 mol/m3 = 1 mM (as in common.py). Hence
  · uM = value x 1e3; · pmol/cm2 = mol/m2 x 1e8; · uA/cm2 = (mol/m2/s F) x 100.

Geometry: the artery is a cylinder of finite radius (r0 ~ 12.5 um), solved with the reaction-diffusion solution for a cylindrical source with first-order clearance k:
  u(r) = (J lambda/(D_eff alpha)) K0(r/lambda) / K1(r0/lambda)   (r >= r0, lambda = sqrt(D/k))
  Note: for r >= r0 this approaches the line-source K0 solution when r0/lambda << 1 (K1(x) ~ 1/x),
  so the claim that "the line source overestimates by 1000x" does not hold; the real errors of the old code were (i) using C dV instead of the BKCa
  cyclical flux (22x, once S_CELL was changed to 4600 um2), and (ii) not admitting the geometric convention for alpha (a 1 um gap versus the cylindrical lambda field).

Preview of the conclusions (details at the end):
  · source b is the main source: its flux per unit membrane area is 22x/s the capacitive lower bound and ~5.6x that of source a, the varicosity.
  · but the concentration is set by the steady balance of flux against clearance: the STOC peak in ordinary skin (uniform cylindrical convention) is ~99 uM,
    time-averaged ~10 uM; at 1.5x along the meridian (3.0x at acupoints) -> STOC peak ~0.15 mM (~0.30 mM at acupoints),
    time-averaged ~15 uM (all below the 6.8 mM full threshold).
  · in the transient point-source convention (STOC localised, independent of S) the near-cluster peak is 0.9 mM (1 um) to 2.2 mM (0.4 um),
    the physically preferable one (a local point source rather than a uniform whole cell); but all four conventions fall below the 6.8 mM full threshold.
    The shortfall is narrowed from the old ~125x to ~45x (uniform convention at 1.5x along the meridian).

Run: python source_b_full_field.py
"""

import numpy as np
import sys
from scipy.special import k0, k1

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

print("=" * 86)
print("Potassium source b: full reaction-diffusion field recomputed (cylindrical source, BKCa cyclical flux, density, integrator)")
print("=" * 86)

# ============================================================================
# 0. physical constants and tissue parameters (each traced to the literature)
# ============================================================================
F       = 96485.0        # Faraday constant [C/mol]
R_gas   = 8.314          # gas constant [J/(mol K)]
T       = 310.0          # 37°C [K]
NERNST  = R_gas * T / F * 1000.0   # 26.71 mV (RT/F, natural log)

D_free  = 1.9e-9         # m2/s, free-water D_KCl (= 1.9e-5 cm2/s; Sykova & Nicholson 2008, PMID 18923183)
lam_T   = 1.6            # tortuosity (Nicholson & Sykova 1998, PMID 9610885 [c99])
D_eff   = D_free / lam_T**2   # = 7.42e-10 m2/s = 742 um2/s effective diffusion
ALPHA   = 0.30           # ECS volume fraction (0.30 in nearfield_l2; 0.2 from Nicholson is the conservative lower bound)
K_CLEAR = 0.01           # /s first-order clearance (muscle anchors Nielsen 2003/Lo 2004/Sykova 1994, range 0.003-0.04; Forstl 1982 SCG 0.04 at the upper end)
LAMBDA  = np.sqrt(D_eff / K_CLEAR)   # clearance length [m] ~2.72e-4 m = 272 um

# sensory-ending threshold (Vasylyev & Waxman 2012 as the class A transduction-layer reference; Bostock 2003 [c135])
TAU_M   = 110e-3         # s, membrane integrator time constant tau_m = 110 ms (Bostock 2003 [c135])
K_REST  = 4.0            # mM, resting [K+]o (midpoint of the 3.5-5 mM interstitial fluid range [c321])
DK_FULL = round(10.8 - K_REST, 1)  # threshold d[K+]o [mM] = 6.8 (the single threshold, the empirical anchor of Tkachenko 2023)
DV_TH   = NERNST * np.log((K_REST + DK_FULL) / K_REST)  # 26.5 mV threshold voltage (derived from the empirical u_th)

print("\n[0] tissue parameters")
print(f"    D_eff={D_eff*1e12:.0f} µm²/s(D_free/λ_T²,λ_T={lam_T});α={ALPHA};"
      f"k={K_CLEAR}/s -> clearance length lambda=sqrt(D/k)={LAMBDA*1e6:.0f} um")
print(f"    ending: threshold {DV_TH:.1f} mV (d[K+]o ~{DK_FULL:.1f} mM)")

# ============================================================================
# 1. source b flux (BKCa cyclical current, not the C dV capacitive lower bound) -- the core correction of this script
# ============================================================================
# STOC (Benham & Bolton 1986, PMID 2442353): amplitude ~250 pA, duration ~100 ms,
#   75-100 BKCa channels; frequency 0.5-1 Hz/cell (Jaggar 2000). The K+ efflux is **cyclical**
#  (each STOC offsets the inward leak), not a single displacement.
I_STOC      = 250e-12     # A = 250 pA(Benham & Bolton 1986,V_m≈−40 mV)
T_STOC      = 100e-3      # s = 100 ms
F_STOC      = 1.0         # Hz, baseline frequency (Jaggar 2000, Table 1, unstimulated 0.5-1/s)
S_CELL      = 4600e-12    # m2 = 4600 um2, surface area of a single smooth muscle cell (Smirnov & Aaronson 1992, PMID 1284312,
#   human mesenteric artery VSMC: whole-cell capacitance ~46 pF -> 46e-12 F / 1e-2 F/m2 = 4600 um2; normally distributed and
#   constant over vessels of 0.4-3.6 mm). The old 1131 um2 was an unsourced geometric lower bound that underestimated the measurement ~4x, inflating the flux ~4x.
#   cross-species robustness range (not used in the main value): McGahon 2006 (PMID 17040965, rat retinal arteriole), capacitance 13.1 pF -> 1310 /
#   confocal ellipsoid -> 1220 um2; O'Dwyer 2020 (PMID 32015129, mouse mesentery), 192,000 CaV1.2 channels / 80 per um2 -> ~2400 um2.
J_STOC_MOL  = I_STOC * T_STOC / (F * S_CELL)   # K+ efflux per STOC [mol/m2] = 5.6 pmol/cm2
J_AVG_MOL   = J_STOC_MOL * F_STOC              # time-averaged flux [mol/m2/s] = 5.6 pmol/cm2/s
J_STOC_flux = I_STOC / (F * S_CELL)            # instantaneous flux during a STOC [mol/m2/s] = 56 pmol/cm2/s
# C dV capacitive lower bound (the old value, for comparison):
CM          = 1e-2        # F/m2 = 1 uF/cm2 specific membrane capacitance
DV_HYP      = 25e-3       # V = 25 mV, amplitude of the relaxation hyperpolarisation
Q_CAP_MOL   = CM * DV_HYP / F                 # = 2.59e-9 mol/m² = 0.259 pmol/cm²
RATIO_STOC  = J_STOC_MOL / Q_CAP_MOL          # ~22x (one STOC versus the capacitive lower bound)
RATIO_AVG   = J_AVG_MOL / Q_CAP_MOL           # ~22x/s (time average versus the capacitive lower bound)

print("\n[1] source b flux (BKCa cyclical current, not the C dV capacitive lower bound)")
print(f"    STOC:{I_STOC*1e12:.0f} pA × {T_STOC*1e3:.0f} ms × {F_STOC} Hz = "
      f"{I_STOC*T_STOC*1e12:.0f} pC/STOC")
print(f"    K+ efflux per STOC = {J_STOC_MOL*1e8:.1f} pmol/cm2"
      f"(that is {RATIO_STOC:.0f}x the capacitive lower bound of {Q_CAP_MOL*1e8:.2f} pmol/cm2)")
print(f"    time-averaged flux = {J_AVG_MOL*1e8:.1f} pmol/cm2/s = {J_AVG_MOL*F*100:.1f} uA/cm2"
      f"(and {RATIO_AVG:.0f}x per second the capacitive lower bound)")

# ============================================================================
# 2. steady state of the cylindrical-source reaction-diffusion problem (finite radius r0, including alpha)
# ============================================================================
R_VESSEL = 12.5e-6       # m, terminal arteriolar radius (d = 25 um; range 10-25 um)

def cyl_u(r, J, alpha=ALPHA):
    """Steady state of a cylindrical source [mol/m3 = mM]: u(r) = (J lambda/(D alpha)) K0(r/lambda)/K1(r0/lambda), r >= r0."""
    pref = J * LAMBDA / (D_eff * alpha)
    return pref * k0(r / LAMBDA) / k1(R_VESSEL / LAMBDA)

print("\n[2] steady state of the cylindrical source (artery r0 = %.1f um; r0/lambda = %.4f << 1)"
      % (R_VESSEL * 1e6, R_VESSEL / LAMBDA))
u_tonic_r0 = cyl_u(R_VESSEL, J_AVG_MOL)          # time-averaged steady-state surface concentration
u_stoc_r0  = cyl_u(R_VESSEL, J_STOC_flux)        # quasi-steady surface concentration during a STOC
print(f"    time-averaged flux J_avg={J_AVG_MOL*1e8:.1f} pmol/cm2/s -> steady surface value "
      f"u(r₀)={u_tonic_r0*1e3:.1f} µM")
print(f"    flux during a STOC J_stoc={J_STOC_flux*1e8:.0f} pmol/cm2/s -> quasi-steady surface value "
      f"u(r₀)={u_stoc_r0*1e3:.0f} µM")
print(f"    (note: the old '8.6 uM' was one C dV displacement; the present solution is the steady balance of a 22x flux against clearance.)")

# ============================================================================
# 3. the sensory read-out point (adventitia, r_s = r0 + 0.4-2 um) and the radial decay
# ============================================================================
# read-out distance (anchored to measurements on 2026-08-22, Luff 2000 [c167] PMID 10602088): the K+ of source b comes
#   from the **VSMC surface**, and the sensory ending is an **SP+ sensory C-fibre varicosity** at **0.4-2 um** from the VSMC
#   (in most cases; SP- sympathetic varicosities lie closer, <1 um; SP+ endings form no junction with the SMC, so diffusion is at the um scale, not across an nm cleft).
#   -- **not the 20-150 nm sympathetic varicosity to sensory ending cleft of source a [c49]** (a nerve-nerve apposition).
#   the read-out point is scanned over 0.4/1/2 um, with the representative value 1 um (the midpoint of the measured range).
print("\n[3] concentration at the ending's read-out point (adventitia, 0.4-2 um, Luff 2000 [c167])")
for dgap_um in [0.4, 1.0, 2.0]:
    r_s = R_VESSEL + dgap_um * 1e-6
    u_t = cyl_u(r_s, J_AVG_MOL)
    u_p = cyl_u(r_s, J_STOC_flux)
    print(f"    at {dgap_um:.1f} um from the SMC surface: time-averaged {u_t*1e3:.1f} uM | "
          f"STOC peak {u_p*1e3:.0f} uM")

# ============================================================================
# 3.5 the transient (STOC, 100 ms) peak: the cylindrical steady state is the lower bound and the transient near-cluster value the upper bound
# ============================================================================
# the cylindrical steady solution assumes the flux persists for ~lambda^2/D ~100 s; but a STOC lasts only 100 ms, during which K+ diffuses
#   sqrt(D t) ~ sqrt(7.4e-10 x 0.1) ~8.6 um, far short of lambda = 272 um, so the transient peak exceeds the steady value.
# transient point source (submicrometre STOC-cluster oases of 0.2-0.75 um2, radius 250-490 nm, ZhuGe 2002 PMID 12084772; near-cluster approximation): a continuous point source switched on for 100 ms
#   u(r,t) = Q̇/(α·4π·D·r)·erfc(r/√(4Dt)),Q̇ = I_STOC/F = 2.59e-15 mol/s.
#   (no clearance term k't: 100 ms << 1/k = 100 s, so k't = 1e-3 and the correction is below 0.05%, see Nicholson Eq 10.2)
print("\n[3.5] transient (STOC, 100 ms) peak: cylindrical steady state (lower bound) vs transient point source (near-cluster upper bound)")
from scipy.special import erfc
Q_dot = I_STOC / F                                # mol/s, release rate of the point source
for dgap_um in [0.4, 1.0, 2.0]:
    rr = dgap_um * 1e-6                           # m, distance from the STOC cluster
    arg = rr / np.sqrt(4.0 * D_eff * T_STOC)
    u_trans = Q_dot / (ALPHA * 4.0 * np.pi * D_eff * rr) * erfc(arg)
    u_cyl   = cyl_u(R_VESSEL + rr, J_STOC_flux)   # cylindrical steady-state comparison
    print(f"    at {dgap_um:.1f} um from the STOC cluster: transient point source {u_trans*1e3:.0f} uM"
          f"(cylindrical steady-state lower bound {u_cyl*1e3:.0f} uM)")
print("    -> the true STOC peak lies between the two: ~0.10 mM (uniform cylindrical steady state, lower bound, 1 um read-out point) to")
print("      ~0.9 mM (1 um) / ~2.2 mM (0.4 um), the near-cluster transient upper bound; a STOC is a localised source (point-source convention,")
print("      independent of S), so the near-cluster true value is closer to the transient upper bound (~0.9-2.2 mM at 0.4-1 um); the time average is ~10 uM.")

# ============================================================================
# 4. density scaling (1.5x along the meridian, 3.0x at acupoints) plus the integrator (tau_m = 110 ms)
# ============================================================================
# density (revised 2026-08-23; the old 4.8x is dropped):
#   the old 4.8x was the PCV occurrence rate at acupoints 87.5% versus 18.1% off them (Alvarez-Prats 2019, PMID 31015854),
#   but occurrence rate is not density (under a Poisson model a 4.8x rate ratio ~10x density ratio, under clustering less than 4.8, direction unknown),
#   and only acupoints were compared with points 4 cm away, not the segments between them. It is therefore split into two coefficients:
#   · 1.5x along the meridian = the average along the line (acupoints 3.0 x an acupoint share along the meridian of ~0.15-0.33 plus ~1.0 between acupoints)
#   · 3.0x at acupoints = the local microvessel density at acupoints (a conservative placeholder; Liu 2014/Hsiu 2007 report only "significantly higher" without a factor;
#     no difference among CV3/4/5/7 on the Ren meridian, PMC8099720, so no extra amplification along the segment)
#   the steady tissue-averaged [K+] is proportional to source density (source rate per volume) x 1/k, so a density factor multiplies [K+] directly.
#   PSC conducts along the meridian, so the main value uses 1.5x; 3.0x at acupoints is the local upper limit at the needle site (printed for comparison only).
# recruitment: recruitment is a varicosity firing event (source a) and does not multiply source b (the vessel) directly; the analogue of recruitment for source b is
#   a cAMP/cGMP-driven rise in spark frequency, but there is no strong NO or beta drive at rest during needling or qigong, so conservatively it is not applied.
DENSITY     = 1.5     # meridian coefficient (main value, PSC conducting along the meridian)
DENS_POINT  = 3.0     # acupoint coefficient (local upper limit at the needle site, printed for comparison only)

def integrator(dK_mM):
    """Membrane integrator: a 100 ms rectangular K+ pulse of amplitude dK -> peak depolarisation dV_peak.
    dV_peak = Nernst(dK) x (1 - exp(-T_STOC/tau_m)), with T_STOC=100 ms and tau_m=110 ms."""
    dV_raw = NERNST * np.log((K_REST + dK_mM) / K_REST)
    return dV_raw * (1.0 - np.exp(-T_STOC / TAU_M))

print("\n[4] density (1.5x along the meridian, 3.0x at acupoints) + ending integrator (STOC 100 ms vs tau_m 110 ms -> 60% integration)")
r_s = R_VESSEL + 1.0e-6           # take the 1 um representative read-out point (the midpoint of the 0.4-2 um range measured by Luff 2000 [c167])
u_stoc_r3  = cyl_u(r_s, J_STOC_flux)
u_tonic_r3 = cyl_u(r_s, J_AVG_MOL)
u_stoc_d   = u_stoc_r3 * DENSITY
u_tonic_d  = u_tonic_r3 * DENSITY
u_stoc_p   = u_stoc_r3 * DENS_POINT
dV_stoc_0  = integrator(u_stoc_r3)      # u is already in mM (mol/m3 = mM)
dV_stoc_d  = integrator(u_stoc_d)
dV_stoc_p  = integrator(u_stoc_p)
print(f"    ordinary skin: STOC peak {u_stoc_r3*1e3:.0f} uM -> {dV_stoc_0:.2f} mV after integration")
print(f"              time-averaged {u_tonic_r3*1e3:.1f} uM")
print(f"    meridian 1.5x: STOC peak {u_stoc_d*1e3:.0f} uM ({u_stoc_d:.2f} mM)"
      f"-> {dV_stoc_d:.2f} mV after integration")
print(f"              time-averaged {u_tonic_d*1e3:.0f} uM")
print(f"    acupoints 3.0x: STOC peak {u_stoc_p*1e3:.0f} uM ({u_stoc_p:.2f} mM)"
      f"-> {dV_stoc_p:.2f} mV after integration (the local upper limit at the needle site, not the main value for conduction along the meridian)")
print(f"    threshold: d[K+]o must reach {DK_FULL:.1f} mM ({DV_TH:.1f} mV)")

# ============================================================================
# 5. closing the three-tier staircase loop (the quantitative boundaries of silence / dam break / resonance)
# ============================================================================
print("\n[5] three-tier staircase closed (source b view)")
print("    +- silence (the healthy default): source b flux plus density, with the STOC peak below threshold and still sub-threshold overall")
print(f"    |  ordinary: STOC peak {u_stoc_r3*1e3:.0f} uM (integrated {dV_stoc_0:.2f} mV)")
print(f"    |  meridian: STOC peak {u_stoc_d*1e3:.0f} uM ~ {u_stoc_d:.2f} mM"
      f"(integrated {dV_stoc_d:.1f} mV)")
print(f"    |  -> the meridian STOC peak of {u_stoc_d:.2f} mM is below the full threshold of {DK_FULL:.1f} mM")
print("    |- dam break (pathological damage / high-impedance store): clearance shuts down, k falls ~1000x -> lambda rises -> the steady state rises ~1000x")
print("    |  -> the time average crosses the threshold too (a sustained plateau, not a 10% duty-cycle pulse)")
print("    +- resonance (trained or recruited store): higher spark frequency (cAMP/cGMP) plus whole-cell synchrony -> duty cycle from 10% to ~100%")
print("       -> the STOC peak becomes a sustained plateau")
duty_base = F_STOC * T_STOC
print(f"    time average = peak x duty cycle ({duty_base:.2f}): {u_stoc_r3*1e3*duty_base:.0f} uM ordinarily,"
      f"{u_stoc_d*1e3*duty_base:.0f} uM along the meridian; as the duty cycle tends to 1 it equals the peak itself")

# ============================================================================
# 6. parameter sensitivity (an honest boundary)
# ============================================================================
print("\n[6] sensitivity (STOC amplitude +/-; alpha 0.2/0.3; frequency 0.5/1/2 Hz)")
print(f"    {'STOC amp(pA)':>13} {'alpha':>6} {'meridian peak(uM)':>18} {'integrated(mV)':>15} {'time avg(uM)':>13}")
for I_s in [125.0, 250.0, 500.0]:
    for alpha in [0.2, 0.3]:
        for f_s in [0.5, 1.0, 2.0]:
            J_st = (I_s * 1e-12) / (F * S_CELL)
            u_p = cyl_u(r_s, J_st, alpha) * DENSITY
            u_avg = u_p * (f_s * T_STOC)
            dV = integrator(u_p)
            print(f"    {I_s:9.0f} {alpha:4.1f} {u_p*1e3:14.0f} {dV:8.2f} {u_avg*1e3:12.0f}")
print("    (frequency changes only the time average and the duty cycle, not the STOC peak; alpha=0.2 gives a 1.5x higher concentration than 0.3)")

# ============================================================================
# 7. side by side with source a (the varicosity): which is the main source
# ============================================================================
print("\n[7] source a (varicosity) vs source b (vascular BKCa): which is the main source")
# source a: per-AP K+ efflux from a varicosity Q_B (Keynes & Ritchie 1965, ~1 pmol/cm2/AP x varicosity area).
Q_B = 5.4e-20           # mol/AP, K+ efflux per varicosity (1.0 pmol/cm2 x 5.4 um2)
F_B = 1.0               # Hz, baseline varicosity firing
J_a_avg = Q_B * F_B / (5.4e-12)   # mol/m2/s (varicosity surface area 5.4 um2)
print(f"    time-averaged flux of source a, the varicosity = {J_a_avg*1e8:.2f} pmol/cm2/s")
print(f"    time-averaged flux of source b, the vessel = {J_AVG_MOL*1e8:.1f} pmol/cm2/s")
print(f"    -> source b / source a = {J_AVG_MOL/J_a_avg:.0f}x per unit membrane area; source b is the main source")
print(f"    WARNING: geometry: source a sits across a 20-150 nm apposition cleft (near field proportional to 1/r), while source b is 0.4-2 um away in the adventitia"
      f"(measured, Luff 2000 [c167]) --")
print(f"       so source b has the larger flux but the greater distance and source a the smaller flux but the shorter distance; their contributions to the ending concentration must be computed separately.")

# ============================================================================
# 8. overall conclusions (quoting the computed values)
# ============================================================================
gap_stoc = DK_FULL / u_stoc_d          # factor by which the meridian STOC peak falls short of the full firing threshold
gap_cons = DK_FULL / u_tonic_d         # factor by which the meridian time average falls short of the full firing threshold
print("\n" + "=" * 86)
print("Overall conclusion")
print("=" * 86)
print(f"""
  (1) Conceptual correction (overturning the old 8.6 uM):
     the old "source b = 8.6 uM" came from C dV/F = 0.26 pmol/cm2, the net charge of one 25 mV hyperpolarisation.
     That is the wrong convention: the K+ efflux is a **sustained cyclical current** (each STOC offsets the inward leak).
     One STOC moves {J_STOC_MOL*1e8:.0f} pmol/cm2, about {RATIO_STOC:.0f}x the capacitive lower bound;
     the time-averaged flux of {J_AVG_MOL*1e8:.0f} pmol/cm2/s is about {RATIO_AVG:.0f}x the capacitive lower bound per second.

  (2) But "22x the flux" is not "22x the concentration": the concentration is set by the steady balance of flux against clearance:
     · time-averaged steady state (cylindrical source, alpha=0.3): u(r0) ~ {u_tonic_r0*1e3:.0f} uM
     · quasi-steady state during a STOC (10x the flux): u(r0) ~ {u_stoc_r0*1e3:.0f} uM
     · that is, the source b concentration is ~{u_tonic_r0*1e3/8.6:.0f}x (time average) to ~{u_stoc_r0*1e3/8.6:.0f}x (STOC peak)
       the old 8.6 uM: a 22x flux raises the concentration only ~{u_stoc_r0*1e3/8.6:.0f}x,
       because clearance pulls the steady state back into the uM to sub-mM range.

  (3) Three-tier staircase closed (source b view):
     · ordinary skin: STOC peak {u_stoc_r3*1e3:.0f} uM, time-averaged {u_tonic_r3*1e3:.0f} uM
       -> ending integration {dV_stoc_0:.2f} mV, ~{DK_FULL/(u_stoc_r3):.0f}x short of the full threshold: silence.
     · meridian density 1.5x (acupoints 3.0x): STOC peak {u_stoc_d*1e3:.0f} uM ~ {u_stoc_d:.2f} mM (below the {DK_FULL:.1f} mM full threshold)
       -> ending integration {dV_stoc_d:.1f} mV; time-averaged {u_tonic_d*1e3:.0f} uM (still {gap_cons:.0f}x below the full threshold).
     · conclusion: density narrows the ordinary-to-threshold shortfall from the old ~125x to ~{gap_stoc:.0f}x.
       The STOC peak is already **below the {DK_FULL:.1f} mM full threshold**; the time average is still ~1 order lower.

  (4) The correct role of source b (a re-positioning):
     · source b is the **main source** (its flux per unit membrane area is {J_AVG_MOL/J_a_avg:.0f}x that of source a),
       but geometrically it lies far from the ending (0.4-2 um into the adventitia) whereas source a is close (cleft under 150 nm).
     · what source b does is **lift the silent baseline from uM into the sub-threshold range** (a meridian STOC peak of {u_stoc_d:.2f} mM in the uniform convention),
       so that a store event (dam break or resonance) needs only a further ~{gap_stoc:.0f}x (instead of 125x) to reach a sustained plateau.
     · crossing the threshold (a sustained mM plateau) still requires a store event: a dam break (clearance shutdown, k down ~1000x -> even the time average crosses)
       or resonance (higher spark frequency and synchrony -> duty cycle from 10% to 100% -> the STOC peak becomes a sustained plateau).
     · this division of labour -- source b charges sub-threshold, the store closes the gate -- is fully consistent with the silence / dam break / resonance staircase.

  (5) Honest boundaries:
     · a STOC amplitude of 250 pA (Benham & Bolton at -40 mV) is driven less at a relaxed V_m of ~-55 mV,
       so the real flux may be ~2-5x lower (section [6]); with alpha=0.2 the concentration is 1.5x higher.
     · recruitment (~2x) is a varicosity firing event of source a and does not multiply source b directly; treating "higher spark frequency" as recruitment
       affects the time average and the duty cycle (moving towards resonance) without changing the STOC peak.
     · robustness: whatever the STOC amplitude or alpha, source b plus density lands on the sub-threshold mM edge
       without crossing a sustained threshold, so the qualitative conclusions (source b as main source, sub-threshold charging, the store closing the gate) do not depend on the specific parameters.
          """)
