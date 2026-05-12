"""Generalised synodic-residual extraction across multiple planet/moon systems.

Runs the same pipeline as multi_galilean_pipeline.py but parameterised on parent
planet so it can also process Saturn's and Mars's moons.

For each (parent, satellite):
  1. Fetch hourly heliocentric vectors for the satellite (rel. parent).
  2. Detect umbra ingress events from Sun-Parent-Sat geometry.
  3. Fit constant orbital period and slow polynomial drift.
  4. Linear regression of detrended residual vs detrended Earth-Sat range.
  5. Recover c_implied from the slope.
  6. Lomb-Scargle peak in 200-1000 d band.

Outputs: pickle of all results, comparison plots.
"""
from astroquery.jplhorizons import Horizons
import numpy as np
import pandas as pd
import pickle
from scipy.optimize import brentq
from astropy.timeseries import LombScargle
from pathlib import Path

AU_KM   = 149_597_870.7
C_TRUE  = 299_792.458
R_SUN_KM = 695_700.0
R_SUN_AU = R_SUN_KM / AU_KM

EPOCHS = {'start': '2023-01-01', 'stop': '2026-01-01', 'step': '1h'}

PARENTS = {
    'Mars':    {'id': '499', 'R_km': 3_389.5,
                'sats': [('Phobos', '401'), ('Deimos', '402')]},
    'Jupiter': {'id': '599', 'R_km': 71_492,
                'sats': [('Io',     '501'), ('Europa', '502'),
                         ('Ganymede','503'), ('Callisto','504')]},
    'Saturn':  {'id': '699', 'R_km': 58_232,
                'sats': [('Tethys', '603'), ('Dione',  '604'),
                         ('Rhea',   '605'), ('Titan',  '606'),
                         ('Iapetus','608')]},
}

# ---- shared: Earth ----
print("Fetching Earth (shared)...")
e = Horizons(id='399', location='@10', epochs=EPOCHS).vectors(refplane='ecliptic')
jd = np.array(e['datetime_jd'])
E  = np.array([e['x'], e['y'], e['z']]).T
print(f"  {len(jd)} samples")

def interp_factory(jd):
    def interp(arr, t):
        idx = int(np.searchsorted(jd, t) - 1); idx = max(0, min(idx, len(jd)-2))
        f = (t - jd[idx]) / (jd[idx+1] - jd[idx])
        return (1 - f) * arr[idx] + f * arr[idx+1]
    return interp
interp = interp_factory(jd)

