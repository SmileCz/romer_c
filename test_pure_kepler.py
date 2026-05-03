"""Compute Io eclipse times using a pure Keplerian model — no JPL data.
If the Earth-year signal in io_resid disappears, JPL data was the source."""
import numpy as np
import pandas as pd
from scipy.optimize import brentq

AU_KM = 149_597_870.7
YEAR = 365.25

# Two-body Keplerian elements (mean values from textbook, no perturbations)
# Earth around Sun
EARTH = dict(a=1.0, e=0.0167, i=0.0, lon_peri=102.94, M0=357.52, T0=2451545.0, P=365.256363)
# Jupiter around Sun
JUP   = dict(a=5.20336, e=0.04839, i=1.305, lon_peri=14.7539, M0=20.020, T0=2451545.0, P=4332.589)
# Io around Jupiter (sidereal period 1.769137786 d)
IO    = dict(a=421800/AU_KM, e=0.0041, i=0.04, lon_peri=49.1, M0=343.42, T0=2451545.0, P=1.769137786)

R_JUP_AU = 71492 / AU_KM
R_SUN_AU = 695700 / AU_KM

def kepler_position(elem, jd):
    """Position in heliocentric ecliptic ignoring node (small inclinations).
    For two-body, we only need 2D orbit in the orbit plane, projected.
    Simplification: ignore node + inclination (introduces ~1% error but
    doesn't fake an Earth-year signal in jovicentric eclipses)."""
    n = 360.0 / elem['P']
    M = np.radians((elem['M0'] + n*(jd - elem['T0'])) % 360)
    e = elem['e']
    # Solve Kepler's equation E - e sin E = M
    E = M.copy() if isinstance(M, np.ndarray) else M
    for _ in range(8):
        E = E - (E - e*np.sin(E) - M)/(1 - e*np.cos(E))
    nu = 2*np.arctan2(np.sqrt(1+e)*np.sin(E/2), np.sqrt(1-e)*np.cos(E/2))
    r = elem['a']*(1 - e*np.cos(E))
    lon_peri_rad = np.radians(elem['lon_peri'])
    x = r*np.cos(nu + lon_peri_rad)
    y = r*np.sin(nu + lon_peri_rad)
    z = np.zeros_like(x) if isinstance(x, np.ndarray) else 0.0
    return np.array([x, y, z]).T if isinstance(x, np.ndarray) else np.array([x, y, z])

# Build hourly grid
EPOCHS = np.arange(2460555.0, 2460555.0 + 365, 1/24)  # 1 yr from Sep 1 2024 hourly
print(f"Building Kepler ephemeris for {len(EPOCHS)} hourly samples...")

E_arr = kepler_position(EARTH, EPOCHS)
J_arr = kepler_position(JUP, EPOCHS)
# Io heliocentric = Jupiter heliocentric + Io jovicentric (Io orbit around Jupiter)
IJ_arr = kepler_position(IO, EPOCHS)
I_arr = J_arr + IJ_arr

# Detect umbra ingress
def shadow_signed_arr(J, IJ):
    rIJ = IJ
    rJS = -J
    n = np.linalg.norm(rJS, axis=1, keepdims=True)
    uJS = rJS / n
    al = np.einsum('ij,ij->i', rIJ, uJS)
    pe = np.linalg.norm(rIJ - al[:,None]*uJS, axis=1)
    beh = -al
    rum = R_JUP_AU - beh*(R_SUN_AU - R_JUP_AU) / n[:,0]
    return (beh > 0) & (pe < rum)

in_sh = shadow_signed_arr(J_arr, IJ_arr)
diff = np.diff(in_sh.astype(int))
ingress_idx = np.where(diff == 1)[0]
print(f"Ingress events: {len(ingress_idx)}")

