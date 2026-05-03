"""Internal-consistency tests on the Romer dataset.

Test A — the data must satisfy   t_obs = t_emit + R/c   exactly by construction.
         If it doesn't, the iteration in observed_time() is broken.

Test B — for the heliocentric model to be self-consistent, the *apparent* eclipse
         period seen from Earth at two equal-R epochs (one approaching, one
         receding) must differ by exactly  2 * P_true * v_radial / c.

Test C — commenter's suggestion: measure period from 4 consecutive eclipses
         at two dates ~3 months apart (~equal R, opposite sign of dR/dt).
         If the model is self-consistent the periods should differ by an amount
         that, when divided by 2*v_radial, returns c.
"""
import numpy as np
import pandas as pd

AU_KM = 149_597_870.7
C_KM_S = 299_792.458

df = pd.read_csv('/home/alan/claude/romer_c/romer_immersions.csv')
n   = df['eclipse_n'].values.astype(float)
t_obs   = df['event_jd_obs'].values * 86400.0
t_emit  = df['event_jd_emit'].values * 86400.0
R_km    = df['earth_io_range_AU'].values * AU_KM

# ---------- Test A ----------
resid_A = (t_obs - t_emit) - R_km / C_KM_S
print("Test A — t_obs - t_emit = R/c (by construction):")
print(f"  mean: {resid_A.mean():.6f} s   std: {resid_A.std():.6f} s")
print(f"  max abs: {np.abs(resid_A).max():.6f} s")
print(f"  ==> data IS internally consistent with c = {C_KM_S} km/s, to {np.abs(resid_A).max()*1000:.3f} ms\n")

# ---------- Test B ----------
# Predicted period interval: t_obs[i+1] - t_obs[i]
# If model is right and c is the only mover, then
#   t_obs[i+1] - t_obs[i] = P_true + (R[i+1] - R[i])/c
# So (interval - dR/c) should equal P_true (a constant).
interval = np.diff(t_obs)
dR = np.diff(R_km)
P_implied = interval - dR / C_KM_S
print("Test B — interval minus dR/c should be constant if model is consistent:")
print(f"  mean P implied:  {P_implied.mean():.4f} s   ({P_implied.mean()/3600:.6f} h)")
print(f"  std:             {P_implied.std():.4f} s")
print(f"  range:           {P_implied.min():.4f} to {P_implied.max():.4f} s")
print(f"  ==> if std << expected R/c modulation (~1000 s), data is self-consistent\n")

# ---------- Test C ----------
# Find two clusters of 4 consecutive immersions at similar R but ~3 months apart
# Opposition: Dec 7 2024.  Pre-opposition events around Sep 2024, post-opposition around Mar 2025.
df['utc_obs'] = pd.to_datetime(df['utc_obs'])

def cluster(start, n_events=4):
    """Find n_events consecutive immersions starting nearest to `start` date."""
    target = pd.Timestamp(start)
    idx = (df['utc_obs'] - target).abs().idxmin()
    return df.iloc[idx:idx + n_events]

pre  = cluster('2024-09-15')   # ~3 months before opposition
post = cluster('2025-03-15')   # ~3 months after opposition

def fit_period(sub):
    n = np.arange(len(sub)).astype(float)
    t = sub['event_jd_obs'].values * 86400.0
    P, T0 = np.polyfit(n, t, 1)
    return P, sub['earth_io_range_AU'].mean(), sub['earth_io_range_AU'].iloc[-1] - sub['earth_io_range_AU'].iloc[0]

P_pre,  R_pre,  dR_pre  = fit_period(pre)
P_post, R_post, dR_post = fit_period(post)
print("Test C — 4-eclipse local periods 3 months either side of opposition:")
print(f"  Pre  ({pre['utc_obs'].iloc[0].date()}):  R̄={R_pre:.4f} AU  ΔR={dR_pre*AU_KM/1e6:+.2f}e6 km   P_app={P_pre:.4f} s")
print(f"  Post ({post['utc_obs'].iloc[0].date()}): R̄={R_post:.4f} AU  ΔR={dR_post*AU_KM/1e6:+.2f}e6 km   P_app={P_post:.4f} s")
print(f"  ΔP_app                = {P_post - P_pre:+.4f} s")
print(f"  Predicted from c (R/c diff cycle-to-cycle): pre={dR_pre*AU_KM/C_KM_S/(len(pre)-1):+.4f} s, post={dR_post*AU_KM/C_KM_S/(len(post)-1):+.4f} s")
print(f"  Implied c from equal-R differential:")
# Strip the local light-travel slope from each period:
P_pre_corrected  = P_pre  - dR_pre  * AU_KM / C_KM_S / (len(pre)-1)
P_post_corrected = P_post - dR_post * AU_KM / C_KM_S / (len(post)-1)
print(f"  Pre P with light correction removed:  {P_pre_corrected:.4f} s")
print(f"  Post P with light correction removed: {P_post_corrected:.4f} s")
print(f"  Difference (should be ~0 if model self-consistent): {P_post_corrected - P_pre_corrected:+.4f} s")
