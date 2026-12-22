import math
E=0.5772156649015329
def K0(z):
    if z<2:
        t=z*z/4.0; i0,term,k=1.0,1.0,0; H,s=0.0,0.0
        while True:
            k+=1; term*=t/(k*k); H+=1.0/k; s+=term*H
            if term<1e-17 or k>60: break
            i0+=term
        return -(math.log(z/2.0)+E)*i0+s
    return math.sqrt(math.pi/(2*z))*math.exp(-z)*(1-1/(8*z)+9/(128*z*z))
lam=272.4
for R0 in (10.0,11.9):
    out=[]
    for r in (200,231,420,510):
        out.append("%d:%.2f"%(r,K0(R0/lam)/K0(r/lam)))
    print(R0, " ".join(out))
# invert for r at eta=4.6
def r_for(eta,R0=11.9):
    lo,hi=R0,2000.0
    for _ in range(80):
        mid=0.5*(lo+hi)
        if K0(R0/lam)/K0(mid/lam) < eta: lo=mid
        else: hi=mid
    return 0.5*(lo+hi)
print("r(eta=4.6)=",r_for(4.6))
print("r(eta=4.58)=",r_for(14.1/3.08))
print("3.08*5.32=",3.08*K0(11.9/lam)/K0(200/lam))

# ---------------------------------------------------------------- Fig 4
# eta_near = K0(R0/lam)/K0(r_bulk/lam); the decay of this ratio with r is what the figure shows
if __name__ == "__main__":
    import os
    import numpy as np
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import rcParams

    rcParams["font.sans-serif"] = ["Arial", "DejaVu Sans"]
    rcParams["mathtext.fontset"] = "dejavusans"
    rcParams["savefig.dpi"] = 300

    R0, RB = 10.0, 420.0        # near-field read-out point 10 um, interstitial sampling radius 0.42 mm
    rr = np.logspace(np.log10(5.0), 3.0, 400)
    uu = np.array([K0(r / lam) for r in rr])          # radial profile of cylindrical diffusion (a.u.)
    eta = K0(R0 / lam) / K0(RB / lam)                 # ratio of the near field to the interstitium
    print("eta_near(10 um vs 420 um) = %.2f" % eta)

    fig, ax = plt.subplots(figsize=(6.4, 4.8))
    ax.semilogx(rr, uu, color="k", lw=2.4)
    ax.axvline(R0, color="b", ls=":", lw=1.8)
    ax.axvline(RB, color="g", ls="--", lw=1.6)
    ax.set_xlabel(r"radial distance $r$ ($\mu$m, log)")
    ax.set_ylabel(r"$\mathrm{K}^{+}$ concentration $u(r)$ (a.u.)")
    ax.set_title(r"$\eta_{near}=K_0(R_0/\lambda)/K_0(r_{bulk}/\lambda)\approx%g$"
                 % round(eta))
    ax.plot([], [], "b:", label=r"$R_0=10\ \mu$m (near field)")
    ax.plot([], [], "g--", label=r"$r_{bulk}\approx0.42$ mm (interstitium)")
    ax.legend(loc="upper right", fontsize=8, frameon=True)
    fig.tight_layout()
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "images")
    os.makedirs(out, exist_ok=True)
    p = os.path.join(out, "fig_eta_bessel.png")
    fig.savefig(p, bbox_inches="tight")
    print("wrote", p)
