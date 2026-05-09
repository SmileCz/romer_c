"""Regenerate the three problematic figures for the EAS PDF release.

Output:
  fig_cmoon_6.png            - cross-moon bar chart, all 6 moons, no overlap
  fig_dynearth.png           - tidal grip log-bar chart, large fonts
  fig_ls_io.png              - Lomb-Scargle of Io residual, legend bottom-left
"""
import pickle
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from astropy.timeseries import LombScargle

ROOT = Path('/home/alan/claude/romer_c')
OUT  = Path('/home/alan/claude/romer_c/release_2026')

C_TRUE  = 299_792.458
P_YR    = 365.256
P_SYN   = 398.884
P_IO_O  = 1.769137786
P_J_HEL = 4332.59

plt.rcParams.update({
    'font.size':         13,
    'font.family':       'DejaVu Sans',
    'axes.titlesize':    16,
    'axes.labelsize':    14,
    'xtick.labelsize':   12,
    'ytick.labelsize':   12,
    'legend.fontsize':   12,
    'axes.spines.top':   False,
    'axes.spines.right': False,
})


# ============================================================================
# 1. Cross-moon bar chart — all six moons, no overlap
# ============================================================================
moons = [
    ('Io',       'Jupiter',  460005, '#2C5B9A'),
    ('Europa',   'Jupiter',  116235, '#9A2C5B'),
    ('Ganymede', 'Jupiter',  389182, '#E8B549'),
    ('Callisto', 'Jupiter', -420787, '#5B2C9A'),
    ('Rhea',     'Saturn',   217763, '#1A7A3A'),
    ('Titan',    'Saturn',   174288, '#A36400'),
]

fig, ax = plt.subplots(figsize=(11, 6.2))
y      = np.arange(len(moons))
labels = [f'{name}\n({parent})' for name, parent, _, _ in moons]
vals   = [v for _, _, v, _ in moons]
colors = [c for _, _, _, c in moons]

ax.barh(y, vals, color=colors, edgecolor='black', linewidth=1.0, height=0.62)
ax.axvline(C_TRUE, color='#1A7A3A', linewidth=2.5, linestyle='--',
           label=f'CODATA c = {C_TRUE:,.0f} km/s', zorder=5)
ax.axvline(0, color='black', linewidth=0.6)

ax.set_yticks(y)
ax.set_yticklabels(labels, fontsize=12)
ax.invert_yaxis()
ax.set_xlabel('Recovered c (km/s) from Romer extraction on JPL DE441 + JUP365 / SAT441')
ax.set_title('Per-moon $c_{\\mathrm{implied}}$ from light-time linear regression: '
             'six moons, six different values, none equal to CODATA',
             fontsize=14, pad=12)

# Value labels: always anchored to the right of the bar end-point; for
# negative bars, the bar grows leftward, so the right-end is the zero line.
# Placing the label right of zero keeps it away from the y-axis tick labels.
for yi, v in zip(y, vals):
    if v >= 0:
        ax.text(v + 8000, yi, f'{v:+,}', va='center', ha='left',
                fontsize=12, fontweight='bold')
    else:
        ax.text(8000, yi, f'{v:+,}', va='center', ha='left',
                fontsize=12, fontweight='bold', color='black')

# Move legend out of plot area, under the title
ax.legend(loc='lower left', framealpha=0.95, edgecolor='gray')

# Pad x-axis a bit
xmin, xmax = min(vals) - 80000, max(vals) + 80000
ax.set_xlim(xmin, xmax)
ax.grid(axis='x', alpha=0.18)

plt.tight_layout()
plt.savefig(OUT / 'fig_cmoon_6.png', dpi=160, bbox_inches='tight',
            facecolor='white')
plt.close()
print(f'Wrote {OUT/"fig_cmoon_6.png"}')


# ============================================================================
# 2. Tidal grip — log-scale comparison, large readable fonts
# ============================================================================
items = [
    ('Sun on Earth-Moon\n(known, in lunar theory)',          1.13e-2,  '#2C5B9A'),
    ('Jupiter on Earth-Moon\n(reciprocal, at opposition)',   1.46e-7,  '#9A2C5B'),
    ('Earth on Io\n(at opposition, max)',                    1.90e-12, '#4A5568'),
    ('Earth on Io REQUIRED to\nexplain ~200 s Io signal',    8.23e-3,  '#C0392B'),
]

