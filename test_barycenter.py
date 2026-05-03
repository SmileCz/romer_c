"""Re-fetch ephemeris with SS barycenter origin and check whether the Earth-year
signal in t_emit changes."""
from astroquery.jplhorizons import Horizons
import numpy as np
import pandas as pd
from scipy.optimize import brentq

AU_KM = 149_597_870.7
C_KM_S = 299_792.458
C_AU_D = C_KM_S * 86400.0 / AU_KM
R_JUP_AU = 71_492 / AU_KM
R_SUN_AU = 695_700 / AU_KM

EPOCHS = {'start':'2024-09-01','stop':'2025-09-01','step':'1h'}

print("Querying with BARYCENTER origin (@0)...")
e = Horizons(id='399', location='@0', epochs=EPOCHS).vectors(refplane='ecliptic')
j = Horizons(id='599', location='@0', epochs=EPOCHS).vectors(refplane='ecliptic')
s = Horizons(id='10',  location='@0', epochs=EPOCHS).vectors(refplane='ecliptic')
io_jc = Horizons(id='501', location='500@599', epochs=EPOCHS).vectors(refplane='ecliptic')

jd = np.array(e['datetime_jd'])
E = np.array([e['x'], e['y'], e['z']]).T
J = np.array([j['x'], j['y'], j['z']]).T
S = np.array([s['x'], s['y'], s['z']]).T
IJ = np.array([io_jc['x'], io_jc['y'], io_jc['z']]).T

def interp(arr, t):
    idx = int(np.searchsorted(jd, t) - 1); idx = max(0, min(idx, len(jd)-2))
    f = (t - jd[idx]) / (jd[idx+1] - jd[idx])
    return (1-f)*arr[idx] + f*arr[idx+1]

# Shadow geometry: now Sun direction is (S - J), not just -J
def in_shadow_arr(J_arr, IJ_arr, S_arr):
    rIJ = IJ_arr
    rJS = S_arr - J_arr   # Sun position relative to Jupiter
    n = np.linalg.norm(rJS, axis=1, keepdims=True)
    uJS = rJS / n
    al = np.einsum('ij,ij->i', rIJ, uJS)
    pe = np.linalg.norm(rIJ - al[:,None]*uJS, axis=1)
    beh = -al
    rum = R_JUP_AU - beh*(R_SUN_AU - R_JUP_AU) / n[:,0]
    return (beh > 0) & (pe < rum)

in_sh = in_shadow_arr(J, IJ, S)
diff = np.diff(in_sh.astype(int))
ingress_idx = np.where(diff == 1)[0]
print(f"Ingress events: {len(ingress_idx)}")

def shadow_signed(t):
    Ji = interp(J, t); Si = interp(S, t); IJi = interp(IJ, t)
    rIJ = IJi
    rJS = Si - Ji
    n = np.linalg.norm(rJS); uJS = rJS / n
    al = np.dot(rIJ, uJS); pe = np.linalg.norm(rIJ - al*uJS)
    beh = -al
    rum = R_JUP_AU - beh*(R_SUN_AU - R_JUP_AU) / n
    return rum - pe if beh > 0 else -1.0

t_emits = []
for i in ingress_idx:
    try:
        t_emits.append(brentq(shadow_signed, jd[i], jd[i+1]))
    except ValueError:
        pass
t_emits = np.array(t_emits)

# Linear period fit on t_emit, get residuals
n_arr = np.arange(len(t_emits)).astype(float)
t_emit_s = t_emits * 86400.0
P, T0 = np.polyfit(n_arr, t_emit_s, 1)
io_resid = t_emit_s - (T0 + P*n_arr)

# Compute R for correlation check
R_km_at_emit = np.array([np.linalg.norm(interp(J, t) - interp(E, t)) * AU_KM for t in t_emits])

corr = np.corrcoef(io_resid, R_km_at_emit)[0,1]
print(f"\n=== BARYCENTRIC origin test ===")
print(f"  io_resid span: {io_resid.max()-io_resid.min():.1f} s")
print(f"  io_resid std:  {io_resid.std():.1f} s")
print(f"  corr(io_resid, R): {corr:+.4f}")

# Compare with old heliocentric version
print(f"\n=== Heliocentric reference (from earlier diagnostic) ===")
print(f"  io_resid span: 345.7 s")
print(f"  io_resid std:  78.0 s")
print(f"  corr(io_resid, R): -0.5009")

print(f"\n=== Diff from heliocentric ===")
diff_span = (io_resid.max()-io_resid.min()) - 345.7
print(f"  Δspan: {diff_span:+.1f} s")
print(f"  Δstd:  {io_resid.std() - 78.0:+.1f} s")
print(f"  Δcorr: {corr - (-0.5009):+.4f}")

# Also: how big is Sun's barycentric wobble during this window?
sun_wobble_km = np.linalg.norm(S - S.mean(axis=0), axis=1) * AU_KM
print(f"\nSun barycentric wobble during window:")
print(f"  mean offset: {sun_wobble_km.mean():.0f} km   max: {sun_wobble_km.max():.0f} km")
print(f"  In AU: max {sun_wobble_km.max()/AU_KM:.6f} AU")
