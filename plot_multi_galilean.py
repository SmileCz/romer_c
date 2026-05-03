"""Comparison plot for the four Galileans.  Reads multi_galilean_results.pkl."""
import pickle
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import pandas as pd

with open('/home/alan/claude/romer_c/multi_galilean_results.pkl', 'rb') as f:
    R = pickle.load(f)

C_TRUE = 299_792.458
plt.rcParams.update({
    'figure.facecolor': 'white', 'axes.facecolor': '#f7f7f9',
    'savefig.dpi': 220, 'savefig.bbox': 'tight',
    'axes.titlesize': 14, 'axes.titleweight': 'bold',
    'axes.labelsize': 12,
})

C_DATA = '#c0612b'
C_RANGE = '#2c7fb8'
C_NEUTRAL = '#3a3a3a'

fig, axes = plt.subplots(2, 2, figsize=(15, 9.5))

for ax, name in zip(axes.flat, ['Io', 'Europa', 'Ganymede', 'Callisto']):
    r = R[name]
    if r is None:
        ax.set_title(f'{name}: no eclipses in window')
        continue
    dates = pd.to_datetime(r['t_emits'] - 2440587.5, unit='D')
    ax.plot(dates, r['resid'], color=C_DATA, linewidth=1.2, marker='.', markersize=3)
    ax.axhline(0, color=C_NEUTRAL, linewidth=0.5, alpha=0.5)

    ax2 = ax.twinx()
    ax2.plot(dates, r['R_km'] / 1e6, color=C_RANGE, linewidth=1.2, alpha=0.7)
    ax2.set_ylabel('Earth-sat range (×10⁶ km)', color=C_RANGE, fontsize=10)
    ax2.tick_params(axis='y', labelcolor=C_RANGE, labelsize=9)
    ax2.grid(False)

    # title with derived c
    if r['c_implied'] < 0:
        c_str = f"c_implied = {r['c_implied']:+,.0f} km/s (unphysical)"
    else:
        c_str = f"c_implied = {r['c_implied']:,.0f} km/s"
    ax.set_title(
        f"{name}   N={r['n_events']}, P={r['period_d']:.3f} d, "
        f"std={r['resid_std_s']:.0f} s\n"
        f"corr(R,resid) = {r['corr']:+.3f}    {c_str}",
        fontsize=12,
    )
    ax.set_ylabel('Detrended resid (s)', color=C_DATA, fontsize=10)
    ax.tick_params(axis='y', labelcolor=C_DATA, labelsize=9)
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=6))
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
    plt.setp(ax.get_xticklabels(), rotation=30, ha='right', fontsize=9)

fig.suptitle(
    'Earth-Jupiter synodic-residual cross-check across all four Galilean moons:\n'
    'a single universal c_implied does NOT fit the four moons',
    fontsize=15, fontweight='bold',
)
fig.tight_layout()
fig.savefig('/home/alan/claude/romer_c/sync_I_multi_galilean.png')
plt.close(fig)

# Also a c_implied bar chart
fig, ax = plt.subplots(figsize=(11, 5))
names = ['Io', 'Europa', 'Ganymede', 'Callisto']
cs = [R[n]['c_implied'] if R[n] is not None else 0 for n in names]
colors = ['#2c5b9a', '#b8001f', '#e09000', '#5e3aa0']
bars = ax.barh(names, cs, color=colors, edgecolor='black', linewidth=1.0, height=0.55)
ax.axvline(C_TRUE, color='#1a7a3a', linewidth=2.0, linestyle='--', label=f'CODATA c = {C_TRUE:,.0f} km/s')
ax.axvline(460005, color='#999', linewidth=1.5, linestyle=':', label='Io c_implied (460,005)')
ax.set_xlabel('c_implied  (km/s)')
ax.set_title('Per-moon c_implied recovered from light-time linear regression — does NOT match across moons')
for bar, c in zip(bars, cs):
    ax.text(c + (max(cs) - min(cs)) * 0.02 if c >= 0 else c - (max(cs) - min(cs)) * 0.02,
            bar.get_y() + bar.get_height() / 2,
            f'{c:+,.0f}', va='center',
            ha='left' if c >= 0 else 'right',
            fontsize=11, fontweight='bold')
ax.legend(loc='lower right')
ax.grid(axis='x', alpha=0.4)
fig.savefig('/home/alan/claude/romer_c/sync_J_c_per_moon.png')
plt.close(fig)

import shutil
ATT = '/home/alan/Documents/multi_2/Attachments'
shutil.copy('/home/alan/claude/romer_c/sync_I_multi_galilean.png',
            f'{ATT}/SyncResid_I_multi_galilean.png')
shutil.copy('/home/alan/claude/romer_c/sync_J_c_per_moon.png',
            f'{ATT}/SyncResid_J_c_per_moon.png')
print("Wrote sync_I_multi_galilean.png, sync_J_c_per_moon.png and copied to Attachments.")
