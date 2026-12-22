# -*- coding: utf-8 -*-
"""S1 Fig 1: the Lambda* distribution over the 24 form combinations (dot plot); S1 Fig 2: the family of c(sigma) curves."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams["font.sans-serif"] = ["Arial", "DejaVu Sans"]
plt.rcParams["mathtext.fontset"] = "dejavusans"
plt.rcParams["axes.unicode_minus"] = False

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "images")
os.makedirs(OUT, exist_ok=True)

# ---------- S1 Fig 1 ----------
det = ["Hill1", "Hill2", "Hill4", "exp", "lin", "log"]
src = ["Hill1", "Hill2", "exp", "lin"]
M = np.array([
    [1.95, 1.74, 1.52, 1.04],
    [2.08, 1.84, 1.61, 1.11],
    [2.14, 1.87, 1.66, 1.18],
    [1.92, 1.70, 1.49, 1.04],
    [1.89, 1.65, 1.46, 1.04],
    [1.92, 1.70, 1.49, 1.04],
])
fig, ax = plt.subplots(figsize=(6.2, 3.6))
markers = ["o", "s", "^", "D"]
colors = ["#2f4b7c", "#3f7f93", "#a05195", "#d45087"]
for j, s in enumerate(src):
    ax.plot(np.arange(len(det)) + (j - 1.5) * 0.13, M[:, j], markers[j], ms=5.5,
            color=colors[j], label="source: " + s, ls="none")
ax.axhline(2.0755, color="k", ls="--", lw=1)
ax.text(5.42, 2.105, r"this work 2.0755", ha="right", va="bottom", fontsize=7)
ax.set_xticks(np.arange(len(det)))
ax.set_xticklabels(det)
ax.set_xlim(-0.5, 5.5)
ax.set_ylim(0.95, 2.22)
ax.set_ylabel(r"$\Lambda^{*}$")
ax.set_xlabel("detector form")
ax.legend(fontsize=7, ncol=4, frameon=False, loc="lower center", bbox_to_anchor=(0.5, -0.34))
ax.set_title(r"24 form combinations: all have a saddle-node, $\Lambda^{*}=1.04$-$2.14$", fontsize=8)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "S1_Fig1_lambda_star_24.png"), dpi=300, bbox_inches="tight")
plt.close(fig)

# ---------- S1 Fig 2 ----------
sig = np.array([0.22, 0.50, 1.00, 1.50, 2.90, 5.00, 9.00])
c_slow = np.array([0.06, 0.15, 0.29, 0.44, 0.83, 1.42, 2.48])
c_fast = np.array([1.92, 4.11, 7.43, 10.2, 15.8, 21.1, 26.5])
fig, ax = plt.subplots(figsize=(4.4, 3.6))
ax.loglog(sig, c_slow, "o-", color="#2f4b7c", lw=1.4, ms=4, label=r"$\rho=0$ (slow band)")
ax.loglog(sig, c_fast, "s-", color="#d45087", lw=1.4, ms=4, label=r"$\rho=0.968$ (fast band)")
ax.axvspan(3, 10, color="#dddddd", alpha=0.6, lw=0)
ax.text(5.2, 0.35, "T-tubule band", fontsize=7, rotation=90, va="bottom", ha="center")
ax.axvline(2.9, color="k", ls=":", lw=1)
ax.text(2.7, 20, r"$\sigma=2.9$", fontsize=7, ha="right")
ax.set_xlabel(r"$\sigma$ (mM/s)")
ax.set_ylabel("c (cm/s)")
ax.set_xlim(0.15, 14)
ax.legend(fontsize=7, frameon=False, loc="upper left")
ax.set_title("Speed vs release rate: position shifts, width does not", fontsize=8)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "S1_Fig2_speed_vs_sigma.png"), dpi=300, bbox_inches="tight")
plt.close(fig)
print("done")