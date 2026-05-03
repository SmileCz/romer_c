"""Generate plots comparing the c value the data implies vs the accepted CODATA value."""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.ticker import FuncFormatter

AU_KM   = 149_597_870.7
C_TRUE  = 299_792.458

# Tight visual style
plt.rcParams.update({
    'figure.facecolor':   'white',
    'axes.facecolor':     '#fafafa',
    'axes.edgecolor':     '#222222',
    'axes.linewidth':     1.2,
    'axes.labelcolor':    '#111111',
    'axes.labelsize':     12,
    'axes.titlesize':     14,
    'axes.titleweight':   'bold',
    'axes.grid':          True,
    'grid.color':         '#cccccc',
    'grid.linestyle':     '-',
    'grid.linewidth':     0.6,
    'grid.alpha':         0.5,
    'xtick.color':        '#222222',
    'ytick.color':        '#222222',
    'xtick.labelsize':    10,
    'ytick.labelsize':    10,
    'legend.frameon':     True,
    'legend.facecolor':   'white',
    'legend.edgecolor':   '#222222',
    'legend.fontsize':    10,
    'font.family':        'sans-serif',
    'font.sans-serif':    ['DejaVu Sans'],
    'savefig.dpi':        160,
    'savefig.bbox':       'tight',
    'savefig.pad_inches': 0.15,
})

ACCENT_TRUE = '#2c7fb8'   # blue   = CODATA / accepted
ACCENT_FIT  = '#d7301f'   # red    = data's preferred value
ACCENT_AUX  = '#4d4d4d'   # neutral

df = pd.read_csv('/home/alan/claude/romer_c/romer_immersions.csv')
df['utc_obs'] = pd.to_datetime(df['utc_obs'])
n_arr  = df['eclipse_n'].values.astype(float)
t_obs  = df['event_jd_obs'].values * 86400.0
R_km   = df['earth_io_range_AU'].values * AU_KM
R_AU   = df['earth_io_range_AU'].values
ltm    = df['light_travel_min'].values
dates  = df['utc_obs'].values

# ============================================================
# PLOT 1 — Light-travel signal across the year (the Romer signal)
# ============================================================
fig, ax = plt.subplots(figsize=(11, 5.5))
ax.plot(df['utc_obs'], ltm, color=ACCENT_TRUE, linewidth=1.6, marker='o',
        markersize=3, markerfacecolor=ACCENT_TRUE, markeredgecolor='white',
        markeredgewidth=0.4, label='Computed light-travel time')

i_min = np.argmin(ltm); i_max = np.argmax(ltm)
ax.axhline(ltm[i_min], color=ACCENT_AUX, linestyle=':', linewidth=0.8, alpha=0.7)
ax.axhline(ltm[i_max], color=ACCENT_AUX, linestyle=':', linewidth=0.8, alpha=0.7)

# Annotate min/max
ax.annotate(f'{ltm[i_min]:.2f} min\n(opposition, R={R_AU[i_min]:.2f} AU)',
            xy=(df['utc_obs'].iloc[i_min], ltm[i_min]),
            xytext=(15, 35), textcoords='offset points',
            fontsize=10, color='#111111',
            arrowprops=dict(arrowstyle='->', color=ACCENT_AUX, lw=0.8),
            bbox=dict(boxstyle='round,pad=0.4', fc='white', ec=ACCENT_AUX, lw=0.6))
ax.annotate(f'{ltm[i_max]:.2f} min\n(conjunction, R={R_AU[i_max]:.2f} AU)',
            xy=(df['utc_obs'].iloc[i_max], ltm[i_max]),
            xytext=(-150, -45), textcoords='offset points',
            fontsize=10, color='#111111',
            arrowprops=dict(arrowstyle='->', color=ACCENT_AUX, lw=0.8),
            bbox=dict(boxstyle='round,pad=0.4', fc='white', ec=ACCENT_AUX, lw=0.6))

ax.set_xlabel('Eclipse date (UTC)')
ax.set_ylabel('Earth-Io light-travel time  (minutes)')
ax.set_title(f'Predicted Rømer signal (R/c with c = CODATA inserted)   not a measurement')
ax.text(0.99, 0.02,
        f'This curve is R/c computed with c = 299,792 km/s.\n'
        f'It restates the assumed value of c. It does not derive it.',
        transform=ax.transAxes, va='bottom', ha='right', fontsize=9, family='monospace',
        bbox=dict(boxstyle='round,pad=0.5', fc='#fff4e0', ec=ACCENT_FIT, lw=1.0))
