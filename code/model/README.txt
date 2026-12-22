S1 Code -- a computable model of propagated sensation along the channel (PSC): scripts and outputs at a glance

Environment
  Python 3.11; numpy, scipy, matplotlib. Unpack and, from any directory, run

      python <script>.py

  Nothing else is needed; the package holds no data files (every input is a constant at the top of a script) and no absolute paths.
  Figures are written to images/ beside the scripts (the English figure scripts write to images_en/); the directory is created if absent.
  Of the 36 .py files, common.py is a shared module and the other 35 each run on their own (measured 35/35 pass, about 3.6 min for the whole set).

Notation
  The zeta of the main text (the half-saturation ratio, zeta = K/u* = 0.294) is named zeta inside the scripts as well.

Scripts -> outputs
  Structure, threshold, credibility domain
    feasibility_scan.py              control parameters of Lambda*(zeta) and of the propagation criterion
    feasibility_region.py            a_crit(u*) = 0.8821; with a = 1, u*_max = 7.88 (K = 2),
                                     and 8.63/7.27/6.73 for K = 1/3/4; narrow band a in [0.4250, 0.8821]
    lam_star_hiprec.py               independent high-precision recomputation of Lambda* = 2.075519848 (2.0755 to four digits)
    form_robustness.py               the 6x4 = 24 variants of §S1.12 (Lambda* = 1.04-2.14, 24/24 a single lower saddle-node)
    _lam_sweep.py                    the four scans of Lambda*(zeta, n, d0, gamma) of §S1.2.3
    lattice_2d.py                    the 21x21 lattice of §S1.3, transverse weight w, Lambda_prop = 2.0886
    simplified_1D_bifurcation.py     bifurcation and propagation along a 121-site 1D chain (also produces Fig. 3)
    threshold_summation.py           lambda_peri = 50-158 um and a summation-window/domain ratio of 1%-20% (§S1.6)
    nearfield_k_transient_vs_steady.py  the difference between the near-field transient and steady state (the "not computed as steady state" convention)
    _eta.py                          Bessel computation of eta_near (also produces Fig. 4 and the numbers of §4.3)
    source_a_bulk_line_source.py     line-source solution for source a (used to exclude the magnitude of a)
    source_b_full_field.py           field solution for source b
    sympathetic_recruitment.py       sympathetic recruitment and retreat depth
    calc_n_sweep.py                  scaling of N
    common.py (module)               shared module, imported by source_a_bulk_line_source.py and
                                     sympathetic_recruitment.py; produces no output of its own

  Velocity and tables
    sigma_sensitivity.py             the two-column c(sigma) table of §S1.13 (sigma = 0.22-9 mM/s, t_round = 51.4 ms)
    verify_cd_table.py               the five inversion points of Table 4 plus the same-convention sigma scan (back-substitution recovers c, relative difference <= 1e-15)
    relay_table_5domains_n2.py       the inversion table for the five velocity points
    calc_critical_slowdown.py        the segment-count versus gap table of §7.4 (N against Lambda*-Lambda)
    p2_lead.py                       check of the P2 lead quantity: lead quantity x velocity < L
    _meta_velocity.py                first of the literature-convention audits of §S1.20.3-20.4: regression of 1/c_rep on tau
                                     for Table 3 (8 subjects) of Hu Xianglong 1987 (D ~29-32 cm, R2 = 0.015-0.120),
                                     the feasibility constraint D_min = c_rep tau, Spearman rho = -0.524/-0.607
    _meta_velocity2.py               second: saturation of c_max(L), the D window that keeps c <= c_hi, and reports of >v_C having no solution
    _meta_velocity3.py               third: the c(D) matrix with the D lower and upper bound at each point (Hegu in A-049 needs D >= 29.5 cm)

  Phenomenology and predictions
    _soft.py                         the soft-threshold table of §S1.15 (G(0), a_crit(delta))
    _hsweep.py                       h_sense = 0.253, h_low = 0.491 and h_crit = 3.37 (§S1.9)
    seed_gate_scan.py                the seed gate of §4.8/§S1.9: h_sense(S_seed) and S_min(h)
    p5_design.py                     numbers for the experimental design of P5 (sympathetic block)
    phase_estimator.py               estimators of step period and phase for P19/P20 (Monte Carlo)
    placeholder_audit.py             data source for the placeholder-parameter summary table of §11.4
    score_predictions.py             falsifiability scoring of P1-P24 (A numeric / B comparative / C measurable, 1 point each);
                                     usage: python score_predictions.py <predictions chapter .md> <output .txt>,
                                     prints the usage and exits when called without arguments
    check_ratio_grid.py              the source/threshold ratio grid of §9.2; exits non-zero when the ratio drops below 1

  Figures (written to images/ beside the scripts)
    fig_paper2.py                    Fig. 2 (dimensional reduction), Fig. 5 (volume spectrum), Fig. 6 (velocity formula), Fig. 8 (non-cyclic)
    simplified_1D_bifurcation.py     Fig. 3 (bistable bifurcation)
    _eta.py                          Fig. 4 (Bessel radial profile of eta_near)
    fig_lambda_h.py                  Fig. 7 (Chinese edition, images/, 600 dpi)
    fig_lambda_h_en.py               Fig. 7 (English edition, images_en/, 600 dpi)
    fig1_relay_svg.py                vector base drawing for Fig. 1 (images/fig01_relay.svg)
    py_s1_figs.py                    S1 Fig 1 (the 24 Lambda* variants), S1 Fig 2 (the two c-sigma bands), 300 dpi

Notes
  The PNG version of Fig. 1 was exported from the SVG base drawing produced by fig1_relay_svg.py, after cropping and labelling; this package does not include the labelling script.
  All other figures are regenerated directly by the scripts listed above; the regenerated content matches the main text, while minor adjustments of font and layout follow the PNGs shipped with the package.
  The constants of the three branches _meta_velocity.py/_2/_3 (v_C = 55 cm/s, L = 1.5 cm, c_hi = 45.1 cm/s) are the earlier convention of the §S1.20.3-20.4 writing stage; §6.3 of the main text now uses v_C = 0.78 m/s, L = 2 cm and a conservative angle of 45.0,
  and states that c_max -> v_C (78/90). Hence wherever the three scripts say ">55 cm/s has no solution" or "c_hi = 45.1", the main text governs and the scripts are kept only as a historical convention. What the main text still uses are two things they compute:
  D_min = c_rep tau of S1 Table 5, and the corrected value 44.8 = 1/(1/17.004 - 0.365/10) (D ~ 10 cm) of §S1.20.4.