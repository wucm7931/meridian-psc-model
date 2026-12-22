r"""fig_paper2.py -- Figures 2, 5, 6 and 8 of the main text

     Outputs (written to images/ next to this file):
  fig_dimreduce.png        two-dimensional lattice -> one-dimensional chain: why the lateral weight is numerically zero
  fig_volume_spectrum.png  the K+ rate spectrum of the five volume classes and the value used here
  fig_velocity.png         the saturating velocity law c=L/[t_round+du(1-rho)/sigma]
  fig_noncircular.png      the mass-conservation upper bound of 35 um vs the measured 0.4-2 um gap

     Every number agrees with the main text of paper2_02~05; the script reruns standalone.
     """
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import rcParams

rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "DejaVu Sans"]
rcParams["axes.unicode_minus"] = False
rcParams["figure.dpi"] = 300
rcParams["savefig.dpi"] = 300
rcParams["font.size"] = 9
rcParams["mathtext.fontset"] = "dejavusans"

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "images")
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- 1. dimensionality reduction
def lattice(w_lat, n=21, A=1.4513):
    """Threshold relay on a discrete lattice (point threshold = 1).

    A fired site delivers A*w_dir to each of its four neighbours; a site fires once the
    accumulated delivery reaches 1. A*w_long = 1.4513 makes the delivery in one meridian direction >= 1
    (station-by-station advance), while whether the lateral direction advances is decided by w_lat alone,
    the critical condition being w_lat > 1/A = 0.689.
    i = across the meridian (lateral), j = along the meridian (longitudinal).
    """
    w_long = 1.0                       # A*w_long = 1.4513 > 1: propagation along the meridian is guaranteed
    seed = (n // 2, n // 2)
    fired = set([seed])
    recv = np.zeros((n, n))
    frontier = [seed]
    while frontier:
        nxt = []
        for (i, j) in frontier:
            for di, dj, w in ((1, 0, w_lat), (-1, 0, w_lat),
                              (0, 1, w_long), (0, -1, w_long)):
                a, b = i + di, j + dj
                if 0 <= a < n and 0 <= b < n and (a, b) not in fired:
                    recv[a, b] += A * w
                    if recv[a, b] >= 1.0:
                        fired.add((a, b))
                        nxt.append((a, b))
        frontier = nxt
    u = 0.35 * recv
    for (i, j) in fired:
        u[i, j] = 1.0
    return u


def fig_dimreduce():
    fig, ax = plt.subplots(1, 3, figsize=(7.4, 2.6),
                           gridspec_kw={"width_ratios": [1, 1, 1.7]})

    for k, (w, title, note) in enumerate([
            (4.6e-31, r"anatomical value $w=4.6\times10^{-31}$", "recruited width 1 column"),
            (1.0, r"$w=1.0>w^{*}=0.689$", "whole sheet fired, 21 columns")]):
        u = lattice(w)
        ax[k].imshow(u.T, cmap="magma", vmin=0, vmax=1.6, origin="lower")
        ax[k].set_title(title, fontsize=8, pad=4)
        ax[k].set_xticks([0, 10, 20]); ax[k].set_yticks([0, 10, 20])
        ax[k].set_xlabel("across the meridian (cells)", fontsize=8)
        if k == 0:
            ax[k].set_ylabel("along the meridian (cells)", fontsize=8)
        ax[k].text(0.04, 0.94, note, transform=ax[k].transAxes, fontsize=7.5,
                   color="w", va="top",
                   bbox=dict(fc="k", ec="none", alpha=0.55, pad=1.5))

    # right: the w(Delta) curve with the two points marked
    lam = 272.0                      # um
    dx = np.logspace(1, 5, 400)      # um
    ax[2].loglog(dx, np.exp(-dx / lam), lw=1.4, color="#333")
    ax[2].axvspan(25000, 45000, color="gray", alpha=0.18, lw=0)
    ax[2].plot([101], [0.689], "o", ms=6, color="#c44e52")
    ax[2].plot([19000], [4.6e-31], "o", ms=6, color="#4c72b0")
    ax[2].annotate(r"$w^{*}=0.689$" + "\n" + r"$\Delta=101\ \mu$m", xy=(101, 0.689),
                   xytext=(11, 3e-13), fontsize=7.5, color="#c44e52",
                   arrowprops=dict(arrowstyle="->", color="#c44e52", lw=0.8))
    ax[2].annotate(r"$w=4.6\times10^{-31}$" + "\n" + r"$\Delta=1.9$ cm",
                   xy=(19000, 4.6e-31), xytext=(140, 4e-60), fontsize=7.5,
                   color="#4c72b0",
                   arrowprops=dict(arrowstyle="->", color="#4c72b0", lw=0.8))
    ax[2].text(30000, 1e-8, "measured meridian spacing\n2.5-4.5 cm", fontsize=7, color="#444",
               ha="center")
    ax[2].set_xlabel(r"lateral spacing $\Delta$ ($\mu$m)", fontsize=8)
    ax[2].set_ylabel(r"$w=e^{-\Delta/\lambda}$", fontsize=8)
    ax[2].set_title(r"$\lambda=272\ \mu$m; spreading requires $\Delta\leq 101\ \mu$m",
                    fontsize=8, pad=4)
    ax[2].set_xlim(10, 1e5); ax[2].set_ylim(1e-75, 3)
    ax[2].set_xticks([10, 100, 1e3, 1e4, 1e5])
    ax[2].set_xticklabels(["10", "100", "1e3", "1e4", "1e5"], fontsize=7.5)
    ax[2].set_yticks([1e-70, 1e-55, 1e-40, 1e-25, 1e-10, 1])
    ax[2].set_yticklabels(["1e-70", "1e-55", "1e-40", "1e-25", "1e-10", "1"],
                          fontsize=7.5)
    ax[2].grid(ls=":", lw=0.5, alpha=0.5)

    fig.tight_layout()
    p = os.path.join(OUT, "fig_dimreduce.png")
    fig.savefig(p, bbox_inches="tight"); plt.close(fig)
    print("wrote", p,
          "| width w_anat =", int((lattice(4.6e-31)[:, 10] > 0.99).sum()),
          "| width w_above =", int((lattice(1.0)[:, 10] > 0.99).sum()))


# ---------------------------------------------------- 2. the five-volume rate spectrum
def fig_volume_spectrum():
    rows = [
        ("whole muscle (microdialysis)", 0.020, 0.037),
        ("intramuscular extracellular (side-port microelectrode)", 0.22, 0.22),
        ("outside a single ending (amplitude +2, not a rate)", 2.0, 2.0),
        ("synaptic cleft (back-calculated)", 2.0, 7.0),
        ("T-tubule lumen (confined space)", 3.0, 10.0),
        ("central neuropil (ceiling)", 10.2, 10.2),
    ]
    fig, ax = plt.subplots(figsize=(6.4, 3.1))
    for i, (name, lo, hi) in enumerate(rows):
        y = len(rows) - 1 - i
        ax.plot([lo, hi], [y, y], lw=3.2, color="#4c72b0", solid_capstyle="round")
        ax.plot([lo, hi], [y, y], "|", ms=9, color="#2f4b7c")
    ax.axvline(2.9, color="#c44e52", ls="--", lw=1.2)
    ax.plot(2.9, -0.75, "o", color="#c44e52", ms=7)
    ax.annotate(r"this work $\sigma=2.9$", xy=(2.9, -0.75), xytext=(0.42, -1.35),
                fontsize=8, color="#c44e52",
                arrowprops=dict(arrowstyle="->", color="#c44e52", lw=0.9))
    ax.set_xscale("log")
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in rows][::-1], fontsize=8)
    ax.set_xlabel(r"$\mathrm{K}^{+}$ rate (mM/s or net increment in mM, each in its own original convention; log axis)")
    ax.set_xlim(0.012, 30)
    ax.set_xticks([0.02, 0.05, 0.1, 0.5, 1, 3, 10, 30])
    ax.set_xticklabels(["0.02", "0.05", "0.1", "0.5", "1", "3", "10", "30"], fontsize=8)
    ax.set_ylim(-1.8, len(rows) - 0.4)
    ax.grid(axis="x", ls=":", lw=0.6, alpha=0.6)
    ax.set_title("one efflux, five volumes, five rates", fontsize=9.5)
    fig.tight_layout()
    p = os.path.join(OUT, "fig_volume_spectrum.png")
    fig.savefig(p, bbox_inches="tight"); plt.close(fig)
    print("wrote", p)