def process(parent_name, parent_id, R_par_km, sat_name, sat_id, J_vec):
    print(f"\n  --- {parent_name} / {sat_name}  (id {sat_id}) ---")
    R_par_AU = R_par_km / AU_KM
    s = Horizons(id=sat_id, location=f'500@{parent_id}', epochs=EPOCHS).vectors(refplane='ecliptic')
    IJ = np.array([s['x'], s['y'], s['z']]).T
    # Shadow detection: Sun-Parent-Sat geometry (no Earth)
    r_PS = -J_vec
    r_PS_n = np.linalg.norm(r_PS, axis=1, keepdims=True)
    u_PS = r_PS / r_PS_n
    along = np.einsum('ij,ij->i', IJ, u_PS)
    perp  = np.linalg.norm(IJ - along[:, None] * u_PS, axis=1)
    behind = -along
    r_umbra = R_par_AU - behind * (R_SUN_AU - R_par_AU) / r_PS_n[:, 0]
    in_sh = (behind > 0) & (perp < r_umbra)
    ing = np.where(np.diff(in_sh.astype(int)) == 1)[0]
    print(f"    ingress candidates: {len(ing)}")
    if len(ing) == 0:
        return None

    def shadow_signed(t):
        Ji = interp(J_vec, t); IJi = interp(IJ, t)
        rJS = -Ji; n = np.linalg.norm(rJS); uJS = rJS / n
        al = np.dot(IJi, uJS); pe = np.linalg.norm(IJi - al * uJS); beh = -al
        rum = R_par_AU - beh * (R_SUN_AU - R_par_AU) / n
        return rum - pe if beh > 0 else -1.0

    t_emits = []
    for i in ing:
        try:
            t_emits.append(brentq(shadow_signed, jd[i], jd[i+1]))
        except ValueError:
            pass
    t_emits = np.array(t_emits)
    if len(t_emits) < 5:
        print(f"    too few refined events ({len(t_emits)}) — skipping")
        return None

    R_km = np.array([np.linalg.norm(interp(IJ, t) + interp(J_vec, t) - interp(E, t)) * AU_KM
                     for t in t_emits])
    n_arr = np.arange(len(t_emits)).astype(float)
    t_emit_s = t_emits * 86400.0
    P_s, T0_s = np.polyfit(n_arr, t_emit_s, 1)
    resid_raw = t_emit_s - (T0_s + P_s * n_arr)
    t_d = t_emits - t_emits[0]
    poly_resid = np.polyfit(t_d, resid_raw, deg=2)
    resid = resid_raw - np.polyval(poly_resid, t_d)
    poly_R = np.polyfit(t_d, R_km, deg=2)
    R_detr = R_km - np.polyval(poly_R, t_d)

    b, a = np.polyfit(R_detr, resid, 1)
    c_impl = 1.0 / (1.0 / C_TRUE + b)
    corr = np.corrcoef(R_detr, resid)[0, 1]

    # Lomb-Scargle, peak in 200-1000 d
    P_min = max(2.0 * P_s/86400, 0.5)
    freqs = np.linspace(1/1500, 1/P_min, 30000)
    power = LombScargle(t_emits, resid).power(freqs)
    periods = 1/freqs
    band = (periods > 200) & (periods < 1000)
    if band.any():
        ip = np.argmax(power[band])
        P_pk = periods[band][ip]; pwr_pk = power[band][ip]
    else:
        P_pk = pwr_pk = float('nan')

    print(f"    refined: {len(t_emits)}   P_orb = {P_s/86400:.4f} d   "
          f"std = {resid.std():.1f} s")
    print(f"    slope b = {b:+.4e} s/km   c_impl = {c_impl:+,.0f} km/s   "
          f"corr = {corr:+.3f}")
    print(f"    LS peak in 200-1000 d band:  P = {P_pk:.1f} d   power = {pwr_pk:.3f}")

    return dict(parent=parent_name, sat=sat_name, n_events=len(t_emits),
                period_d=P_s/86400, resid_std=resid.std(),
                slope_b=b, c_implied=c_impl, corr=corr,
                ls_peak_d=P_pk, ls_peak_pwr=pwr_pk,
                t_emits=t_emits, resid=resid, R_km=R_km)

# ---- run all ----
all_results = {}
for parent_name, info in PARENTS.items():
    print(f"\nFetching {parent_name} body vectors...")
    p = Horizons(id=info['id'], location='@10', epochs=EPOCHS).vectors(refplane='ecliptic')
    J = np.array([p['x'], p['y'], p['z']]).T
    for sat_name, sat_id in info['sats']:
        key = f'{parent_name}/{sat_name}'
        all_results[key] = process(parent_name, info['id'], info['R_km'],
                                   sat_name, sat_id, J)

# ---- summary ----
print("\n" + "="*94)
print("SUMMARY across all (parent, satellite) systems")
print("="*94)
print(f"{'System':<22} {'N':>5} {'P_orb (d)':>10} {'std (s)':>8} "
      f"{'corr':>6} {'c_impl (km/s)':>14} {'LS peak (d)':>12} {'pwr':>6}")
for key, r in all_results.items():
    if r is None:
        print(f"{key:<22}  -- no eclipses or too few events --")
    else:
        print(f"{key:<22} {r['n_events']:>5d} {r['period_d']:>10.4f} "
              f"{r['resid_std']:>8.1f} {r['corr']:>+6.3f} "
              f"{r['c_implied']:>+14,.0f} {r['ls_peak_d']:>12.1f} "
              f"{r['ls_peak_pwr']:>6.3f}")

out_path = Path(__file__).resolve().parents[1] / 'results' / 'multi_planet_results.pkl'
out_path.parent.mkdir(parents=True, exist_ok=True)
with out_path.open('wb') as f:
    pickle.dump(all_results, f)
print(f"\nSaved: {out_path}")
