"""Feasibility scan for the PSC relay model (stdlib only).

Model (dimensionless):
    d(S) = g*S/(S+S0)
    m(S) = d/(d+d0)
    y(x) = (Lam*m(S) - 1)_+
    G(S) = y^n / (y^n + kap^n)
    Lam  = a*Pmax/u*      kap = K/u*

Bistability threshold: smallest Lam with max_S [G(S)-S] >= 0.
Analytic no-signal bound:  Lam > 1 + d0*(1+S0)/g   (max of Lam*m at S=1)

Run: python feasibility_scan.py
"""
import math

GAMMA_E = 0.5772156649015329


def K0(x, nt=4000, tmax=40.0):
    """Modified Bessel function of the second kind, order 0, via quadrature."""
    # K0(x) = int_0^inf exp(-x cosh t) dt ; Simpson on [0, tmax]
    h = tmax / nt
    s = 0.0
    for i in range(nt + 1):
        t = i * h
        f = math.exp(-x * math.cosh(t))
        w = 1 if i in (0, nt) else (4 if i % 2 else 2)
        s += w * f
    return s * h / 3.0


def G(S, Lam, kap, g=0.4, S0=0.1, d0=1.0, n=2):
    if S <= 0:
        return 0.0
    d = g * S / (S + S0)
    m = d / (d + d0)
    y = Lam * m - 1.0
    if y <= 0:
        return 0.0
    yn = y ** n
    return yn / (yn + kap ** n)


def max_gap(Lam, kap, g, S0, d0, n, N=20000):
    best = -1e9
    for i in range(1, N + 1):
        S = i / N
        v = G(S, Lam, kap, g, S0, d0, n) - S
        if v > best:
            best = v
    return best


def lam_star(kap, g, d0, S0=0.1, n=2, lo=1.0, hi=80.0, tol=1e-4):
    if max_gap(hi, kap, g, S0, d0, n) < 0:
        return float("nan")
    while hi - lo > tol:
        mid = 0.5 * (lo + hi)
        if max_gap(mid, kap, g, S0, d0, n) >= 0:
            hi = mid
        else:
            lo = mid
    return hi


def tangency(Lam, kap, g, S0, d0, n, N=40000):
    """Return (S_t, dG/dLam, d2G/dS2) at the tangency point."""
    Sbest, vbest = 0.0, -1e9
    for i in range(1, N + 1):
        S = i / N
        v = G(S, Lam, kap, g, S0, d0, n) - S
        if v > vbest:
            vbest, Sbest = v, S
    h = 1e-4
    dL = (G(Sbest, Lam + h, kap, g, S0, d0, n) - G(Sbest, Lam - h, kap, g, S0, d0, n)) / (2 * h)
    dS = 1e-3
    d2 = (G(Sbest + dS, Lam, kap, g, S0, d0, n) - 2 * G(Sbest, Lam, kap, g, S0, d0, n)
          + G(Sbest - dS, Lam, kap, g, S0, d0, n)) / dS ** 2
    return Sbest, dL, d2


def out(line=""):
    print(line)


