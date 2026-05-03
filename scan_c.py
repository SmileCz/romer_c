"""Scan c explicitly: for each candidate c, compute the residual variance.
If the data truly satisfies the Rømer relation with c = 299792, we should
see a clear minimum there. If the minimum is elsewhere, the data is biased."""
import numpy as np
import pandas as pd

AU_KM = 149_597_870.7
C_TRUE = 299_792.458

df = pd.read_csv('/home/alan/claude/romer_c/romer_immersions.csv')
t_obs = df['event_jd_obs'].values * 86400.0
R = df['earth_io_range_AU'].values * AU_KM
n_arr = df['eclipse_n'].values.astype(float)

# At each candidate c, find the best P (mean), compute std of (interval - P - dR/c)
interval = np.diff(t_obs)
dR = np.diff(R)

cs = np.linspace(100_000, 1_000_000, 901)
stds = []
ps = []
for c in cs:
    P_best = (interval - dR / c).mean()
    resid = interval - P_best - dR / c
    stds.append(resid.std())
    ps.append(P_best)
stds = np.array(stds); ps = np.array(ps)

i_min = np.argmin(stds)
print(f"Scanning c from {cs[0]:,.0f} to {cs[-1]:,.0f} km/s:")
print(f"  min std at c = {cs[i_min]:,.1f} km/s   std = {stds[i_min]:.4f} s   P = {ps[i_min]:.3f} s")
print(f"  std at c=CODATA(299792): {stds[np.argmin(np.abs(cs-C_TRUE))]:.4f} s   P would be {ps[np.argmin(np.abs(cs-C_TRUE))]:.3f} s")
print()
# How "deep" is the minimum?  Look at std at c=2*c_true and c=c_true/2
def std_at(c):
    P_best = (interval - dR/c).mean()
    return (interval - P_best - dR/c).std()
print(f"  std at c=  150,000: {std_at(150_000):.4f}")
print(f"  std at c=  299,792: {std_at(299_792):.4f}")
print(f"  std at c=  462,876: {std_at(462_876):.4f}  <-- best fit")
print(f"  std at c=  600,000: {std_at(600_000):.4f}")
print(f"  std at c=1,000,000: {std_at(1_000_000):.4f}")
print(f"  std at c=infinity:  {(interval-interval.mean()).std():.4f}  (no R/c correction at all)")
print()
# So the minimum at 463k is real and depth-of-minimum tells us how
# constraining the data is for c.

# Now: same scan but using a more sensitive metric — the SHAPE of residuals.
# If c is right, residual = noise (random). If c is wrong, residual has
# systematic structure correlated with R.
print("\nResidual-vs-R correlation at various c:")
for c in [150_000, 299_792, 462_876, 600_000]:
    P_best = (interval - dR/c).mean()
    resid = interval - P_best - dR/c
    # Correlate with R-midpoint of each interval
    R_mid = (R[:-1] + R[1:])/2
    corr = np.corrcoef(resid, R_mid)[0,1]
    print(f"  c={c:>7,}: corr(resid, R) = {corr:+.4f}")
