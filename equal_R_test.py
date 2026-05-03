"""Find pairs of immersions at nearly identical Earth-Io range but separated in time,
verify that the time difference matches N * P_true exactly (no R/c residual).

Also: extract c directly from a single equal-R pair where R[i] ~= R[j] but at different
phases (one approaching, one receding). The time t[j] - t[i] = (j-i)*P_true exactly.
We can solve for P_true without ever needing c."""
import numpy as np
import pandas as pd

AU_KM = 149_597_870.7
C_KM_S = 299_792.458

df = pd.read_csv('/home/alan/claude/romer_c/romer_immersions.csv')
n = df['eclipse_n'].values
t_obs = df['event_jd_obs'].values * 86400.0
R = df['earth_io_range_AU'].values * AU_KM

# Find all pairs (i,j) with j > i where |R[i] - R[j]| < tol
tol_km = 100_000   # 100,000 km tolerance (~7e-7 AU)
pairs = []
for i in range(len(n)):
    for j in range(i + 30, len(n)):    # at least 30 cycles apart (~2 months)
        if abs(R[i] - R[j]) < tol_km:
            cycles = n[j] - n[i]
            P = (t_obs[j] - t_obs[i]) / cycles
            pairs.append({'i': n[i], 'j': n[j], 'cycles': int(cycles),
                          'R_i_AU': R[i]/AU_KM, 'R_j_AU': R[j]/AU_KM,
                          'dR_km': R[j]-R[i],
                          'P_implied_s': P, 'P_implied_h': P/3600})

pdf = pd.DataFrame(pairs)
print(f"Found {len(pdf)} equal-R pairs (tol = {tol_km/1000} thousand km, ≥30 cycles apart)")
if len(pdf) > 0:
    # The implied period should be identical for all pairs since light-travel cancels
    print(f"\nImplied P from each pair:")
    print(f"  mean: {pdf['P_implied_s'].mean():.4f} s   ({pdf['P_implied_h'].mean():.6f} h)")
    print(f"  std:  {pdf['P_implied_s'].std():.4f} s")
    print(f"  min:  {pdf['P_implied_s'].min():.4f}   max: {pdf['P_implied_s'].max():.4f}")
    print()
    print("Sample pairs (first 10):")
    print(pdf.head(10).to_string(index=False))

# Save
pdf.to_csv('/home/alan/claude/romer_c/equal_R_pairs.csv', index=False)

# Now use the BEST-FIT P from these equal-R pairs as the true synodic period.
P_true = pdf['P_implied_s'].mean()
print(f"\n=== Using P_true = {P_true:.4f} s from equal-R pairs (light-travel-cancelled) ===")

# Now refit c from t_obs - T0 - P_true*n  vs R
T0 = (t_obs - P_true * n).mean()
resid = t_obs - (T0 + P_true * n)
slope = np.polyfit(R, resid, 1)[0]
c_est = 1.0 / slope
print(f"Residual span: {resid.max()-resid.min():.2f} s   (expected R/c span: {(R.max()-R.min())/C_KM_S:.2f} s)")
print(f"Slope of residual vs R: {slope:.6e} s/km")
print(f"c estimate: {c_est:,.1f} km/s")
print(f"c CODATA:   {C_KM_S:,.3f} km/s")
print(f"error:      {(c_est-C_KM_S)/C_KM_S*100:+.3f}%")