# ---------------------------------------------------- 3. velocity (saturating form)
def fig_velocity():
    L = 0.02          # m
    du = 6.8          # mM
    sig = 2.9         # mM/s
    pts = [(0.006, 0.84), (0.217, 1.06), (0.499, 1.63),
           (0.505, 1.65), (0.968, 15.9)]

    def c_of_rho(rho, t_round):
        return 100 * L / (t_round + du * (1 - rho) / sig)   # cm/s

    rho = np.linspace(0, 0.99995, 4000)
    fig, ax = plt.subplots(figsize=(5.9, 3.5))

    for t_round, lab, c_, ls in [(0.0336, r"$t_{round}=33.6$ ms (fast corner)", "#c44e52", "-"),
                                 (0.0430, r"$t_{round}=43.0$ ms (midpoint)", "#4c72b0", "-"),
                                 (0.0574, r"$t_{round}=57.4$ ms (conservative corner)", "#55a868", "-")]:
        ax.plot(rho, c_of_rho(rho, t_round), ls, lw=1.4, color=c_, label=lab)
        ax.axhline(100 * L / t_round, ls=":", lw=0.7, color=c_, alpha=0.8)

    ax.axhspan(0.84, 1.65, color="gray", alpha=0.18)
    ax.axhspan(15.9, 46, color="orange", alpha=0.16)
    ax.text(0.03, 3.4, "unselected 80 subjects (0.84-1.65)", fontsize=7.5, color="#444")
    ax.text(0.03, 24, "sensitive 20 subjects ($15.9$-$46$)", fontsize=7.5, color="#8a5a00")

    ax.plot([p[0] for p in pts], [p[1] for p in pts], "o", ms=5.5,
            color="k", zorder=5, label="the five measured speeds (Table 4)")
    ax.set_xlabel(r"pre-charged fraction $\rho=u_b/u^{*}$")
    ax.set_ylabel("speed $c$ (cm/s)")
    ax.set_xlim(0, 1); ax.set_ylim(0, 72)
    ax.legend(fontsize=7, loc="upper left", framealpha=0.9)
    ax.set_title(r"$c=L/[t_{round}+\Delta u(1-\rho)/\sigma]$, saturating at $L/t_{round}$",
                 fontsize=9)
    ax.grid(ls=":", lw=0.5, alpha=0.5)
    fig.tight_layout()
    p = os.path.join(OUT, "fig_velocity.png")
    fig.savefig(p, bbox_inches="tight"); plt.close(fig)
    print("wrote", p)


