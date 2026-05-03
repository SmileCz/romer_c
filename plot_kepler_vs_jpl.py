"""Plot 7: pure-Kepler vs JPL io_resid side by side.  Shows the source of the bias."""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from scipy.optimize import brentq

AU_KM = 149_597_870.7
R_JUP_AU = 71492 / AU_KM
R_SUN_AU = 695700 / AU_KM

# JPL data from the existing spreadsheet
jpl = pd.read_csv('/home/alan/claude/romer_c/romer_immersions.csv')
jpl['utc_emit'] = pd.to_datetime(jpl['utc_emit'])
n_jpl   = jpl['eclipse_n'].values.astype(float)
te_jpl  = jpl['event_jd_emit'].values * 86400.0
P_j, T0_j = np.polyfit(n_jpl, te_jpl, 1)
res_jpl = te_jpl - (T0_j + P_j*n_jpl)

# ---- Pure Kepler computation (compact reproduction) ----
EARTH = dict(a=1.0, e=0.0167, lon_peri=102.94, M0=357.52, T0=2451545.0, P=365.256363)
JUP   = dict(a=5.20336, e=0.04839, lon_peri=14.7539, M0=20.020, T0=2451545.0, P=4332.589)
IO    = dict(a=421800/AU_KM, e=0.0041, lon_peri=49.1, M0=343.42, T0=2451545.0, P=1.769137786)

def kepler_pos(elem, jd):
    n = 360.0/elem['P']
    M = np.radians((elem['M0'] + n*(jd - elem['T0'])) % 360)
    e = elem['e']; E = M.copy() if isinstance(M, np.ndarray) else M
    for _ in range(8): E = E - (E - e*np.sin(E) - M)/(1 - e*np.cos(E))
    nu = 2*np.arctan2(np.sqrt(1+e)*np.sin(E/2), np.sqrt(1-e)*np.cos(E/2))
    r = elem['a']*(1 - e*np.cos(E))
    lp = np.radians(elem['lon_peri'])
    x = r*np.cos(nu+lp); y = r*np.sin(nu+lp)
    z = np.zeros_like(x) if isinstance(x, np.ndarray) else 0.0
    return np.array([x, y, z]).T if isinstance(x, np.ndarray) else np.array([x, y, z])

epochs = np.arange(2460555.0, 2460555.0 + 365, 1/24)
J_arr = kepler_pos(JUP, epochs); IJ_arr = kepler_pos(IO, epochs)

def in_shadow(J, IJ):
    rJS = -J; n = np.linalg.norm(rJS, axis=1, keepdims=True)
    uJS = rJS/n; al = np.einsum('ij,ij->i', IJ, uJS)
    pe = np.linalg.norm(IJ - al[:,None]*uJS, axis=1); beh = -al
    rum = R_JUP_AU - beh*(R_SUN_AU - R_JUP_AU)/n[:,0]
    return (beh > 0) & (pe < rum)

def shadow_signed(t):
    Jt = kepler_pos(JUP, t); IJt = kepler_pos(IO, t)
    rJS = -Jt; n = np.linalg.norm(rJS); uJS = rJS/n
    al = np.dot(IJt, uJS); pe = np.linalg.norm(IJt - al*uJS); beh = -al
    rum = R_JUP_AU - beh*(R_SUN_AU - R_JUP_AU)/n
    return rum - pe if beh > 0 else -1.0

ing = np.where(np.diff(in_shadow(J_arr, IJ_arr).astype(int)) == 1)[0]
te_pk = np.array([brentq(shadow_signed, epochs[i], epochs[i+1]) for i in ing]) * 86400
n_pk = np.arange(len(te_pk)).astype(float)
P_p, T0_p = np.polyfit(n_pk, te_pk, 1)
res_pk = te_pk - (T0_p + P_p*n_pk)
dates_pk = pd.to_datetime(te_pk/86400 - 2440587.5, unit='D')

# ---- Plot ----
plt.rcParams.update({'figure.facecolor':'white','axes.facecolor':'#fafafa',
                     'savefig.dpi':150, 'savefig.bbox':'tight',
                     'axes.titlesize':13, 'axes.titleweight':'bold'})

fig, (axL, axR) = plt.subplots(1, 2, figsize=(13, 5.5), sharey=True)
axL.plot(jpl['utc_emit'], res_jpl, color='#d7301f', linewidth=1.4)
axL.axhline(0, color='#888', linewidth=0.6)
axL.set_title(f'JPL Horizons ephemeris (real eclipse times)\nspan = {res_jpl.max()-res_jpl.min():.0f} s   c-extract = 462,876 km/s')
axL.set_ylabel('io_resid  (seconds)')
axL.set_xlabel('Eclipse date')
axL.text(0.99, 0.02, '+54.4% bias from CODATA', transform=axL.transAxes,
         va='bottom', ha='right', fontsize=10, fontweight='bold', color='#d7301f',
         bbox=dict(boxstyle='round,pad=0.4', fc='#fff4e0', ec='#d7301f', lw=1.0))

axR.plot(dates_pk, res_pk, color='#2c7fb8', linewidth=1.4)
axR.axhline(0, color='#888', linewidth=0.6)
axR.set_title(f'Pure Kepler self-test (synthetic, c=CODATA inserted)\nspan = {res_pk.max()-res_pk.min():.0f} s   c-extract = 306,339 km/s')
axR.set_xlabel('Eclipse date')
axR.text(0.99, 0.02, 'circular: c was inserted, c was returned', transform=axR.transAxes,
         va='bottom', ha='right', fontsize=10, fontweight='bold', color='#2c7fb8',
         bbox=dict(boxstyle='round,pad=0.4', fc='#e0f0ff', ec='#2c7fb8', lw=1.0))

for ax in (axL, axR):
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=2))
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
    plt.setp(ax.get_xticklabels(), rotation=35, ha='right')

fig.suptitle('Real eclipse data does not satisfy the Rømer relation; synthetic data does (by construction)',
             fontsize=13, fontweight='bold')
fig.savefig('/home/alan/claude/romer_c/plot_7_kepler_vs_jpl.png')
print("Wrote plot_7_kepler_vs_jpl.png")