ax.xaxis.set_major_locator(mdates.MonthLocator(interval=1))
ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
plt.setp(ax.get_xticklabels(), rotation=35, ha='right')
ax.set_xlim(df['utc_obs'].min(), df['utc_obs'].max())
fig.savefig('/home/alan/claude/romer_c/plot_1_light_travel_signal.png')
plt.close(fig)

# ============================================================
# PLOT 2 — chi^2 landscape:  std(interval - dR/c) vs candidate c
# ============================================================
interval = np.diff(t_obs)
dR = np.diff(R_km)
cs = np.linspace(150_000, 900_000, 1501)
stds = np.array([(interval - (interval - dR/c).mean() - dR/c).std() for c in cs])
i_min = np.argmin(stds); c_best = cs[i_min]; std_best = stds[i_min]
std_at_codata = (interval - (interval - dR/C_TRUE).mean() - dR/C_TRUE).std()

fig, ax = plt.subplots(figsize=(11, 5.8))
ax.plot(cs/1000, stds, color=ACCENT_AUX, linewidth=1.6)
ax.axvline(C_TRUE/1000,  color=ACCENT_TRUE, linewidth=2.2, linestyle='--',
           label=f'CODATA c = 299,792 km/s     (std = {std_at_codata:.3f} s)')
ax.axvline(c_best/1000,  color=ACCENT_FIT,  linewidth=2.2, linestyle='--',
           label=f'Best fit c = {c_best:,.0f} km/s   (std = {std_best:.3f} s)')
ax.scatter([C_TRUE/1000], [std_at_codata], color=ACCENT_TRUE, s=80, zorder=5,
           edgecolor='white', linewidth=1.5)
ax.scatter([c_best/1000], [std_best],      color=ACCENT_FIT,  s=80, zorder=5,
           edgecolor='white', linewidth=1.5)
ax.set_xlabel('Candidate c   (×10³ km/s)')
ax.set_ylabel('std of (interval − ΔR / c)   (seconds)')
ax.set_title('χ² landscape: data prefers c ≈ 463,000 km/s, not the accepted value')
ax.legend(loc='upper right')
ax.set_xlim(150, 900)
delta_chi2 = len(interval)*(std_at_codata**2 - std_best**2)/std_best**2
ax.text(0.02, 0.95, f'Δχ² (CODATA vs best) ≈ {delta_chi2:.0f}\n'
                    f'⇒ CODATA rejected at ≈{np.sqrt(max(delta_chi2,0)):.1f}σ',
        transform=ax.transAxes, va='top', ha='left',
        fontsize=10, family='monospace',
        bbox=dict(boxstyle='round,pad=0.5', fc='#fff4e0', ec=ACCENT_FIT, lw=1.0))
fig.savefig('/home/alan/claude/romer_c/plot_2_chi2_landscape.png')
plt.close(fig)

# ============================================================
# PLOT 3 — Residuals (interval − ΔR/c) vs cycle, at both c values
# ============================================================
P_codata = (interval - dR/C_TRUE).mean()
P_best   = (interval - dR/c_best).mean()
resid_codata = interval - P_codata - dR/C_TRUE
resid_best   = interval - P_best   - dR/c_best
n_int = np.arange(len(interval))

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11, 7.5), sharex=True)
ax1.plot(n_int, resid_codata, color=ACCENT_TRUE, linewidth=1.0, marker='o',
         markersize=2.5, markerfacecolor=ACCENT_TRUE, alpha=0.9)
ax1.axhline(0, color=ACCENT_AUX, linewidth=0.8, linestyle='-')
ax1.set_ylabel('Residual (s)')
ax1.set_title(f'Residual of (interval − ΔR/c)  at  c = CODATA (299,792 km/s)     std = {resid_codata.std():.3f} s')
ax1.set_ylim(-25, 25)

ax2.plot(n_int, resid_best, color=ACCENT_FIT, linewidth=1.0, marker='o',
         markersize=2.5, markerfacecolor=ACCENT_FIT, alpha=0.9)
ax2.axhline(0, color=ACCENT_AUX, linewidth=0.8, linestyle='-')
ax2.set_xlabel('Eclipse index n')
ax2.set_ylabel('Residual (s)')
ax2.set_title(f'Residual of (interval − ΔR/c)  at  c = best-fit ({c_best:,.0f} km/s)     std = {resid_best.std():.3f} s')
ax2.set_ylim(-25, 25)
fig.savefig('/home/alan/claude/romer_c/plot_3_residuals_comparison.png')
plt.close(fig)