# ---------------------------------------------------- 4. non-circular consistency
def fig_noncircular():
    fig, ax = plt.subplots(figsize=(6.2, 2.6))
    ax.set_xscale("log")
    # conservation upper bound
    ax.plot([0.4, 35], [1, 1], lw=9, color="#4c72b0", alpha=0.35,
            solid_capstyle="butt")
    ax.text(0.45, 1.16, r"conservation bound: the store only suffices to raise K+ to $\leq 35\ \mu$m", fontsize=8, color="#2f4b7c")
    ax.text(36, 0.97, r"$35\ \mu$m", fontsize=8, color="#2f4b7c", va="top")
    # measured gap
    ax.plot([0.4, 2.0], [0.6, 0.6], lw=9, color="#c44e52", alpha=0.85,
            solid_capstyle="butt")
    ax.text(0.45, 0.70, r"measured ending-to-VSMC gap $0.4$-$2\ \mu$m", fontsize=8, color="#c44e52")
    ax.text(2.2, 0.57, r"$2\ \mu$m", fontsize=8, color="#c44e52", va="top")
    # margin arrow
    ax.annotate("", xy=(35, 0.3), xytext=(2, 0.3),
                arrowprops=dict(arrowstyle="<->", color="gray", lw=1.0))
    ax.text(3.2, 0.22, r"margin $18$-$88\times$", fontsize=8, color="#444")
    ax.set_yticks([]); ax.set_ylim(0.05, 1.4)
    ax.set_xlabel(r"distance from the vessel wall ($\mu$m, log axis)")
    ax.set_xlim(0.2, 60)
    ax.grid(axis="x", ls=":", lw=0.6, alpha=0.6)
    ax.set_title("the upper bound from mass conservation is far wider than the measurement: non-circular consistency", fontsize=9.5)
    fig.tight_layout()
    p = os.path.join(OUT, "fig_noncircular.png")
    fig.savefig(p, bbox_inches="tight"); plt.close(fig)
    print("wrote", p)


if __name__ == "__main__":
    fig_dimreduce()
    fig_volume_spectrum()
    fig_velocity()
    fig_noncircular()







