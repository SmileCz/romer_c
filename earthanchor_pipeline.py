"""Re-fetch 3 years of ephemeris, detect Io eclipses, compute residual after
constant-period fit, save the dataset for the Earth-Anchored Signals report."""
from astroquery.jplhorizons import Horizons
import numpy as np
import pandas as pd
from scipy.optimize import brentq

AU_KM = 149_597_870.7
R_JUP_AU = 71_492 / AU_KM
R_SUN_AU = 695_700 / AU_KM

EPOCHS = {'start': '2023-01-01', 'stop': '2026-01-01', 'step': '1h'}
OUT = '/home/alan/claude/romer_c/earthanchor_3y.csv'

print("Fetching Earth, Jupiter, Io vectors over 3 years...")
e = Horizons(id='399', location='@10', epochs=EPOCHS).vectors(refplane='ecliptic')
j = Horizons(id='599', location='@10', epochs=EPOCHS).vectors(refplane='ecliptic')
io = Horizons(id='501', location='500@599', epochs=EPOCHS).vectors(refplane='ecliptic')
jd = np.array(e['datetime_jd'])
E = np.array([e['x'], e['y'], e['z']]).T
J = np.array([j['x'], j['y'], j['z']]).T
IJ = np.array([io['x'], io['y'], io['z']]).T
print(f"  {len(jd)} hourly samples per body")

def interp(arr, t):
    idx = int(np.searchsorted(jd, t) - 1); idx = max(0, min(idx, len(jd)-2))
    f = (t - jd[idx]) / (jd[idx+1] - jd[idx])
    return (1-f)*arr[idx] + f*arr[idx+1]

# Detect umbra ingress
r_JS = -J
r_JS_n = np.linalg.norm(r_JS, axis=1, keepdims=True)
u_JS = r_JS / r_JS_n
along = np.einsum('ij,ij->i', IJ, u_JS)
perp  = np.linalg.norm(IJ - along[:,None]*u_JS, axis=1)
behind = -along
r_umbra = R_JUP_AU - behind*(R_SUN_AU - R_JUP_AU) / r_JS_n[:,0]
in_sh = (behind > 0) & (perp < r_umbra)

ingress_idx = np.where(np.diff(in_sh.astype(int)) == 1)[0]
print(f"  Ingress events: {len(ingress_idx)}")

def shadow_signed(t):
    Ji = interp(J, t); IJi = interp(IJ, t)
    rJS = -Ji; n = np.linalg.norm(rJS); uJS = rJS/n
    al = np.dot(IJi, uJS); pe = np.linalg.norm(IJi - al*uJS); beh = -al
    rum = R_JUP_AU - beh*(R_SUN_AU - R_JUP_AU)/n
    return rum - pe if beh > 0 else -1.0

t_emits = []
for i in ingress_idx:
    try: t_emits.append(brentq(shadow_signed, jd[i], jd[i+1]))
    except ValueError: pass
t_emits = np.array(t_emits)
print(f"  Refined: {len(t_emits)} events")

# Earth-Io range at each event (no light-time iteration; we just want geometry)
R_km = np.array([np.linalg.norm(interp(IJ, t) + interp(J, t) - interp(E, t)) * AU_KM
                  for t in t_emits])

# Constant-period fit on t_emit (jovicentric: Earth not in this calculation)
n_arr  = np.arange(len(t_emits)).astype(float)
t_emit_s = t_emits * 86400.0
P_s, T0_s = np.polyfit(n_arr, t_emit_s, 1)
io_resid = t_emit_s - (T0_s + P_s*n_arr)

# Earth heliocentric longitude (for phase analysis)
earth_lon = np.array([np.degrees(np.arctan2(interp(E, t)[1], interp(E, t)[0])) for t in t_emits])
earth_lon = (earth_lon + 360) % 360

df = pd.DataFrame({
    'eclipse_n': n_arr.astype(int),
    'jd_emit': t_emits,
    'utc_emit': pd.to_datetime(t_emits - 2440587.5, unit='D'),
    'earth_io_AU': R_km / AU_KM,
    'earth_io_km': R_km,
    'io_resid_s': io_resid,
    'earth_helio_lon_deg': earth_lon,
})
df.to_csv(OUT, index=False)
print(f"\nSaved {len(df)} events to {OUT}")
print(f"  io_resid span: {io_resid.max()-io_resid.min():.1f} s")
print(f"  io_resid std:  {io_resid.std():.1f} s")
print(f"  Period fitted: {P_s/86400:.7f} d  ({P_s/3600:.6f} h)")
