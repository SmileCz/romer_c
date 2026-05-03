"""Comparison plot across all systems in multi_planet_results.pkl."""
import pickle
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import pandas as pd
from astropy.timeseries import LombScargle

with open('/home/alan/claude/romer_c/multi_planet_results.pkl', 'rb') as f:
    R = pickle.load(f)

C_TRUE = 299_792.458

plt.rcParams.update({
    'figure.facecolor':'white', 'axes.facecolor':'#f7f7f9',
    'savefig.dpi':220, 'savefig.bbox':'tight',
    'axes.titlesize':14, 'axes.titleweight':'bold',
})

# Filter to usable moons (residual std < 5000 s, at least 50 events)
USABLE = {k: v for k, v in R.items()
          if v is not None and v['resid_std'] < 5000 and v['n_events'] >= 20}

print("Usable moons:", list(USABLE.keys()))

# ---- Plot 1: c_implied across all usable moons ----
parent_color = {'Mars':'#c43c00', 'Jupiter':'#2c5b9a', 'Saturn':'#a36400'}
labels, cs, colors, syns = [], [], [], []
for k, r in USABLE.items():
    parent = r['parent']
    labels.append(f"{parent}/{r['sat']}")
    cs.append(r['c_implied'])
    colors.append(parent_color[parent])
    syns.append(r['ls_peak_d'])

fig, ax = plt.subplots(figsize=(13, 6))
y = np.arange(len(labels))
bars = ax.barh(y, cs, color=colors, edgecolor='black', linewidth=1.0, height=0.6)
ax.axvline(C_TRUE, color='#1a7a3a', linewidth=2.0, linestyle='--',
           label=f'CODATA c = {C_TRUE:,.0f} km/s')
ax.set_yticks(y); ax.set_yticklabels(labels, fontsize=11)
ax.invert_yaxis()
ax.set_xlabel('c_implied  (km/s)')
ax.set_title('c_implied recovered from light-time linear regression  '
             '— per moon, per parent system')
for bar, v in zip(bars, cs):
    span = max(cs) - min(cs)
    off = span * 0.015 if v >= 0 else -span * 0.015
    ax.text(v + off, bar.get_y() + bar.get_height()/2, f'{v:+,.0f}',
            va='center', ha='left' if v >= 0 else 'right',
            fontsize=10, fontweight='bold')
# legend by parent
from matplotlib.patches import Patch
legend_handles = [Patch(facecolor=parent_color[p], label=p) for p in parent_color]
legend_handles.append(plt.Line2D([0],[0], color='#1a7a3a', linestyle='--',
                                  linewidth=2, label='CODATA c'))
ax.legend(handles=legend_handles, loc='lower right')
ax.grid(axis='x', alpha=0.3)
fig.savefig('/home/alan/claude/romer_c/sync_L_c_per_moon_3systems.png')
plt.close(fig)

# ---- Plot 2: LS peak period per moon (with parent's synodic marked) ----
SYNODIC = {'Mars': 779.94, 'Jupiter': 398.88, 'Saturn': 378.09}

fig, ax = plt.subplots(figsize=(13, 6))
parents_ordered = ['Mars', 'Jupiter', 'Saturn']
labs2, peaks, pwrs, par2 = [], [], [], []
for k, r in USABLE.items():
    labs2.append(f"{r['parent']}/{r['sat']}")
    peaks.append(r['ls_peak_d'])
    pwrs.append(r['ls_peak_pwr'])
    par2.append(r['parent'])
y2 = np.arange(len(labs2))
sizes = [pwr*900 + 50 for pwr in pwrs]
clrs = [parent_color[p] for p in par2]
ax.scatter(peaks, y2, s=sizes, c=clrs, edgecolor='black', linewidth=1.0, zorder=3)
for x, yi, p in zip(peaks, y2, pwrs):
    ax.text(x, yi-0.18, f'{x:.0f} d  (pwr {p:.2f})',
            ha='center', va='top', fontsize=9, fontweight='bold')
# vertical lines for each parent's synodic
for parent, syn in SYNODIC.items():
    ax.axvline(syn, color=parent_color[parent], linewidth=1.6, linestyle=':',
               alpha=0.7, label=f'{parent}-Earth synodic ({syn:.0f} d)')
ax.axvline(365.25, color='#888', linewidth=1.4, linestyle='--', alpha=0.7,
           label="Earth's year (365 d)")
ax.set_yticks(y2); ax.set_yticklabels(labs2, fontsize=11)
ax.invert_yaxis()
ax.set_xscale('log')
ax.set_xlabel('Lomb-Scargle peak period in 200–1000 d band  (days, log scale)')
ax.set_title("Where the dominant residual period sits, per moon, "
             "vs each parent's Earth-synodic period")
ax.set_xlim(150, 1100)
ax.legend(loc='upper right', fontsize=9)
ax.grid(axis='x', alpha=0.3)
fig.savefig('/home/alan/claude/romer_c/sync_M_lspeaks_3systems.png')
plt.close(fig)

import shutil
ATT = '/home/alan/Documents/multi_2/Attachments'
for src in ['sync_L_c_per_moon_3systems.png', 'sync_M_lspeaks_3systems.png']:
    shutil.copy(f'/home/alan/claude/romer_c/{src}', f'{ATT}/SyncResid_{src.replace("sync_","")}')
print("Wrote sync_L, sync_M and copied to Attachments.")
