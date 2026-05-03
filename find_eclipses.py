"""Detect Io immersion into Jupiter's umbra and compute the time the event is
observed from Earth (proper light-time correction). Build Rømer spreadsheet."""
import numpy as np
import pandas as pd
from scipy.optimize import brentq

AU_KM   = 149_597_870.7
C_KM_S  = 299_792.458
C_AU_D  = C_KM_S * 86400.0 / AU_KM        # AU per day
R_JUP_AU = 71_492.0    / AU_KM
R_SUN_AU = 695_700.0   / AU_KM

earth = pd.read_csv('/home/alan/claude/romer_c/earth_vec.csv')
jup   = pd.read_csv('/home/alan/claude/romer_c/jupiter_vec.csv')
io_jc = pd.read_csv('/home/alan/claude/romer_c/io_jc_vec.csv')   # Io jovicentric
assert np.allclose(earth['jd'], jup['jd']) and np.allclose(jup['jd'], io_jc['jd'])
jd = earth['jd'].values
E  = earth[['x','y','z']].values
J  = jup  [['x','y','z']].values
IJ = io_jc[['x','y','z']].values   # Io vector RELATIVE TO JUPITER (no subtraction)
I  = J + IJ                         # heliocentric Io for the light-time iteration

def interp(arr, t):
    idx = int(np.searchsorted(jd, t) - 1)
    idx = max(0, min(idx, len(jd)-2))
    f = (t - jd[idx]) / (jd[idx+1] - jd[idx])
    return (1-f)*arr[idx] + f*arr[idx+1]

# --- Step 1: detect umbra ingress in heliocentric frame at sample times ---
r_IJ = IJ                # use jovicentric Io directly (no cancellation)
r_JS = -J
r_JS_norm = np.linalg.norm(r_JS, axis=1, keepdims=True)
u_JS = r_JS / r_JS_norm

along = np.einsum('ij,ij->i', r_IJ, u_JS)
perp  = np.linalg.norm(r_IJ - along[:,None]*u_JS, axis=1)
behind = -along
d_SJ = r_JS_norm[:,0]
r_umbra = R_JUP_AU - behind * (R_SUN_AU - R_JUP_AU) / d_SJ
in_shadow = (behind > 0) & (perp < r_umbra)

diff = np.diff(in_shadow.astype(int))
ingress_idx = np.where(diff == 1)[0]
egress_idx  = np.where(diff == -1)[0]
print(f"In-shadow samples: {in_shadow.sum()} of {len(in_shadow)}")
print(f"Ingress (immersions): {len(ingress_idx)}, Egress (emersions): {len(egress_idx)}")

# --- Step 2: refine ingress/egress to the moment Io is exactly at umbra boundary ---
def shadow_signed(t):
    Ji = interp(J, t)
    rIJ = interp(IJ, t)      # jovicentric Io directly
    rJS = -Ji
    n = np.linalg.norm(rJS)
    uJS = rJS / n
    al = np.dot(rIJ, uJS)
    pe = np.linalg.norm(rIJ - al*uJS)
    beh = -al
    rum = R_JUP_AU - beh * (R_SUN_AU - R_JUP_AU) / n
    return rum - pe if beh > 0 else -1.0

events = []
for i in ingress_idx:
    try:
        t = brentq(shadow_signed, jd[i], jd[i+1])
        events.append((t, 'immersion'))
    except ValueError:
        pass
for i in egress_idx:
    try:
        t = brentq(shadow_signed, jd[i], jd[i+1])
        events.append((t, 'emersion'))
    except ValueError:
        pass
events.sort()
print(f"Refined events: {len(events)}")

# --- Step 3: for each event compute the time Earth observes it ---
# Solve light-time equation:  t_obs - t_emit = |r_Earth(t_obs) - r_Io(t_emit)| / c
# (Newton iteration, 5 passes; converges to micro-seconds.)
def observed_time(t_emit):
    Ii = interp(I, t_emit)
    t_obs = t_emit + np.linalg.norm(Ii - interp(E, t_emit)) / C_AU_D
    for _ in range(8):
        Ee = interp(E, t_obs)
        rng = np.linalg.norm(Ii - Ee)
        t_new = t_emit + rng / C_AU_D
        if abs(t_new - t_obs) < 1e-9:   # ~10^-4 s
            t_obs = t_new
            break
        t_obs = t_new
    Ee = interp(E, t_obs)
    return t_obs, np.linalg.norm(Ii - Ee)   # observed JD, Earth-Io range (AU)

rows = []
for t_emit, kind in events:
    t_obs, range_au = observed_time(t_emit)
    Ji = interp(J, t_emit)
    Ei_geo = interp(E, t_emit)
    rEJ_geo_au = np.linalg.norm(Ji - Ei_geo)
    tau_s = (t_obs - t_emit) * 86400.0
    rows.append({
        'kind': kind,
        'event_jd_emit': t_emit,
        'event_jd_obs': t_obs,
        'earth_io_range_AU': range_au,
        'earth_jup_geo_AU': rEJ_geo_au,
        'light_travel_s': tau_s,
        'light_travel_min': tau_s / 60.0,
    })