fig, ax = plt.subplots(figsize=(12, 5.8))
y = np.arange(len(items))
labels = [name for name, _, _ in items]
vals   = [v for _, v, _ in items]
colors = [c for _, _, c in items]

bars = ax.barh(y, vals, color=colors, edgecolor='black',
               linewidth=1.0, height=0.62)
ax.set_xscale('log')
ax.set_xlim(1e-13, 5e-1)

ax.set_yticks(y)
ax.set_yticklabels(labels, fontsize=12)
ax.invert_yaxis()
ax.set_xlabel('Tidal perturbation / primary gravitational grip   (log scale)',
              fontsize=13)
ax.set_title('Tidal-grip ratio: three known systems vs what would be required '
             'for Earth-on-Io to produce the 200 s Io signal',
             fontsize=14, pad=14, loc='center')

for yi, v in zip(y, vals):
    ax.text(v * 1.6, yi, f'{v:.2e}', va='center', ha='left',
            fontsize=12, fontweight='bold')

ax.grid(axis='x', which='both', alpha=0.2)
plt.tight_layout()
plt.savefig(OUT / 'fig_dynearth.png', dpi=160, bbox_inches='tight',
            facecolor='white')
plt.close()
print(f'Wrote {OUT/"fig_dynearth.png"}')


# ============================================================================
# 3. Lomb-Scargle of Io residual — legend bottom-left, no overlap
# ============================================================================
with open(ROOT / 'multi_galilean_results.pkl', 'rb') as f:
    GAL = pickle.load(f)
io = GAL['Io']
t_jd = io['t_emits']
resid = io['resid']

# LS over a useful range of periods
periods = np.logspace(np.log10(2.0), np.log10(2000.0), 40000)
freqs   = 1.0 / periods
power   = LombScargle(t_jd, resid).power(freqs)

# Locate the peak in the 200-1500 d band
band   = (periods > 200) & (periods < 1500)
ip     = np.argmax(power[band])
P_peak = periods[band][ip]
P_pwr  = power[band][ip]

fig, ax = plt.subplots(figsize=(11.5, 6.2))
ax.fill_between(periods, 0, power, color='#E8B549', alpha=0.4)
ax.plot(periods, power, color='#A36400', linewidth=1.4)

# Reference period markers
ax.axvline(P_IO_O,  color='#1F3A68', linewidth=0.9, linestyle=':',
           alpha=0.7, label=f'Io intrinsic ({P_IO_O:.3f} d)')
ax.axvline(P_J_HEL, color='#1F3A68', linewidth=0.9, linestyle='--',
           alpha=0.7, label=f'Sun-Jupiter line ({P_J_HEL:.0f} d)')
ax.axvline(P_YR,    color='#C0392B', linewidth=1.2, linestyle=':',
           label=f'Earth tropical year ({P_YR} d)')
ax.axvline(P_SYN,   color='#C0392B', linewidth=1.2, linestyle='--',
           label=f'Sun-Earth-Jupiter synodic ({P_SYN} d)')
ax.scatter([P_peak], [P_pwr], s=80, color='black', zorder=5,
           label=f'LS peak: {P_peak:.1f} d (power {P_pwr:.2f})')

ax.set_xscale('log')
ax.set_xlim(2, 2000)
ax.set_ylim(0, max(P_pwr * 1.15, 1.0))

ax.set_xlabel('Period (days, log scale)', fontsize=13)
ax.set_ylabel('Lomb-Scargle power', fontsize=13)
ax.set_title('Lomb-Scargle spectrum of Io residual: power sits at observer-side periods',
             fontsize=14, pad=12)

# Legend bottom-left so it stays clear of the peak
ax.legend(loc='upper left', framealpha=0.95, edgecolor='gray', fontsize=11)
ax.grid(alpha=0.18)
plt.tight_layout()
plt.savefig(OUT / 'fig_ls_io.png', dpi=160, bbox_inches='tight',
            facecolor='white')
plt.close()
print(f'Wrote {OUT/"fig_ls_io.png"}')

print(f'\nLS peak: {P_peak:.2f} d  (power {P_pwr:.4f})')
print('Done.')