def shadow_signed(t):
    Jt = kepler_position(JUP, t)
    IJt = kepler_position(IO, t)
    rIJ = IJt
    rJS = -Jt
    n = np.linalg.norm(rJS); uJS = rJS / n
    al = np.dot(rIJ, uJS); pe = np.linalg.norm(rIJ - al*uJS)
    beh = -al
    rum = R_JUP_AU - beh*(R_SUN_AU - R_JUP_AU) / n
    return rum - pe if beh > 0 else -1.0

t_emits = []
for i in ingress_idx:
    try:
        t_emits.append(brentq(shadow_signed, EPOCHS[i], EPOCHS[i+1]))
    except ValueError:
        pass
t_emits = np.array(t_emits)

# Linear period fit + residual
n_arr = np.arange(len(t_emits)).astype(float)
t_emit_s = t_emits * 86400.0
P, T0 = np.polyfit(n_arr, t_emit_s, 1)
io_resid = t_emit_s - (T0 + P*n_arr)

# R for correlation check
R_km_at_emit = np.array([np.linalg.norm(kepler_position(JUP, t) - kepler_position(EARTH, t)) * AU_KM
                          for t in t_emits])
corr = np.corrcoef(io_resid, R_km_at_emit)[0,1]

print(f"\n=== PURE KEPLER (no JPL, no perturbations, no Galilean resonance) ===")
print(f"  io_resid span: {io_resid.max()-io_resid.min():.1f} s")
print(f"  io_resid std:  {io_resid.std():.1f} s")
print(f"  corr(io_resid, R): {corr:+.4f}")
print(f"  Period derived: {P/3600:.6f} h")

print(f"\n=== JPL reference (from earlier) ===")
print(f"  io_resid span: 345.7 s")
print(f"  io_resid std:  78.0 s")
print(f"  corr(io_resid, R): -0.5009")

# Now do c extraction on pure-Kepler synthetic dataset.
# t_obs = t_emit + R/c_TRUE (we feed in CODATA, then ask: does the joint fit recover it?)
C_TRUE = 299792.458
C_AU_D = C_TRUE * 86400.0 / AU_KM
def observed_time(t_emit):
    Ii = kepler_position(JUP, t_emit) + kepler_position(IO, t_emit)
    Ee = kepler_position(EARTH, t_emit)
    t_obs = t_emit + np.linalg.norm(Ii - Ee) / C_AU_D
    for _ in range(8):
        Ee = kepler_position(EARTH, t_obs)
        rng = np.linalg.norm(Ii - Ee)
        t_obs = t_emit + rng / C_AU_D
    return t_obs, np.linalg.norm(Ii - Ee)

t_obs_arr = []
R_arr = []
for t in t_emits:
    to, r = observed_time(t)
    t_obs_arr.append(to)
    R_arr.append(r * AU_KM)
t_obs_s = np.array(t_obs_arr) * 86400.0
R_km_arr = np.array(R_arr)

# Joint fit on intervals
interval = np.diff(t_obs_s)
dR = np.diff(R_km_arr)
A = np.column_stack([np.ones_like(interval), dR])
sol, *_ = np.linalg.lstsq(A, interval, rcond=None)
c_pk = 1.0 / sol[1]
print(f"\n=== Pure-Kepler c extraction (joint fit on intervals) ===")
print(f"  c estimate = {c_pk:,.1f} km/s")
print(f"  CODATA     = {C_TRUE:,.3f} km/s")
print(f"  error: {(c_pk-C_TRUE)/C_TRUE*100:+.3f}%")

# chi^2 scan
cs = np.linspace(150_000, 900_000, 1501)
def std_at(c):
    P_best = (interval - dR/c).mean()
    return (interval - P_best - dR/c).std()
stds = np.array([std_at(c) for c in cs])
i_min = np.argmin(stds)
print(f"  chi^2 minimum at c = {cs[i_min]:,.0f} km/s   (std {stds[i_min]:.4f} s)")
print(f"  std at CODATA: {std_at(C_TRUE):.4f} s")