df = pd.DataFrame(rows)
df['utc_emit'] = pd.to_datetime(df['event_jd_emit'] - 2440587.5, unit='D')
df['utc_obs']  = pd.to_datetime(df['event_jd_obs']  - 2440587.5, unit='D')

# --- Step 4: Joint fit  t_obs = T0 + P*n + R*k  over a long baseline ---
# Three years spans ~3 Earth-Jupiter synodic periods (399 d each), so the
# annual light-travel signal has multiple cycles independent of any Io
# perturbation that's locked to Jupiter's heliocentric motion.
imm = df[df['kind']=='immersion'].reset_index(drop=True).copy()
imm['eclipse_n'] = np.arange(len(imm))
n   = imm['eclipse_n'].values.astype(float)
t   = imm['event_jd_obs'].values * 86400.0          # seconds
R   = imm['earth_io_range_AU'].values * AU_KM       # km

A = np.column_stack([np.ones_like(n), n, R])
sol, *_ = np.linalg.lstsq(A, t, rcond=None)
T0_s, P_s, k = sol
P  = P_s / 86400.0
T0 = T0_s / 86400.0
c_est = 1.0 / k

# Residuals after removing T0 + P*n only (so the light-travel signal stays in)
imm['t_pred_no_light']  = (T0_s + P_s*n) / 86400.0
imm['residual_s']       = t - (T0_s + P_s*n)
imm['residual_min']     = imm['residual_s'] / 60.0

d_ref = imm['earth_io_range_AU'].min()
imm['delta_d_AU'] = imm['earth_io_range_AU'] - d_ref
imm['delta_d_km'] = imm['delta_d_AU'] * AU_KM

# Direct Rømer check: actual interval - expected light-correction with c=true
# If data is internally consistent, (interval - dR/c_true) should be ~constant.
imm['interval_s']             = imm['event_jd_obs'].diff() * 86400
imm['dR_km']                  = imm['earth_io_range_AU'].diff() * AU_KM
imm['interval_minus_dR_over_c'] = imm['interval_s'] - imm['dR_km'] / C_KM_S
imm['expected_residual_s']    = (imm['earth_io_range_AU']*AU_KM) / C_KM_S
imm['expected_residual_min']  = imm['expected_residual_s'] / 60.0

slope = k

print(f"\nJoint-fit synodic period: {P*24:.6f} h  ({P:.8f} d)")
print(f"  Io sidereal (Laplace):    {1.769137786*24:.6f} h")
print(f"\nFitted k = 1/c: {k:.6e} s/km")
print(f"  c estimate = 1 / slope     = {c_est:,.1f} km/s")
print(f"  c CODATA                   = {C_KM_S:,.3f} km/s")
print(f"  error                      = {(c_est-C_KM_S)/C_KM_S*100:+.3f}%")

cols = ['eclipse_n','utc_emit','utc_obs','event_jd_emit','event_jd_obs',
        'earth_io_range_AU','earth_jup_geo_AU','light_travel_s','light_travel_min',
        't_pred_no_light','residual_s','residual_min','delta_d_AU','delta_d_km',
        'expected_residual_s','expected_residual_min',
        'interval_s','dR_km','interval_minus_dR_over_c']
imm[cols].to_csv('/home/alan/claude/romer_c/romer_immersions.csv', index=False)
df.sort_values('event_jd_emit').to_csv('/home/alan/claude/romer_c/romer_all_events.csv', index=False)

with open('/home/alan/claude/romer_c/SUMMARY.txt','w') as f:
    f.write("Rømer c determination — JPL Horizons ephemeris\n")
    f.write("Range: 2024-09-01 to 2025-09-01 (Jupiter opposition 2024-12-07)\n")
    f.write(f"Immersions: {len(imm)}   Emersions: {(df['kind']=='emersion').sum()}\n\n")
    f.write(f"Joint-fit synodic period (T0,P,k solved together): {P*24:.6f} h\n")
    f.write(f"Io sidereal period (Laplace):                       {1.769137786*24:.6f} h\n\n")
    f.write("NOTE: Naive joint fit absorbs ~45% of the light-travel signal into the apparent period\n")
    f.write("      because Io's computed jovicentric event times carry a residual signal (~300 s span)\n")
    f.write("      anti-correlated with Earth-Jupiter range. See ATTEMPTS.md for the full investigation.\n\n")
    f.write(f"Residual-vs-range slope: {slope:.6e} s/km\n")
    f.write(f"c (Romer)  = {c_est:,.1f} km/s\n")
    f.write(f"c (CODATA) = {C_KM_S:,.3f} km/s\n")
    f.write(f"error      = {(c_est-C_KM_S)/C_KM_S*100:+.3f}%\n")
print("\nWrote romer_immersions.csv, romer_all_events.csv, SUMMARY.txt")
