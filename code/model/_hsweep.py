import numpy as np
u = 6.8; k0 = 0.01; alpha_a = 0.5625; P_max = 16.0; Z0 = 1.0; Zinf = 0.05
phi = 0.5; eps_u = 5.0; d0 = 0.5; K = 2.0; S0 = 0.1; S_seed = 0.8
h0 = 10.0; gamma = 0.9; n = 2.0
LS = 2.0755


def s_p(h):
    return h / (h + h0)


def Z(h):
    return (1 + (Zinf / Z0) * h) / (1 + h)


def k_tot(h):
    return k0 * phi * (1 + eps_u * h / (h + 1)) + k0 * (1 - phi) / Z(h)


def a_eff(h):
    return alpha_a * Z(h) / k_tot(h)


def Lam(h):
    return a_eff(h) * P_max * s_p(h) / u


hs = np.logspace(-3, 3, 200000)
L = Lam(hs)
idx = np.argmax(L)
print("peak: h=%.3f  Lam=%.3f" % (hs[idx], L[idx]))
cross = [hs[i] for i in range(len(hs) - 1) if (L[i] - LS) * (L[i + 1] - LS) < 0]
print("crossings:", ["%.3f" % c for c in cross])


def G(S, h):
    d = gamma * S / (S + S0)
    p = P_max * s_p(h) * d / (d + d0)
    x = max(0.0, a_eff(h) * p - u)
    return x ** n / (x ** n + K ** n)


def seed_ok(h):
    return G(S_seed, h) > 1e-9


lo, hi = 1e-3, 1e3
if seed_ok(hi):
    print("seed always ok up to 1e3")
for h in hs:
    if seed_ok(h):
        print("h_sense=%.3f" % h)
        break
print("Lam(0.25)=%.3f Lam(0.5)=%.3f Lam(3.3)=%.3f" % (Lam(0.25), Lam(0.5), Lam(3.3)))
print("Lam(h=1)=%.3f  Lam(h=10)=%.3f" % (Lam(1.0), Lam(10.0)))
print("workpoint Lam=16/6.8=%.4f" % (16 / 6.8))
print("tau_charge = 6.8/2.9 = %.2f s" % (6.8 / 2.9))