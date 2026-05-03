"""Extract c from the data WITHOUT assuming a value of c upstream.

Method: for each candidate c, compute (interval[i] - dR[i]/c) for every consecutive
eclipse pair. If c is right, this should be constant (= true period P). The c that
minimizes the variance of this quantity is our best estimate.

Equivalent to: the data must satisfy  t_obs[i+1] - t_obs[i] = P + dR[i]/c
for all i, with P constant. Solve {P, c} jointly to minimize residuals."""
import numpy as np
import pandas as pd

AU_KM = 149_597_870.7
C_KM_S_TRUE = 299_792.458

df = pd.read_csv('/home/alan/claude/romer_c/romer_immersions.csv')
t_obs = df['event_jd_obs'].values * 86400.0
R = df['earth_io_range_AU'].values * AU_KM

interval = np.diff(t_obs)
dR = np.diff(R)
n = len(interval)

# Linear regression: interval = P + (1/c) * dR
# Design matrix [1, dR], unknowns [P, k=1/c]
A = np.column_stack([np.ones_like(dR), dR])
sol, *_ = np.linalg.lstsq(A, interval, rcond=None)
P_fit, k_fit = sol
c_est = 1.0 / k_fit
print(f"Joint fit on intervals (interval = P + dR/c):")
print(f"  P = {P_fit:.4f} s   ({P_fit/3600:.6f} h)")
print(f"  c = {c_est:,.3f} km/s")
print(f"  CODATA c = {C_KM_S_TRUE:,.3f} km/s")
print(f"  error: {(c_est - C_KM_S_TRUE)/C_KM_S_TRUE*100:+.5f}%")

# Residuals after fit
resid = interval - A @ sol
print(f"  residual std: {resid.std():.4f} s   max abs: {np.abs(resid).max():.4f} s")

# What did the OLD joint fit (on absolute t_obs) get for these same data?
n_arr = df['eclipse_n'].values.astype(float)
A2 = np.column_stack([np.ones_like(n_arr), n_arr, R])
sol2, *_ = np.linalg.lstsq(A2, t_obs, rcond=None)
print(f"\nFor comparison — old joint fit on absolute times (T0, P, k):")
print(f"  P = {sol2[1]:.4f} s   c = {1/sol2[2]:,.0f} km/s   error: {(1/sol2[2]-C_KM_S_TRUE)/C_KM_S_TRUE*100:+.2f}%")
print(f"\nWhy the old one was wrong: fitting absolute times t_obs vs (1, n, R)")
print(f"has near-collinearity because R varies smoothly and slowly with n.")
print(f"Differencing (working with intervals and dR) breaks that degeneracy.")