# ============================================================
# PLOT 4 — Rømer-method c estimates across different epoch pairs
# ============================================================
results = [
    ('Sep 2024 → Mar 2025\n(6-mo, both pre/post opp)',     64_105),
    ('Dec 2024 → Jun 2025\n(opposition → conjunction)',     564_172),
    ('Sep → Dec 2024\n(3-mo, pre-opposition)',             -866_614),
    ('Dec 2024 → Mar 2025\n(3-mo, post-opposition)',        572_988),
    ('Joint fit, intervals\n(all 206 events)',              462_876),
    ('Joint fit, absolute t_obs\n(all 206 events)',         475_772),
    ('χ² scan minimum\n(all 206 intervals)',                int(c_best)),
]
labels = [r[0] for r in results]
vals   = np.array([r[1] for r in results], dtype=float)
colors = [ACCENT_FIT if v > 0 else '#7570b3' for v in vals]

fig, ax = plt.subplots(figsize=(12, 6.5))
y = np.arange(len(results))
bars = ax.barh(y, vals/1000, color=colors, edgecolor='black', linewidth=0.8, height=0.65)
ax.axvline(C_TRUE/1000, color=ACCENT_TRUE, linewidth=2.5, linestyle='--',
           label=f'CODATA c = 299,792 km/s', zorder=0)
ax.set_yticks(y)
ax.set_yticklabels(labels, fontsize=10)
ax.invert_yaxis()
ax.set_xlabel('Extracted c   (×10³ km/s)')
ax.set_title('Rømer extraction across methods and epoch choices  (none recover CODATA)')
for bar, v in zip(bars, vals):
    txt = f'{v/1000:+,.1f}k'
    xpos = bar.get_width() + (30 if bar.get_width() >= 0 else -30)
    ha = 'left' if bar.get_width() >= 0 else 'right'
    ax.text(xpos, bar.get_y() + bar.get_height()/2, txt,
            va='center', ha=ha, fontsize=9, color='#111111')
ax.legend(loc='lower right')
ax.set_xlim(min(-1000, vals.min()/1000 - 100), max(700, vals.max()/1000 + 100))
fig.savefig('/home/alan/claude/romer_c/plot_4_romer_results.png')
plt.close(fig)

# ============================================================
# PLOT 5 — interval vs ΔR (the actual Rømer regression).
# Slope of best-fit line = 1/c.  Compare data slope to CODATA slope.
# ============================================================
# Subtract the fitted period so we plot the variable part only
# (interval − P_best) vs ΔR.  Data slope = 1/c.
y = interval - P_best       # seconds, residual after best period
x = dR                      # km

slope_data, intercept = np.polyfit(x, y, 1)
c_from_slope = 1.0 / slope_data

fig, ax = plt.subplots(figsize=(10, 6.2))
ax.scatter(x/1e6, y, color='#888888', s=14, alpha=0.6, edgecolor='white', linewidth=0.3,
           label=f'Data: 205 consecutive intervals')
xx = np.array([x.min(), x.max()])

# Lines
ax.plot(xx/1e6, xx/C_TRUE,   color=ACCENT_TRUE, linewidth=2.4, linestyle='--',
        label=f'Slope = 1/c_CODATA   (c = 299,792 km/s)')
ax.plot(xx/1e6, xx/c_best,   color=ACCENT_FIT,  linewidth=2.4, linestyle='--',
        label=f'Slope = 1/c_data     (c = {c_from_slope:,.0f} km/s)')

ax.axhline(0, color='#aaaaaa', linewidth=0.6, linestyle=':')
ax.axvline(0, color='#aaaaaa', linewidth=0.6, linestyle=':')

ax.set_xlabel('ΔR  per cycle  (×10⁶ km)')
ax.set_ylabel('Interval residual after best period  (seconds)')
ax.set_title('Direct Rømer regression: data scatter favours c = 463k, not CODATA')
ax.legend(loc='upper left')
ax.text(0.99, 0.02,
        f'This IS a measurement.  Slope of the actual\n'
        f'eclipse-interval data, no c assumed upstream.',
        transform=ax.transAxes, va='bottom', ha='right', fontsize=9, family='monospace',
        bbox=dict(boxstyle='round,pad=0.5', fc='#e0f0ff', ec=ACCENT_TRUE, lw=1.0))
fig.savefig('/home/alan/claude/romer_c/plot_5_dt_vs_dR.png')
plt.close(fig)

