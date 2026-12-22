"""2D relay lattice: does the recruited region stay one-meridian wide?

Model (per site, directed along +i, matching the 1D rule exactly when w = 0):
    S(i,j) <- Theta( Lam * [ m(S(i-1,j)) + w*( m(S(i,j-1)) + m(S(i,j+1)) ) ] - 1 )
with
    d(S) = g*S/(S+S0),  m(S) = d/(d+d0)
    Theta(y) = y^2/(y^2 + kap^2) for y > 0, else 0
    Lam = a*Pmax/u*,  kap = K/u*

So the lateral neighbours simply add to the same drive, weighted by the
inter-site decay w = exp(-Delta/lambda).  In 1D (w = 0) this IS the model
of the paper.

Output: recruitment extent, aspect ratio, and the critical lateral weight
w* above which the front spreads sideways.

Run: python lattice_2d.py
"""
import math

S0 = 0.1
G = 0.9               # working point gamma = 0.9 (feasibility_boundary.py set 4)
D0 = 0.5
ZETA = 0.294
LAM = 2.3529          # working point (a*Pmax/u* = 16/6.8)
N2 = 2

DX_CM = 1.9           # transverse segment spacing (mean), cm  [c201]
LAMBDA_CM = 0.0272    # lambda = 272 um


def m_of(S):
    if S <= 0:
        return 0.0
    d = G * S / (S + S0)
    return d / (d + D0)


def theta(y):
    if y <= 0:
        return 0.0
    yn = y ** N2
    return yn / (yn + ZETA ** N2)


def run_2d(n_cols=9, n_rows=41, seed_row=20, w=0.0, lam=LAM, iters=400):
    """Synchronous-within-step, directed along +i (row index). Returns grid.

    The needle site is pinned (it is the clamped source), and recruitment is
    propagated only downstream of it, so the driving site is never erased.
    """
    S = [[0.0] * n_cols for _ in range(n_rows)]
    S[seed_row][n_cols // 2] = 0.95          # needle site, fully excited
    for _ in range(iters):
        changed = False
        new = [[S[i][j] for j in range(n_cols)] for i in range(n_rows)]
        for i in range(seed_row, n_rows - 1):
            for j in range(n_cols):
                up = m_of(S[i][j])
                lat = 0.0
                if j > 0:
                    lat += m_of(S[i][j - 1])
                if j < n_cols - 1:
                    lat += m_of(S[i][j + 1])
                drive = up + w * lat
                v = theta(lam * drive - 1.0)
                if abs(v - new[i + 1][j]) > 1e-12:
                    new[i + 1][j] = v
                    changed = True
        S = new
        S[seed_row][n_cols // 2] = 0.95      # re-pin the source
        if not changed:
            break
    return S


def extent(S, thr=0.5):
    """Return (n_rows_recruited, max_cols_wide, rows) above threshold."""
    rows = []
    width = 0
    for i, row in enumerate(S):
        k = sum(1 for v in row if v > thr)
        if k:
            rows.append(i)
            width = max(width, k)
    if not rows:
        return 0, 0, []
    return max(rows) - min(rows) + 1, width, rows


def main():
    out = []
    P = out.append

    P("=" * 74)
    P("A. Lateral weight implied by anatomy")
    P("=" * 74)
    w_anat = math.exp(-DX_CM / LAMBDA_CM)
    P(f"  Delta = {DX_CM} cm (segment spacing), lambda = {LAMBDA_CM*1e4:.0f} um")
    P(f"  Delta/lambda = {DX_CM/LAMBDA_CM:.1f}")
    P(f"  w = exp(-{DX_CM/LAMBDA_CM:.1f}) = {w_anat:.3e}")
    P(f"  -> numerically zero (double precision underflow at exp(-745))")
    P("")

    P("=" * 74)
    P("B. Recruitment in the 2D lattice at the anatomical w")
    P("=" * 74)
    for lam in [2.10, 2.3529, 3.0, 5.0]:
        S = run_2d(w=w_anat, lam=lam)
        rows, width, rr = extent(S)
        P(f"  Lam={lam:6.4f}: rows recruited = {rows:3d}, width = {width} column(s)")
    P("")

    P("=" * 74)
    P("C. How strong must lateral coupling be to spread sideways?")
    P("   (Lam = 2.3529; w swept from 1e-30 upward)")
    P("=" * 74)
    P(f"{'w':>12} {'rows':>6} {'width':>6} {'aspect':>8}")
    for e in range(-30, 1):
        w = 10.0 ** e
        S = run_2d(w=w, lam=LAM)
        rows, width, _ = extent(S)
        asp = (rows / width) if width else float("nan")
        P(f"{w:>12.1e} {rows:>6d} {width:>6d} {asp:>8.1f}")
    P("")

    P("=" * 74)
    P("D. Finer sweep near the lateral-spread threshold")
    P("=" * 74)
    lo, hi = 1e-6, 1.0
    for _ in range(40):
        mid = math.sqrt(lo * hi)
        S = run_2d(w=mid, lam=LAM)
        _, width, _ = extent(S)
        if width > 1:
            hi = mid
        else:
            lo = mid
    P(f"  w* (width becomes 2) = {hi:.4e}")
    P(f"  ratio w*/w_anat = {hi/w_anat:.2e}")
    P("")

    P("=" * 74)
    P("E. Recruitment range along the meridian (w = 0, 1D chain, 121 sites,")
    P("   source pinned at site 60; range counted downstream until death)")
    P("=" * 74)
    for lam in [1.30, 1.40, 1.50, 1.55, 1.58, 1.60, 1.62, 1.70, 2.00, 2.3529]:
        S = run_2d(w=0.0, lam=lam, n_cols=1, n_rows=121, seed_row=60)
        run_len = 0
        for i in range(61, 121):
            if S[i][0] > 0.5:
                run_len = i - 60
            else:
                break
        P(f"  Lam={lam:6.4f}: range = {run_len:3d} sites "
          f"(= {run_len*1.0:5.1f} cm at L = 1 cm step)")
    P("")
    P("  note: propagation threshold is set by Lam*m(S_recruited) > 1,")
    P("        not by the bistability threshold Lam* = 2.0755.")
    P("")

    P("=" * 74)
    P("F. Propagation threshold Lam_prop (w = 0, 1D)")
    P("=" * 74)
    lo, hi = 2.00, 2.35
    for _ in range(30):
        mid = 0.5 * (lo + hi)
        S = run_2d(w=0.0, lam=mid, n_cols=1, n_rows=121, seed_row=60)
        if S[61][0] > 0.5:
            hi = mid
        else:
            lo = mid
    P(f"  Lam_prop = {hi:.4f}   (vs Lam* = 2.0755 from the bistability scan)")
    P("")

    P("=" * 74)
    P("G. What meridian spacing would lateral spread require?")
    P("=" * 74)
    P(f"  w* = {0.6894:.4f}  ->  Delta_max = -lambda*ln(w*) = "
      f"{-LAMBDA_CM*math.log(0.6894)*1e4:.1f} um = {-LAMBDA_CM*math.log(0.6894):.3f} cm")
    P(f"  actual spacing 2.5-4.5 cm = {2.5/LAMBDA_CM:.0f}-{4.5/LAMBDA_CM:.0f} lambda")
    P(f"  shortfall in spacing: {(2.5)/(-LAMBDA_CM*math.log(0.6894)):.0f}x to "
      f"{(4.5)/(-LAMBDA_CM*math.log(0.6894)):.0f}x too far apart")
    P("")
    return "\n".join(out)


if __name__ == "__main__":
    print(main())