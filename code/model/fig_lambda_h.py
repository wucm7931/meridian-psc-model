# -*- coding: utf-8 -*-
"""fig_lambda_h.py -- Chinese-manuscript version of Fig 7: the inverted U of Lambda(h) with the four-regime profile (600 dpi, writes to images/)

Same placeholder functions, parameters and layout as fig_lambda_h_en.py; the only difference is the output directory:
  - Lambda* takes the high-precision recomputed value 2.0755 (lam_star_hiprec.py gives 2.075519848);
  - leftovers from the old script are fixed: the legend once read "Lambda* ~ 1.99", LAM_STAR once took 2.08, and the output once pointed at the read-only
    ..\\v12_paper2\\images (a historical leftover). All three now agree: line, legend and main text are all 2.0755.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import rcParams

rcParams["font.family"] = "sans-serif"
rcParams["font.sans-serif"] = ["Arial", "Helvetica", "DejaVu Sans"]
rcParams["axes.unicode_minus"] = False
rcParams["figure.dpi"] = 600
rcParams["savefig.dpi"] = 600
rcParams["font.size"] = 8
rcParams["axes.labelsize"] = 8
rcParams["axes.titlesize"] = 8.5
rcParams["xtick.labelsize"] = 7.5
rcParams["ytick.labelsize"] = 7.5
rcParams["legend.fontsize"] = 7

u_star = 6.8; k0 = 0.01; alpha_a = 0.5625; P_max = 16.0; Z0 = 1.0; Zinf = 0.05
phi = 0.5; eps_u = 5.0; d0 = 0.5; d_cns = 0.0; K = 2.0; S0 = 0.1; S_seed = 0.8
h0 = 10.0; gamma = 0.9; n = 2.0
LAM_STAR = 2.0755


def s_p(h):
    return h / (h + h0)


def Z(h):
    return (1.0 + (Zinf / Z0) * h) / (1.0 + h)


def k_tot(h):
    return k0 * phi * (1.0 + eps_u * h / (h + 1.0)) + k0 * (1.0 - phi) / Z(h)


def a_eff(h):
    return alpha_a * Z(h) / k_tot(h)


def P_eff(h):
    return P_max * s_p(h)


def Lam(h):
    return a_eff(h) * P_eff(h) / u_star


def G(S, h):
    d = d_cns + (1.0 - d_cns) * gamma * S / (S + S0)
    p = P_eff(h) * d / (d + d0)
    x = max(0.0, a_eff(h) * p - u_star)
    return x ** n / (x ** n + K ** n)


hs = np.logspace(-3, 3, 40000)
L = np.array([Lam(h) for h in hs])
cross = [hs[i] for i in range(len(hs) - 1)
         if (L[i] - LAM_STAR) * (L[i + 1] - LAM_STAR) < 0]
h_low, h_crit = cross[0], cross[-1]
h_sense = next(h for h in hs if G(S_seed, h) > 1e-9)

fig, ax = plt.subplots(figsize=(6.4, 4.0))
ax.plot(hs, L, "k-", lw=1.6,
        label=r"$\Lambda(h)=g_{h}P_{\mathrm{eff}}(h)/u^{*}$")
ax.axhline(LAM_STAR, color="r", ls="--", lw=1.0, label=r"$\Lambda^{*}=2.0755$")
ax.axvline(h_sense, color="b", ls=":", lw=1.0, label=r"$h_{sense}\approx%.2f$" % h_sense)
ax.axvline(h_low, color="g", ls="--", lw=1.0, label=r"$h_{low}\approx%.2f$" % h_low)
ax.axvline(h_crit, color="g", ls="--", lw=1.0, label=r"$h_{crit}\approx%.2f$" % h_crit)

ax.axvspan(1e-3, h_sense, color="gray", alpha=0.10)
ax.axvspan(h_sense, h_low, color="#4c72b0", alpha=0.10)
ax.axvspan(h_low, h_crit, color="#55a868", alpha=0.16)
ax.axvspan(h_crit, 1e3, color="#4c72b0", alpha=0.10)
ax.text(0.016, 2.44, "no\nsensation", fontsize=6.5, color="#444", ha="center", va="top")
ax.text(0.35, 1.20, "short-range", fontsize=6, color="#2f4b7c", ha="center", va="center",
        rotation=90)
ax.text(1.05, 2.44, "PCS", fontsize=7, color="#2f6b3a", ha="center", va="top")
ax.text(12.0, 2.44, "short-\nrange", fontsize=6.5, color="#2f4b7c", ha="center", va="top")

ax.set_xscale("log")
ax.set_xlabel(r"health coordinate $h$ (slow parameter, log)")
ax.set_ylabel(r"source strength $\Lambda$")
ax.set_title(r"$\Lambda(h)$ is non-monotonic: an inverted U sets the PCS window")
ax.set_ylim(0, 2.48)
ax.legend(loc="lower right", framealpha=0.92)
ax.grid(ls=":", lw=0.4, alpha=0.45)

fig.tight_layout()
OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "images")
os.makedirs(OUT_DIR, exist_ok=True)          # runs directly from any extracted directory
OUT = os.path.join(OUT_DIR, "fig_lambda_h.png")
fig.savefig(OUT, bbox_inches="tight")
print("h_sense=%.4f h_low=%.4f h_crit=%.3f  Lam_max=%.4f  -> %s"
      % (h_sense, h_low, h_crit, L.max(), OUT))