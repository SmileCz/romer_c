"""Reproduce Rømer's actual procedure (and the YouTube video's procedure):
1) Time 4 consecutive immersions in epoch A.
2) Compute period from those 4.
3) Predict eclipse times 6 months later in epoch B by extrapolation.
4) Measure cumulative offset between predicted and actual times.
5) Divide ΔR by Δt to get c.

Also do the 3-month version (commenter's suggestion): epoch A and B at equal R."""
import numpy as np
import pandas as pd

AU_KM = 149_597_870.7
C_TRUE = 299_792.458

df = pd.read_csv('/home/alan/claude/romer_c/romer_immersions.csv')
df['utc_obs'] = pd.to_datetime(df['utc_obs'])
t_obs = df['event_jd_obs'].values * 86400.0
R = df['earth_io_range_AU'].values * AU_KM
n_arr = df['eclipse_n'].values

def cluster_near(date, n=4):
    target = pd.Timestamp(date)
    idx = (df['utc_obs'] - target).abs().idxmin()
    return df.iloc[idx:idx + n].copy(), idx

def period_from_cluster(cluster):
    n = np.arange(len(cluster)).astype(float)
    t = cluster['event_jd_obs'].values * 86400.0
    P, T0 = np.polyfit(n, t, 1)
    return P, T0, cluster['earth_io_range_AU'].mean(), cluster['earth_io_range_AU'].iloc[-1]-cluster['earth_io_range_AU'].iloc[0]

def romer_test(date_A, date_B, label):
    A, idx_A = cluster_near(date_A)
    B, idx_B = cluster_near(date_B)
    P_A, T0_A, R_A, _ = period_from_cluster(A)
    P_B, T0_B, R_B, _ = period_from_cluster(B)

    # Predict B's first eclipse using A's calibrated period
    n_diff = idx_B - idx_A
    t_predicted_B = T0_A + P_A * n_diff
    t_actual_B = B['event_jd_obs'].iloc[0] * 86400.0
    delay_s = t_actual_B - t_predicted_B
    dR_km = (R_B - R_A) * AU_KM

    print(f"--- {label} ---")
    print(f"  Epoch A: {A['utc_obs'].iloc[0].date()}  R̄={R_A:.4f} AU  P_local={P_A/3600:.4f} h")
    print(f"  Epoch B: {B['utc_obs'].iloc[0].date()}  R̄={R_B:.4f} AU  P_local={P_B/3600:.4f} h")
    print(f"  N cycles between A and B start: {n_diff}")
    print(f"  Predicted B start (using A's P): {t_predicted_B:.2f} s")
    print(f"  Actual    B start              : {t_actual_B:.2f} s")
    print(f"  Cumulative delay  : {delay_s:+.2f} s   ({delay_s/60:+.4f} min)")
    print(f"  ΔR (B − A)        : {dR_km:+.0f} km   ({(R_B-R_A):+.4f} AU)")
    if abs(dR_km) > 0:
        c_est = dR_km / delay_s
        print(f"  c = ΔR / delay    = {c_est:,.1f} km/s    error vs CODATA: {(c_est-C_TRUE)/C_TRUE*100:+.2f}%")
    print()

# YouTube video's procedure: measure ~6 months apart (winter/summer)
romer_test('2024-09-15', '2025-03-15', 'YouTube-style: 6 months apart (~spring/fall pre/post opposition)')

# Even longer: opposition to conjunction
romer_test('2024-12-08', '2025-06-25', 'Opposition (Dec 2024) to Conjunction (Jun 2025)')

# Commenter's suggestion: 3 months apart at ~equal R
romer_test('2024-09-15', '2024-12-15', 'Commenter-style: 3 months apart, similar R (pre-opposition)')
romer_test('2024-12-15', '2025-03-15', '                  3 months apart, similar R (post-opposition)')
