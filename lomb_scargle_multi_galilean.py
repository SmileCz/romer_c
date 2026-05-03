"""Lomb-Scargle periodogram on each Galilean's detrended eclipse residual.

For each of the four moons we plot LS power vs period and mark:
  - the moon's own orbital period (intrinsic)
  - the Sun-Jupiter line orientation period (4332 d, intrinsic to outer geometry)
  - the Sun's apparent return period as seen from Earth (365 d, observer-side)
  - the Sun-Earth-Jupiter synodic period (399 d, observer-side)

Goal: see whether each moon's residual is dominantly anchored to the Earth-side
periods (the same anchoring would survive across all moons) or to a moon-specific
or Laplace-aliased period (which would suggest the cross-moon difference comes
from intrinsic dynamics, not Earth).
"""
import pickle
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from astropy.timeseries import LombScargle

with open('/home/alan/claude/romer_c/multi_galilean_results.pkl', 'rb') as f:
    R = pickle.load(f)

plt.rcParams.update({
    'figure.facecolor':'white', 'axes.facecolor':'#f7f7f9',
    'savefig.dpi':220, 'savefig.bbox':'tight',
    'axes.titlesize':13, 'axes.titleweight':'bold',
    'axes.labelsize':12,
})

C_INTRINSIC = '#2c5b9a'
C_OBSERVER  = '#b8001f'
C_DATA      = '#c0612b'
C_NEUTRAL   = '#3a3a3a'

# Period markers (all 4 moons share Earth-side periods; intrinsic moon period varies)
OBSERVER_PERIODS = [
    (365.256, "Sun's return as seen from Earth"),
    (398.884, "Sun-Earth-Jupiter synodic"),
]

INTRINSIC_PERIODS = {
    'Io':       [(1.769137, 'Io intrinsic')],
    'Europa':   [(3.551181, 'Europa intrinsic')],
    'Ganymede': [(7.154553, 'Ganymede intrinsic')],
    'Callisto': [(16.689017,'Callisto intrinsic')],
}

# Laplace-resonance candidate frequencies (alias periods that might appear)
LAPLACE_PERIODS = [
    (3.526, 'Io-Europa beat'),
    (7.044, 'Europa-Ganymede beat'),
    (483.6, '4n_Io - 6n_Eur + 2n_Gan beat'),  # rough guess at long-period libration alias
]

results_pks = {}

fig, axes = plt.subplots(2, 2, figsize=(15, 10))

for ax, name in zip(axes.flat, ['Io','Europa','Ganymede','Callisto']):
    r = R[name]
    if r is None:
        ax.set_title(f'{name}: no eclipses in window')
        continue
    jd_arr = r['t_emits']
    resid  = r['resid']

    # Period range: from a bit above moon's orbital period up to ~1500 d
    P_min = max(2.0 * r['period_d'], 0.5)
    freqs = np.linspace(1/1500, 1/P_min, 30000)
    power = LombScargle(jd_arr, resid).power(freqs)
    periods = 1/freqs

    ax.fill_between(periods, power, 0, color=C_DATA, alpha=0.18)
    ax.plot(periods, power, color=C_DATA, linewidth=1.2)

    # Mark observer-side periods
    for P, lab in OBSERVER_PERIODS:
        if P > periods.min() and P < periods.max():
            ax.axvline(P, color=C_OBSERVER, linewidth=1.6, linestyle='--', alpha=0.85)
            ax.text(P*1.04, power.max()*0.92, f'{lab}\n{P:.1f} d',
                    color=C_OBSERVER, fontsize=9, fontweight='bold', va='top', ha='left')

    # Find peak in 200-1000 d band (where the synodic and longer terms live)
    band = (periods > 200) & (periods < 1000)
    if band.any():
        ip = np.argmax(power[band])
        P_pk = periods[band][ip]
        pwr_pk = power[band][ip]
    else:
        P_pk = pwr_pk = float('nan')
    results_pks[name] = (P_pk, pwr_pk)

    ax.scatter([P_pk], [pwr_pk], color='#000', s=100, zorder=6, edgecolor='white',
               linewidth=1.6, label=f'200–1000 d peak: {P_pk:.0f} d   pwr {pwr_pk:.2f}')

    ax.set_xscale('log')
    ax.set_xlim(periods.min(), periods.max())
    ax.set_xlabel('Period (days, log scale)')
    ax.set_ylabel('Lomb-Scargle power')
    ax.set_title(f'{name}   (N = {r["n_events"]}, std = {r["resid_std_s"]:.0f} s, '
                 f'corr(R,resid) = {r["corr"]:+.3f})')
    ax.legend(loc='upper left', fontsize=9)

fig.suptitle("Lomb-Scargle on each Galilean's detrended eclipse residual:  "
             "is the synodic period (~399 d) the dominant component for every moon?",
             fontsize=15, fontweight='bold')
fig.tight_layout()
fig.savefig('/home/alan/claude/romer_c/sync_K_periodograms_4moon.png')
plt.close(fig)

print("\nDominant peak in 200-1000 d band (per moon):")
for name, (P, pwr) in results_pks.items():
    print(f"  {name:<10}  P = {P:>6.1f} d   power = {pwr:.3f}")

import shutil
shutil.copy('/home/alan/claude/romer_c/sync_K_periodograms_4moon.png',
            '/home/alan/Documents/multi_2/Attachments/SyncResid_K_periodograms_4moon.png')
print("\nWrote sync_K_periodograms_4moon.png and copied to Attachments.")
