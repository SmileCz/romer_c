"""Export per-moon eclipse-event tables to CSV.

For each moon, writes one CSV with one row per detected eclipse:
  t_emit_JD    -- emission time in Julian Date (TDB) from JPL Horizons geometry
  t_emit_ISO   -- same instant as ISO8601 UTC
  R_km         -- Earth-Sat range at emission time, in km (geometric, no
                  light-time correction)
  resid_s      -- residual after constant-period linear subtraction, in seconds
                  (i.e. eclipse-time deviation from mean-motion model)

Window: 2023-01-01 to 2026-01-01 (3 yr), the same window used in the
release PDF v2.

Pipeline that produced these:
  1. JPL Horizons emit-time vectors fetched (DE441 + JUP365 + SAT441 kernels).
  2. Shadow eclipses detected by Sun-Parent-Satellite geometry (Earth NOT
     used in the detection).
  3. Linear period subtraction on event index: t_emit_s = T0 + P*n; resid_s = t_emit_s - (T0 + P*n).
  4. R_km computed at each emit time from interpolated Earth and Sat positions.

These CSVs are the same data the project's headline cross-moon dispersion
and Earth-frame extraction results are derived from. Anyone with the file
can reproduce the full pipeline downstream (polynomial detrend, slope-to-c,
Lomb-Scargle, two-component fit).
"""
import pickle
from pathlib import Path
from astropy.time import Time
import numpy as np

ROOT = Path('/home/alan/claude/romer_c')
SRC  = ROOT / 'multi_planet_results.pkl'
OUT  = ROOT / 'release_2026' / 'data'
OUT.mkdir(exist_ok=True, parents=True)

MOONS = ['Jupiter/Io', 'Jupiter/Europa', 'Jupiter/Ganymede', 'Jupiter/Callisto',
         'Saturn/Rhea', 'Saturn/Titan']

with open(SRC, 'rb') as f:
    R = pickle.load(f)

print(f'{"Moon":<20s} {"N":>5s}  {"Period (d)":>12s}  {"resid std (s)":>14s}  {"c_implied (km/s)":>18s}')
print('-' * 78)
for key in MOONS:
    d = R[key]
    if d is None:
        print(f'{key:<20s}  no data')
        continue
    t = np.asarray(d['t_emits'])
    rkm = np.asarray(d['R_km'])
    resid = np.asarray(d['resid'])
    iso = Time(t, format='jd', scale='tdb').utc.iso

    fn = OUT / f'{key.replace("/", "_")}_3yr.csv'
    with open(fn, 'w') as out:
        out.write('t_emit_JD,t_emit_ISO_UTC,R_km,resid_s\n')
        for jd, t_iso, R_k, rs in zip(t, iso, rkm, resid):
            out.write(f'{jd:.8f},{t_iso},{R_k:.3f},{rs:.6f}\n')
    print(f'{key:<20s} {len(t):>5d}  {float(d["period_d"]):>12.6f}  '
          f'{float(d["resid_std"]):>14.3f}  {float(d["c_implied"]):>+18,.0f}')

print(f'\nWrote CSVs to {OUT}')
