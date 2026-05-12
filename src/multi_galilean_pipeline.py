"""Run the synodic-residual extraction for all four Galilean moons.

For each satellite:
  1. Fetch hourly heliocentric vectors for the satellite (rel. Jupiter) 2023-2026.
  2. Detect umbra ingress events from Sun-Jupiter-Sat geometry only.
  3. Fit constant orbital period and slow polynomial drift.
  4. Linear regression of detrended residual vs detrended Earth-Sat range.
  5. Recover c_implied from the slope.

Earth and Jupiter vectors are fetched once and shared.
"""
from astroquery.jplhorizons import Horizons
import numpy as np
import pandas as pd
from scipy.optimize import brentq
from pathlib import Path

AU_KM    = 149_597_870.7
C_TRUE   = 299_792.458
R_JUP_AU = 71_492 / AU_KM
R_SUN_AU = 695_700 / AU_KM

EPOCHS = {'start': '2023-01-01', 'stop': '2026-01-01', 'step': '1h'}

SATS = {
    'Io':       '501',
    'Europa':   '502',
    'Ganymede': '503',
    'Callisto': '504',
}

print("Fetching Earth + Jupiter (shared across all sats)...")
e = Horizons(id='399', location='@10', epochs=EPOCHS).vectors(refplane='ecliptic')
j = Horizons(id='599', location='@10', epochs=EPOCHS).vectors(refplane='ecliptic')
jd = np.array(e['datetime_jd'])
E  = np.array([e['x'], e['y'], e['z']]).T
J  = np.array([j['x'], j['y'], j['z']]).T
print(f"  {len(jd)} samples")

def interp(arr, t):
    idx = int(np.searchsorted(jd, t) - 1); idx = max(0, min(idx, len(jd)-2))
    f = (t - jd[idx]) / (jd[idx+1] - jd[idx])
    return (1 - f) * arr[idx] + f * arr[idx+1]

def detect_eclipses(IJ):
    r_JS = -J
    r_JS_n = np.linalg.norm(r_JS, axis=1, keepdims=True)
    u_JS = r_JS / r_JS_n
    along = np.einsum('ij,ij->i', IJ, u_JS)
    perp  = np.linalg.norm(IJ - along[:, None] * u_JS, axis=1)
    behind = -along
    r_umbra = R_JUP_AU - behind * (R_SUN_AU - R_JUP_AU) / r_JS_n[:, 0]
    in_sh = (behind > 0) & (perp < r_umbra)
    return np.where(np.diff(in_sh.astype(int)) == 1)[0]

def shadow_signed_factory(IJ):
    def f(t):
        Ji = interp(J, t); IJi = interp(IJ, t)
        rJS = -Ji; n = np.linalg.norm(rJS); uJS = rJS / n
        al = np.dot(IJi, uJS); pe = np.linalg.norm(IJi - al * uJS); beh = -al
        rum = R_JUP_AU - beh * (R_SUN_AU - R_JUP_AU) / n
        return rum - pe if beh > 0 else -1.0
    return f

results = {}
for name, hid in SATS.items():
    print(f"\n--- {name} (Horizons id {hid}) ---")
    s = Horizons(id=hid, location='500@599', epochs=EPOCHS).vectors(refplane='ecliptic')
    IJ = np.array([s['x'], s['y'], s['z']]).T
    ing = detect_eclipses(IJ)
    print(f"  ingress candidates: {len(ing)}")
    if len(ing) == 0:
        print(f"  no eclipses detected for {name} in this window — skipping")
        results[name] = None
        continue
    sf = shadow_signed_factory(IJ)
    t_emits = []
    for i in ing:
        try:
            t_emits.append(brentq(sf, jd[i], jd[i+1]))
        except ValueError:
            pass
    t_emits = np.array(t_emits)
    print(f"  refined events:     {len(t_emits)}")

    R_km = np.array([np.linalg.norm(interp(IJ, t) + interp(J, t) - interp(E, t)) * AU_KM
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

    print(f"  fitted period:      {P_s/86400:.6f} d")
    print(f"  resid raw span:     {resid_raw.max() - resid_raw.min():.1f} s")
    print(f"  resid detrended std:{resid.std():.1f} s")
    print(f"  linear fit slope b: {b:+.4e} s/km")
    print(f"  c_implied:          {c_impl:>10,.0f} km/s")
    print(f"  corr(R, resid):     {corr:+.3f}")

    results[name] = dict(
        n_events=len(t_emits), period_d=P_s/86400,
        resid_span_s=resid_raw.max() - resid_raw.min(),
        resid_std_s=resid.std(), slope_b=b,
        c_implied=c_impl, corr=corr,
        t_emits=t_emits, resid=resid, R_km=R_km, R_detr=R_detr,
    )

# Summary table
print("\n" + "="*78)
print("SUMMARY across the four Galileans")
print("="*78)
print(f"{'Moon':<10}  {'events':>7}  {'P_orb (d)':>10}  {'std (s)':>8}  "
      f"{'slope b (s/km)':>16}  {'c_implied (km/s)':>17}  {'corr':>6}")
for name, r in results.items():
    if r is None:
        print(f"{name:<10}  {'-- no eclipses in window --':>60}")
    else:
        print(f"{name:<10}  {r['n_events']:>7d}  {r['period_d']:>10.4f}  "
              f"{r['resid_std_s']:>8.1f}  {r['slope_b']:>+16.4e}  "
              f"{r['c_implied']:>17,.0f}  {r['corr']:>+6.3f}")

# Save consolidated results
import pickle
out_path = Path(__file__).resolve().parents[1] / 'results' / 'multi_galilean_results.pkl'
out_path.parent.mkdir(parents=True, exist_ok=True)
with out_path.open('wb') as f:
    pickle.dump(results, f)
print(f"\nSaved results to {out_path}")