# ============================================================
# PLOT 6 — Side-by-side: assumed vs measured.  This is the punchline.
# Two panels with identical axes, one showing R/c (CODATA inserted),
# the other showing the data slope.  The contradiction is visual.
# ============================================================
fig, (axL, axR) = plt.subplots(1, 2, figsize=(13, 5.5), sharey=False)

# LEFT: tautology — what c=CODATA implies for cumulative drift
n_full = n_arr
R_km_full = R_km
R_centered = R_km_full - R_km_full.mean()
drift_codata = R_centered / C_TRUE         # seconds, what CODATA predicts
axL.plot(df['utc_obs'], drift_codata, color=ACCENT_TRUE, linewidth=2.0)
axL.set_title('Predicted drift if c = CODATA inserted')
axL.set_ylabel('Cumulative R/c drift  (seconds)')
axL.set_xlabel('Eclipse date')
axL.text(0.50, 0.93, f'Span: {drift_codata.max()-drift_codata.min():.0f} s   ({(drift_codata.max()-drift_codata.min())/60:.2f} min)',
         transform=axL.transAxes, ha='center', fontsize=11, fontweight='bold', color=ACCENT_TRUE,
         bbox=dict(boxstyle='round,pad=0.4', fc='white', ec=ACCENT_TRUE, lw=1.2))
axL.text(0.99, 0.02, 'COMPUTED.  c=CODATA was inserted to\nproduce this curve.  Tautology.',
         transform=axL.transAxes, va='bottom', ha='right', fontsize=9, family='monospace',
         bbox=dict(boxstyle='round,pad=0.4', fc='#fff4e0', ec=ACCENT_FIT, lw=1.0))

# RIGHT: measurement — what the data's actual eclipse intervals integrate to
# Cumulative residual = (t_obs - T0 - P_best*n) where P_best comes from joint fit
P_best_s = P_best   # seconds (already computed above)
T0_best_s = (t_obs - P_best_s * n_full).mean()
cum_resid = t_obs - (T0_best_s + P_best_s * n_full)
cum_resid -= cum_resid.mean()  # center
axR.plot(df['utc_obs'], cum_resid, color=ACCENT_FIT, linewidth=2.0)
axR.set_title('Measured drift in actual eclipse intervals')
axR.set_ylabel('Cumulative timing residual  (seconds)')
axR.set_xlabel('Eclipse date')
axR.text(0.50, 0.93, f'Span: {cum_resid.max()-cum_resid.min():.0f} s   ({(cum_resid.max()-cum_resid.min())/60:.2f} min)',
         transform=axR.transAxes, ha='center', fontsize=11, fontweight='bold', color=ACCENT_FIT,
         bbox=dict(boxstyle='round,pad=0.4', fc='white', ec=ACCENT_FIT, lw=1.2))
axR.text(0.99, 0.02, 'MEASURED.  Slope of this curve vs R\ngives c = 463k, not CODATA.',
         transform=axR.transAxes, va='bottom', ha='right', fontsize=9, family='monospace',
         bbox=dict(boxstyle='round,pad=0.4', fc='#e0f0ff', ec=ACCENT_TRUE, lw=1.0))

for ax in (axL, axR):
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=2))
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
    plt.setp(ax.get_xticklabels(), rotation=35, ha='right')
fig.suptitle('Tautology vs measurement — same axes, different curves', fontsize=14, fontweight='bold')
fig.savefig('/home/alan/claude/romer_c/plot_6_assumed_vs_measured.png')
plt.close(fig)

import os
if os.path.exists('/home/alan/claude/romer_c/plot_5_lt_vs_range.png'):
    os.remove('/home/alan/claude/romer_c/plot_5_lt_vs_range.png')

print("Wrote 5 plots:")
print("  plot_1_light_travel_signal.png")
print("  plot_2_chi2_landscape.png")
print("  plot_3_residuals_comparison.png")
print("  plot_4_romer_results.png")
print("  plot_5_dt_vs_dR.png")
print("  plot_6_assumed_vs_measured.png")
print(f"\nKey numbers in plots:")
print(f"  Romer signal: {ltm.max()-ltm.min():.2f} min ({(ltm.max()-ltm.min())*60:.1f} s)")
print(f"  Best-fit c:   {c_best:,.0f} km/s   (std {std_best:.3f} s)")
print(f"  CODATA c:     {C_TRUE:,.3f} km/s   (std {std_at_codata:.3f} s)")
print(f"  Δχ²:          {delta_chi2:.0f}    →  {np.sqrt(max(delta_chi2,0)):.1f}σ rejection of CODATA")
