"""Constrained 2-component fit: model io_resid as a sum of Earth's year (365.26 d)
and Sun-Earth-Jupiter synodic (398.88 d) sinusoids.  If the data is fully
described by this model, the 436 d Lomb-Scargle peak is just the unresolved sum.

For Io and Europa:
  1. Fit  resid ~ A_y sin(2π t/P_y) + B_y cos(2π t/P_y)
                + A_s sin(2π t/P_s) + B_s cos(2π t/P_s)
  2. Compute amplitudes  R_y = sqrt(A_y^2 + B_y^2),  R_s = sqrt(A_s^2 + B_s^2)
  3. Compute phases       phi_y = atan2(B_y, A_y),    phi_s = atan2(B_s, A_s)
  4. Compute fit residual.  Compare std before / after.
  5. Lomb-Scargle on the after-fit residual: is the 436 d peak gone?
  6. Check whether (R_y/R_s, phi_y - phi_s) lands in the "produces 436 d" region
     identified by superposition_test.py.
"""
import pickle
import numpy as np
import matplotlib.pyplot as plt
from astropy.timeseries import LombScargle

with open('/home/alan/claude/romer_c/multi_galilean_results.pkl', 'rb') as f:
    R = pickle.load(f)

P_YR  = 365.256
P_SYN = 398.884

def fit_2_component(t, resid):
    om_y = 2*np.pi / P_YR
    om_s = 2*np.pi / P_SYN
    A = np.column_stack([
        np.ones_like(t),
        np.sin(om_y*t), np.cos(om_y*t),
        np.sin(om_s*t), np.cos(om_s*t),
    ])
    coefs, *_ = np.linalg.lstsq(A, resid, rcond=None)
    fit  = A @ coefs
    res2 = resid - fit
    A_y, B_y = coefs[1], coefs[2]
    A_s, B_s = coefs[3], coefs[4]
    R_y = np.hypot(A_y, B_y); phi_y = np.arctan2(B_y, A_y)
    R_s = np.hypot(A_s, B_s); phi_s = np.arctan2(B_s, A_s)
    return dict(coefs=coefs, fit=fit, res2=res2,
                R_y=R_y, R_s=R_s, phi_y=phi_y, phi_s=phi_s)

freqs = np.linspace(1/1500, 1/3.5, 30000)
periods = 1/freqs
band = (periods > 200) & (periods < 1000)

fig, axes = plt.subplots(2, 2, figsize=(15, 10))

print(f"{'Moon':<10}  {'std_before':>10}  {'std_after':>9}  {'reduction':>10}  "
      f"{'R_yr':>7}  {'R_syn':>7}  {'R_yr/R_syn':>11}  {'phi_yr-phi_syn':>16}  "
      f"{'LS peak after (200-1000 d)':>28}")

for row, name in enumerate(['Io', 'Europa']):
    r = R[name]
    t  = r['t_emits']
    re = r['resid']
    fit = fit_2_component(t, re)

    pwr_before = LombScargle(t, re).power(freqs)
    pwr_after  = LombScargle(t, fit['res2']).power(freqs)
    pk_before  = periods[band][np.argmax(pwr_before[band])]
    pk_after   = periods[band][np.argmax(pwr_after[band])]
    pwr_pk_before = pwr_before[band][np.argmax(pwr_before[band])]
    pwr_pk_after  = pwr_after[band][np.argmax(pwr_after[band])]

    std_before = re.std()
    std_after  = fit['res2'].std()
    var_explained = 1 - (std_after/std_before)**2

    delta_phi = (fit['phi_y'] - fit['phi_s'] + np.pi) % (2*np.pi) - np.pi
    print(f"{name:<10}  {std_before:>10.1f}  {std_after:>9.1f}  "
          f"{1 - std_after/std_before:>9.1%}  {fit['R_y']:>7.1f}  {fit['R_s']:>7.1f}  "
          f"{fit['R_y']/fit['R_s']:>11.3f}  {delta_phi:>+16.4f}  "
          f"P={pk_after:>5.1f} d, pwr={pwr_pk_after:.3f}")

    # LEFT: time series, original + 2-comp fit overlaid
    ax = axes[row, 0]
    import pandas as pd
    dates = pd.to_datetime(t - 2440587.5, unit='D')
    ax.plot(dates, re, color='#c0612b', linewidth=1.2, label='detrended io_resid')
    ax.plot(dates, fit['fit'], color='#1a7a3a', linewidth=2.0, linestyle='--',
            label=f"2-component fit (365 d + 399 d)\nR_yr/R_syn = {fit['R_y']/fit['R_s']:.3f}, "
                  f"Δφ = {delta_phi:+.2f} rad")
    ax.plot(dates, fit['res2'], color='#5e3aa0', linewidth=1.0, alpha=0.7,
            label=f'after-fit residual (std {std_after:.0f} s)')
    ax.axhline(0, color='#888', linewidth=0.4)
    ax.set_title(f"{name}: 2-component fit  "
                 f"(std before {std_before:.0f} -> after {std_after:.0f}, "
                 f"variance reduced {var_explained:.0%})")
    ax.set_ylabel('residual (s)')
    ax.legend(loc='upper left', fontsize=9)

    # RIGHT: Lomb-Scargle before / after
    ax = axes[row, 1]
    ax.plot(periods, pwr_before, color='#c0612b', linewidth=1.4, label='before fit')
    ax.plot(periods, pwr_after,  color='#5e3aa0', linewidth=1.4, label='after fit')
    for P, lab, c in [(365.256, "Earth's year", '#1a7a3a'),
                      (398.884, "synodic", '#1a7a3a'),
                      (436.3,   '436 d (apparent)', '#b8001f')]:
        ax.axvline(P, color=c, linewidth=1.2, linestyle=':', alpha=0.7)
        ax.text(P*1.02, ax.get_ylim()[1]*0.85, f'{lab}\n{P:.0f} d',
                fontsize=8, color=c, va='top', ha='left')
    ax.set_xscale('log')
    ax.set_xlim(150, 1500)
    ax.set_xlabel('Period (days, log scale)')
    ax.set_ylabel('LS power')
    ax.set_title(f"{name}: LS before vs after subtracting (365 d + 399 d) sinusoids\n"
                 f"after-fit dominant peak: {pk_after:.0f} d (power {pwr_pk_after:.3f})")
    ax.legend(loc='upper right', fontsize=9)

fig.suptitle("Two-component fit test: is the apparent 436 d peak fully explained as "
             "Earth's year + Sun-Earth-Jupiter synodic?",
             fontsize=15, fontweight='bold')
fig.tight_layout()
fig.savefig('/home/alan/claude/romer_c/two_component_fit.png', dpi=180,
            bbox_inches='tight')
plt.close(fig)
print("\nWrote two_component_fit.png")
