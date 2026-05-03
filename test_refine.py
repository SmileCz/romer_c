"""Refine the n=0 immersion at 1-min resolution and compare to my hourly result."""
from astroquery.jplhorizons import Horizons
from astropy.time import Time
import numpy as np

AU = 149597870.7
R_JUP_AU = 71492 / AU
R_SUN_AU = 695700 / AU

ep = {'start': '2024-12-08 05:30', 'stop': '2024-12-08 07:00', 'step': '1m'}
io_jc = Horizons(id='501', location='500@599', epochs=ep).vectors(refplane='ecliptic')
jup   = Horizons(id='599', location='@10',     epochs=ep).vectors(refplane='ecliptic')

jd = np.array(io_jc['datetime_jd'])
IJ = np.array([io_jc['x'], io_jc['y'], io_jc['z']]).T
J  = np.array([jup['x'],   jup['y'],   jup['z']]).T

def shadow_signed(i):
    rIJ = IJ[i]; rJS = -J[i]
    n = np.linalg.norm(rJS); uJS = rJS / n
    al = rIJ @ uJS
    pe = np.linalg.norm(rIJ - al * uJS)
    beh = -al
    rum = R_JUP_AU - beh * (R_SUN_AU - R_JUP_AU) / n
    return rum - pe if beh > 0 else -1.0

vals = [shadow_signed(i) for i in range(len(jd))]
for i in range(len(vals) - 1):
    if vals[i] < 0 and vals[i + 1] > 0:
        # Linear interpolation
        t_in = jd[i] + (jd[i + 1] - jd[i]) * (-vals[i] / (vals[i + 1] - vals[i]))
        ts = io_jc['datetime_str'][i]
        print(f"1-min ingress between {ts} and {io_jc['datetime_str'][i+1]}")
        print(f"  Interp JD: {t_in:.8f}")
        print(f"  UTC: {Time(t_in, format='jd', scale='utc').iso}")
        break

# Compare to hourly value
import pandas as pd
df = pd.read_csv('/home/alan/claude/romer_c/romer_immersions.csv')
n0 = df.iloc[0]
print(f"\n1-h pipeline n=0 t_emit JD: {n0['event_jd_emit']:.8f}")
print(f"  UTC: {n0['utc_emit']}")
print(f"\nDifference: {(n0['event_jd_emit'] - t_in) * 86400:.2f} seconds")