if __name__ == "__main__":
    # Convention note: this demo block uses d0=1.0 so that the dependence of Lambda* on gamma/zeta is visible;
    # the main text (§5.3, Fig 7, Table 3) uses d0=0.5, which gives Lambda*=2.0755 (=14.1135/6.8).
    # The two d0 values must not be mixed: d0=1.0 gives Lambda*=2.952, d0=0.5 gives 2.0755.
    S0, n = 0.1, 2

    out("=" * 78)
    out("A. Bistability threshold Lam* vs reflex gain gamma  (zeta=0.29, d0=1.0 -- DEMO only)")
    out("=" * 78)
    out(f"{'gamma':>6} {'Lam*':>10} {'1+d0(1+S0)/g':>14} {'aPmax needed (mM) at u*=6.8':>30}")
    for g in [0.4, 0.6, 0.8, 0.85, 0.9, 1.0]:
        Ls = lam_star(0.29, g, 1.0, S0, n)
        bnd = 1 + 1.0 * (1 + S0) / g
        out(f"{g:>6.2f} {Ls:>10.3f} {bnd:>14.3f} {Ls*6.8:>30.2f}")

    out()
    out("=" * 78)
    out("B. Bistability threshold Lam* vs detection softness zeta  (gamma=0.9, d0=1.0)")
    out("=" * 78)
    out(f"{'zeta':>6} {'Lam*':>10} {'K=mM if u*=6.8':>16} {'K=mM if u*=0.4':>16}")
    for kap in [0.10, 0.20, 0.294, 0.50, 1.0, 2.0, 5.0]:
        Ls = lam_star(kap, 0.9, 1.0, S0, n)
        out(f"{kap:>6.3f} {Ls:>10.3f} {kap*6.8:>16.2f} {kap*0.4:>16.2f}")

    out()
    out("=" * 78)
    out("C. Delivery requirement a*Pmax at u*=6.8 mM  (Pmax ceiling 16 mM)")
    out("=" * 78)
    out(f"{'gamma':>6} {'d0=0.5':>10} {'d0=1.0':>10} {'d0=2.0':>10}")
    for g in [0.4, 0.6, 0.8, 0.9, 1.0]:
        row = []
        for d0 in [0.5, 1.0, 2.0]:
            Ls = lam_star(0.294, g, d0, S0, n)
            row.append(Ls * 6.8)
        out(f"{g:>6.2f} {row[0]:>10.2f} {row[1]:>10.2f} {row[2]:>10.2f}")

    out()
    out("=" * 78)
    out("D. Critical slowing prefactor C  (Lam ~ Lam*; N ~ C/sqrt(Lam*-Lam))")
    out("=" * 78)
    for g, kap in [(0.9, 0.294), (0.9, 0.5), (1.0, 0.294)]:
        Ls = lam_star(kap, g, 1.0, S0, n)
        St, dL, d2 = tangency(Ls, kap, g, S0, 1.0, n)
        if dL > 0 and d2 < 0:
            C = math.pi / math.sqrt(dL * abs(d2) / 2.0)
            out(f"  gamma={g}, zeta={kap}: Lam*={Ls:.3f}, S_t={St:.4f}, "
                f"dG/dLam={dL:.3f}, d2G/dS2={d2:.3f}, C={C:.2f}")

    out()
    out("=" * 78)
    out("E. Velocity mapping  c = L*sigma/u*, L=2 cm, u*=6.8 mM (perivascular units)")
    out("=" * 78)
    out(f"{'c (cm/s)':>10} {'sigma_fb (mM/s)':>18} {'tau_charge u*/sig (s)':>24} {'tau_topup (s)':>14}")
    for c in [0.84, 1.0, 1.65, 2.65, 15.9, 46.0]:
        sig = c * 6.8 / 2.0
        tau = 6.8 / sig if sig > 0 else float("inf")
        out(f"{c:>10.2f} {sig:>18.3f} {tau:>24.3f} {tau/2:>14.3f}")

    out()
    out("=" * 78)
    out("F. Forward sigma_fb = r_NA * eps_PKC * sigma_peak, sigma_peak = 9 mM/s")
    out("=" * 78)
    out(f"{'r_NA':>6} {'eps=0.44':>10} {'eps=0.70':>10}")
    for r in [0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]:
        out(f"{r:>6.2f} {r*0.44*9:>10.2f} {r*0.70*9:>10.2f}")

    out()
    out("=" * 78)
    out("G. Radial dilution eta_near = K0(R0/lam)/K0(r/lam), R0=10 um, lam=272 um")
    out("=" * 78)
    lam = 272.0
    k0 = K0(10.0 / lam)
    out(f"  K0(R0/lam) = K0({10.0/lam:.4f}) = {k0:.4f}")
    out(f"{'r (um)':>8} {'r/lam':>8} {'K0':>10} {'eta':>8}")
    for r in [12.0, 20.0, 50.0, 102.0, 150.0, 200.0, 231.0, 300.0, 420.0, 510.0]:
        kk = K0(r / lam)
        out(f"{r:>8.0f} {r/lam:>8.3f} {kk:>10.5f} {k0/kk:>8.2f}")
    # implied sampling radius if wall = 16 mM and bulk = 3.08 mM
    target = 16.0 / 3.08
    lo, hi = 11.0, 2000.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if k0 / K0(mid / lam) < target:
            lo = mid
        else:
            hi = mid
    out(f"  ratio 16/3.08 = {target:.2f}  ->  r_bulk ~ {hi:.0f} um")
    out(f"  if r_bulk = 420 um, eta = {k0/K0(420.0/lam):.2f}")
    out(f"  if r_bulk = 200 um, eta = {k0/K0(200.0/lam):.2f}")
    out(f"  wall conc. implied by eta(200um): 3.08*{k0/K0(200.0/lam):.2f} = "
        f"{3.08*k0/K0(200.0/lam):.1f} mM")
    out()