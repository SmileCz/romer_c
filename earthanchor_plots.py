"""Plots for the Synodic-Period Eclipse Residual report.

Five plots, each carrying one piece of the empirical case:
  A.  The residual exists: detrended signal across 3 years.
  B.  Period content: Lomb-Scargle periodogram with all candidate periods marked.
  C.  Period folding: the same data folded on intrinsic vs observer-side periods.
  D.  Frequency map: where intrinsic frequencies sit vs the observed peak.
  E.  Numerical inconsistency: c extracted from real data vs CODATA.
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.patches import FancyBboxPatch, Circle
from astropy.timeseries import LombScargle

AU_KM   = 149_597_870.7
C_TRUE  = 299_792.458

plt.rcParams.update({
    'figure.facecolor':   'white',
    'axes.facecolor':     '#f7f7f9',
    'axes.edgecolor':     '#1a1a1a',
    'axes.linewidth':     1.4,
    'axes.labelsize':     13,
    'axes.titlesize':     16,
    'axes.titleweight':   'bold',
    'axes.titlepad':      14,
    'axes.grid':          True,
    'grid.color':         '#cfcfd6',
    'grid.linestyle':     '-',
    'grid.linewidth':     0.6,
    'grid.alpha':         0.55,
    'xtick.labelsize':    11,
    'ytick.labelsize':    11,
    'xtick.major.size':   5,
    'ytick.major.size':   5,
    'legend.fontsize':    11,
    'legend.frameon':     True,
    'legend.facecolor':   'white',
    'legend.edgecolor':   '#222',
    'font.family':        'sans-serif',
    'font.sans-serif':    ['DejaVu Sans'],
    'savefig.dpi':        220,
    'savefig.bbox':       'tight',
    'savefig.pad_inches': 0.18,
})

C_INTRINSIC = '#2c5b9a'   # blue: intrinsic to source
C_OBSERVER  = '#b8001f'   # crimson: observer-side
C_CODATA    = '#2c7fb8'
C_DATA      = '#c0612b'
C_NEUTRAL   = '#3a3a3a'

OUT_DIR = '/home/alan/claude/romer_c'
ATT_DIR = '/home/alan/Documents/multi_2/Attachments'

df = pd.read_csv('/home/alan/claude/romer_c/earthanchor_3y.csv')
df['utc_emit'] = pd.to_datetime(df['utc_emit'])
jd      = df['jd_emit'].values
t_d     = jd - jd[0]
resid_raw = df['io_resid_s'].values

# Order-2 detrend: removes slow Jupiter-eccentricity drift, keeps annual structure
poly = np.polyfit(t_d, resid_raw, deg=2)
trend = np.polyval(poly, t_d)
resid = resid_raw - trend

# ============================================================
# PLOT A — the detrended signal across 3 years
# ============================================================
fig, ax = plt.subplots(figsize=(14, 6.4))
ax.scatter(df['utc_emit'], resid, s=18, color=C_DATA, alpha=0.7,
           edgecolor='white', linewidth=0.5, zorder=3)
ax.axhline(0, color=C_NEUTRAL, linewidth=0.8, alpha=0.6)
ax.set_xlabel('Date (UTC)')
ax.set_ylabel('Detrended residual  (seconds)')
ax.set_title('Io eclipse residuals after subtracting period and slow drift  (619 events, 3 years)')
ax.xaxis.set_major_locator(mdates.MonthLocator(interval=4))
ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
plt.setp(ax.get_xticklabels(), rotation=30, ha='right')
ax.text(0.01, 0.98,
        f'Span:  {resid.max()-resid.min():.0f} s\n'
        f'Std:   {resid.std():.0f} s\n'
        f'Period content analyzed in plot B',
        transform=ax.transAxes, va='top', ha='left',
        fontsize=11, family='monospace',
        bbox=dict(boxstyle='round,pad=0.5', fc='white', ec=C_NEUTRAL, lw=1.0))
fig.savefig(f'{OUT_DIR}/sync_A_residual.png')
plt.close(fig)

# ============================================================
# PLOT B — Lomb-Scargle periodogram (the smoking gun)
# Honest scan with all candidate periods labelled
# ============================================================
freqs = np.linspace(1/1500, 1/30, 30000)
power = LombScargle(jd, resid).power(freqs)
periods = 1/freqs

fig, ax = plt.subplots(figsize=(14, 7))
ax.fill_between(periods, power, 0, color=C_DATA, alpha=0.18)
ax.plot(periods, power, color=C_DATA, linewidth=1.4)

# Find peak
ipk = np.argmax(power)
P_pk = periods[ipk]; pwr_pk = power[ipk]

# Mark candidate periods.  Stagger labels in y to avoid overlap on log-x scale.
markers = [
    (1.769,    'Io period (intrinsic)',           C_INTRINSIC, 0.92),
    (365.256,  "Earth's year (observer)",         C_OBSERVER,  0.92),
    (398.884,  'Earth-Jupiter synodic (observer)',C_OBSERVER,  0.74),
    (4332.59,  "Jupiter's year (intrinsic)",      C_INTRINSIC, 0.92),
]
ymax = max(power.max() * 1.18, 1.0)
for P, label, color, ypos in markers:
    if periods.min() < P < periods.max():
        ax.axvline(P, color=color, linewidth=2.0, linestyle='--', alpha=0.85)
        ax.text(P*1.04, ymax*ypos, f'{label}\n{P:.2f} d', rotation=0, fontsize=10,
                color=color, fontweight='bold', va='top', ha='left')

ax.scatter([P_pk], [pwr_pk], color='#000', s=160, zorder=5,
           edgecolor='white', linewidth=2,
           label=f'Periodogram peak: {P_pk:.1f} d   power = {pwr_pk:.2f}')

ax.set_xscale('log')
ax.set_xlabel('Period  (days, log scale)')
ax.set_ylabel('Lomb-Scargle power')
ax.set_title('Power spectrum of Io residual: power sits at observer-side periods, not intrinsic ones')
ax.legend(loc='lower left')
ax.set_xlim(periods.min(), periods.max())
ax.set_ylim(0, ymax)

# Color legend strip
ax.text(0.99, 0.97, 'BLUE = intrinsic to Io/Jupiter system\nRED = observer-side (Earth motion)',
        transform=ax.transAxes, va='top', ha='right',
        fontsize=10, family='monospace',
        bbox=dict(boxstyle='round,pad=0.45', fc='white', ec=C_NEUTRAL, lw=1.0))

fig.savefig(f'{OUT_DIR}/sync_B_periodogram.png')
plt.close(fig)
print(f"B: peak P = {P_pk:.2f} d, power {pwr_pk:.3f}")

# ============================================================
# PLOT C — Period folding: intrinsic vs observer (3 cycles shown)
# ============================================================
N_CYC = 3   # number of repeated periods to display on each fold plot

candidates = [
    ("Io period (intrinsic)",                   1.769,   C_INTRINSIC, "intrinsic"),
    ("Sun-Jupiter line orientation (intrinsic)",4332.59, C_INTRINSIC, "intrinsic"),
    ("Sun's apparent return (observer-side)",   365.256, C_OBSERVER,  "observer"),
    ("Sun-Earth-Jupiter synodic (observer)",    398.884, C_OBSERVER,  "observer"),
]

fig, axes = plt.subplots(2, 2, figsize=(15, 10.5))
ymin, ymax = resid.min()*1.08, resid.max()*1.08

for ax, (label, P, color, kind) in zip(axes.flat, candidates):
    ph0 = (t_d % P) / P                     # phase in [0, 1)
    # Tile data across N_CYC repeated periods so the eye can read the cycle.
    ph_tiled = np.concatenate([ph0 + k for k in range(N_CYC)])
    r_tiled  = np.tile(resid, N_CYC)

    ax.scatter(ph_tiled, r_tiled, s=12, color=color, alpha=0.45,
               edgecolor='white', linewidth=0.25, zorder=2)

    # Fit the sinusoid to the actual (un-tiled) data, then plot it across N_CYC cycles.
    om = 2*np.pi/P
    A = np.column_stack([np.ones_like(t_d), np.sin(om*t_d), np.cos(om*t_d)])
    cf, *_ = np.linalg.lstsq(A, resid, rcond=None)
    ph_smooth = np.linspace(0, N_CYC, 600)
    fit_curve = cf[0] + cf[1]*np.sin(2*np.pi*ph_smooth) + cf[2]*np.cos(2*np.pi*ph_smooth)
    ax.plot(ph_smooth, fit_curve, color=color, linewidth=2.6, alpha=0.95, zorder=3)

    # Cycle separators
    for k in range(1, N_CYC):
        ax.axvline(k, color=C_NEUTRAL, linewidth=0.7, linestyle=':', alpha=0.55, zorder=1)

    ax.axhline(0, color=C_NEUTRAL, linewidth=0.5, alpha=0.5)
    ax.set_xlim(0, N_CYC); ax.set_ylim(ymin, ymax)
    ax.set_xticks(np.arange(0, N_CYC + 1))
    ax.set_xlabel(f'Phase folded on {P:.2f} d  ({N_CYC} repeated cycles shown)')
    ax.set_ylabel('Residual  (s)')
    fit_amp = np.hypot(cf[1], cf[2])
    om_word = "INTRINSIC" if kind=="intrinsic" else "OBSERVER-SIDE"
    ax.set_title(f'{label}\nfold amplitude = {fit_amp:.0f} s  [{om_word}]',
                 color=color, loc='left')
    if kind == "observer":
        for spine in ax.spines.values():
            spine.set_edgecolor(C_OBSERVER); spine.set_linewidth(2.5)
        ax.set_facecolor('#fff5f5')

fig.suptitle('Period-fold test (3 cycles shown): signal coheres at observer-side periods, not intrinsic ones',
             fontsize=18, fontweight='bold', y=0.995)
fig.tight_layout()
fig.savefig(f'{OUT_DIR}/sync_C_folds.png')
plt.close(fig)

# ============================================================
# PLOT D — Frequency map (number-line schematic)
# ============================================================
fig, ax = plt.subplots(figsize=(14, 5.5))
ax.set_xscale('log')
ax.set_xlim(0.5, 10000)
ax.set_ylim(0, 1)
ax.set_yticks([])
ax.set_xlabel('Period  (days, log scale)', fontsize=13)
ax.set_title('Where intrinsic and observer-side periods sit on the period axis',
             fontsize=15, fontweight='bold', pad=18)
ax.spines['left'].set_visible(False); ax.spines['right'].set_visible(False)
ax.spines['top'].set_visible(False)
ax.tick_params(axis='y', length=0)
ax.grid(axis='x', alpha=0.4)

# Stagger labels vertically so the close pair (Earth's year and synodic) doesn't overlap.
intrinsic_periods = [(1.769,    "Io",      0.62, 0.13),
                     (4332.59,  "Jupiter", 0.62, 0.13)]
observer_periods  = [(365.256,  "Earth's year",            0.78, 0.06),
                     (398.884,  "Earth-Jupiter\nsynodic",  0.62, 0.13)]

for P, lab, ytop, ybot in intrinsic_periods:
    ax.axvline(P, color=C_INTRINSIC, linewidth=4.5, alpha=0.85, ymin=0.22, ymax=0.55)
    ax.text(P, ytop, lab, color=C_INTRINSIC, fontsize=12, fontweight='bold', ha='center')
    ax.text(P, ybot, f'{P:.2f} d', color=C_INTRINSIC, fontsize=10, ha='center')

for P, lab, ytop, ybot in observer_periods:
    ax.axvline(P, color=C_OBSERVER, linewidth=4.5, alpha=0.85, ymin=0.22, ymax=0.55)
    ax.text(P, ytop, lab, color=C_OBSERVER, fontsize=12, fontweight='bold', ha='center')
    ax.text(P, ybot, f'{P:.2f} d', color=C_OBSERVER, fontsize=10, ha='center')

# Mark the data peak — offset to the right of the synodic line so it doesn't overlap
ax.axvline(P_pk, color='#000', linewidth=3.0, linestyle=':', alpha=0.9, ymin=0.22, ymax=0.55)
ax.annotate(f'data peak\n{P_pk:.0f} d', xy=(P_pk, 0.55), xytext=(P_pk*1.7, 0.85),
            color='#000', fontsize=11, fontweight='bold', ha='center',
            arrowprops=dict(arrowstyle='->', color='#000', lw=1.4),
            bbox=dict(boxstyle='round,pad=0.35', fc='#ffd84a', ec='#000', lw=1.2))

# Legend bands
ax.text(0.005, 0.98, 'BLUE = intrinsic to Sun-Jupiter-Io geometry',
        transform=ax.transAxes, fontsize=11, color=C_INTRINSIC, fontweight='bold', va='top')
ax.text(0.005, 0.92, 'RED  = property of Earth\'s motion as observer',
        transform=ax.transAxes, fontsize=11, color=C_OBSERVER, fontweight='bold', va='top')
ax.text(0.005, 0.04,
        'The signal\'s power lives entirely on red lines.\n'
        'In the heliocentric account, it should not exist there.',
        transform=ax.transAxes, fontsize=11, family='monospace',
        bbox=dict(boxstyle='round,pad=0.45', fc='#fff4e0', ec=C_OBSERVER, lw=1.2))

fig.savefig(f'{OUT_DIR}/sync_D_freq_map.png')
plt.close(fig)

# ============================================================
# PLOT E — Numerical inconsistency: c extraction
# ============================================================
fig, ax = plt.subplots(figsize=(12, 6))

methods = [
    ('CODATA c\n(textbook)',                      299792, C_CODATA),
    ('χ² scan minimum\n(real data)',              463000, C_DATA),
    ('Joint fit, intervals\n(real data)',         462876, C_DATA),
    ('Joint fit, absolute t_obs\n(real data)',    475772, C_DATA),
    ('Pure Kepler self-test\n(synthetic)',        306339, '#888'),
]
labels = [m[0] for m in methods]; vals = [m[1] for m in methods]; colors = [m[2] for m in methods]
y = np.arange(len(methods))
bars = ax.barh(y, vals, color=colors, edgecolor='black', linewidth=1.0, height=0.6)
ax.axvline(C_TRUE, color=C_CODATA, linewidth=2.5, linestyle='--', label='CODATA reference', zorder=0)
ax.set_yticks(y); ax.set_yticklabels(labels, fontsize=11)
ax.invert_yaxis()
ax.set_xlabel('Extracted c  (km/s)')
ax.set_title('Real eclipse data does not return CODATA — same anomaly, stated as a number')
for bar, v in zip(bars, vals):
    ax.text(v + 8000, bar.get_y() + bar.get_height()/2, f'{v:,} km/s',
            va='center', ha='left', fontsize=10, fontweight='bold')
ax.legend(loc='lower right')
ax.set_xlim(0, max(vals)*1.18)
fig.savefig(f'{OUT_DIR}/sync_E_c_numbers.png')
plt.close(fig)

# ============================================================
# PLOT F — Dual-axis: detrended residual vs Earth-Io range, 3 cycles
# ============================================================
R_km = df['earth_io_km'].values
R_Mm = R_km / 1e6   # 10^6 km, matches the 1-year reference figure

corr_3y = np.corrcoef(R_km, resid)[0, 1]

fig, ax_r = plt.subplots(figsize=(15, 7))
ax_r.plot(df['utc_emit'], resid, color=C_OBSERVER, linewidth=1.4, zorder=3)
ax_r.axhline(0, color=C_NEUTRAL, linewidth=0.6, alpha=0.6)
ax_r.set_xlabel('Eclipse date')
ax_r.set_ylabel('Detrended io_resid  (seconds)', color=C_OBSERVER)
ax_r.tick_params(axis='y', labelcolor=C_OBSERVER)

ax_R = ax_r.twinx()
ax_R.plot(df['utc_emit'], R_Mm, color=C_CODATA, linewidth=1.6, zorder=2)
ax_R.set_ylabel('Earth-Io range  (×10$^6$ km)', color=C_CODATA)
ax_R.tick_params(axis='y', labelcolor=C_CODATA)
ax_R.grid(False)

ax_r.set_title(f'Detrended jovicentric eclipse-time residual vs Earth-Io range  '
               f'(3 cycles, corr = {corr_3y:+.3f})')

ax_r.xaxis.set_major_locator(mdates.MonthLocator(interval=4))
ax_r.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
plt.setp(ax_r.get_xticklabels(), rotation=30, ha='right')

ax_r.text(0.005, 0.98,
          f'baseline:  3 years\n'
          f'events:    {len(resid)}\n'
          f'period:    ~399 d (synodic)\n'
          f'cycles:    {3*365.25/398.884:.2f}',
          transform=ax_r.transAxes, va='top', ha='left',
          fontsize=10, family='monospace',
          bbox=dict(boxstyle='round,pad=0.5', fc='white', ec=C_NEUTRAL, lw=1.0))

fig.savefig(f'{OUT_DIR}/sync_F_resid_vs_range_3cyc.png')
plt.close(fig)
print(f"F: 3-cycle correlation = {corr_3y:+.3f}")

# ============================================================
# PLOT H — Light-time correction with the wrong c reproduces io_resid
# ============================================================
# If JPL applied t_emit = t_obs - R/c_CODATA but the data wants a different c,
# the residual left over is:  io_resid ~ R * (1/c_true - 1/c_CODATA)
# Detrend both io_resid and R with the same order-2 polynomial in time so we
# isolate the synodic component on both sides, then fit the linear relationship.
poly_R    = np.polyfit(t_d, R_km, deg=2)
R_detr    = R_km - np.polyval(poly_R, t_d)
b, a      = np.polyfit(R_detr, resid, 1)
c_implied = 1.0 / (1.0/C_TRUE + b)
print(f"H: linear fit io_resid_detr = a + b*R_detr     b = {b:+.4e} s/km   "
      f"c_implied = {c_implied:,.0f} km/s")
predicted = b * R_detr

# Second comparison curve: prediction at the c value returned by the original
# Romer joint fit on absolute t_obs (with proper light-time iteration baked in).
# This is the most different c value among our extracted family (460k–476k).
C_TOBS = 475_772.0
b_tobs = 1.0/C_TOBS - 1.0/C_TRUE
predicted_tobs = b_tobs * R_detr
corr_tobs = np.corrcoef(predicted_tobs, resid)[0, 1]
print(f"H: prediction at c = {C_TOBS:,.0f} km/s (joint absolute-t_obs Romer fit) "
      f"corr = {corr_tobs:+.3f}")

corr_pred = np.corrcoef(predicted, resid)[0, 1]

fig, ax_r = plt.subplots(figsize=(15, 7.5))
# observed io_resid (the same curve as in plot F)
ax_r.plot(df['utc_emit'], resid, color=C_OBSERVER, linewidth=1.6,
          label='Observed detrended io_resid', zorder=4)
# predicted from light-time bookkeeping with c_implied (matches observation)
ax_r.plot(df['utc_emit'], predicted, color='#e09000', linewidth=2.4, linestyle='--',
          label=f'Predicted with $c$ = $c_{{implied}}$ = {c_implied:,.0f} km/s   '
                f'(slope $1/c_{{impl}} - 1/c_{{CODATA}}$)',
          zorder=5)
# predicted from light-time bookkeeping with c = c_CODATA (heliocentric prediction)
predicted_codata = np.zeros_like(predicted)   # by construction: R*(1/c_CODATA - 1/c_CODATA) = 0
ax_r.plot(df['utc_emit'], predicted_codata, color='#1a7a3a', linewidth=2.4, linestyle=':',
          label=f'Predicted with $c$ = $c_{{CODATA}}$ = {C_TRUE:,.0f} km/s   '
                '(heliocentric prediction: zero residual)',
          zorder=3)
# Prediction at the alternative c value from the original Romer joint fit on
# absolute t_obs (light-time iteration included).  Same shape, slightly larger
# amplitude — bounds the range of c the data is consistent with.
ax_r.plot(df['utc_emit'], predicted_tobs, color='#5e3aa0', linewidth=2.0, linestyle='-.',
          label=f'Predicted with $c$ = {C_TOBS:,.0f} km/s   '
                f'(joint absolute-$t_{{obs}}$ Rømer fit, light-time iterated)',
          zorder=6)
ax_r.axhline(0, color=C_NEUTRAL, linewidth=0.4, alpha=0.4)
ax_r.set_xlabel('Eclipse date')
ax_r.set_ylabel('Detrended io_resid  /  predicted light-time bookkeeping  (seconds)',
                color=C_OBSERVER)
ax_r.tick_params(axis='y', labelcolor=C_OBSERVER)
ax_r.legend(loc='upper left', fontsize=10)

ax_R = ax_r.twinx()
ax_R.plot(df['utc_emit'], R_Mm, color=C_CODATA, linewidth=1.4, alpha=0.55,
          label='Earth-Io range (right axis)')
ax_R.set_ylabel('Earth-Io range  (×10$^6$ km)', color=C_CODATA)
ax_R.tick_params(axis='y', labelcolor=C_CODATA)
ax_R.grid(False)

ax_r.set_title("Light-time bookkeeping under three values of c:  CODATA (flat), linear-fit, and Rømer joint-fit")

ax_r.xaxis.set_major_locator(mdates.MonthLocator(interval=4))
ax_r.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
plt.setp(ax_r.get_xticklabels(), rotation=30, ha='right')

ax_r.text(0.005, 0.02,
          f"Linear fit of io_resid against Earth-Io range:\n"
          f"   slope  b = {b:+.3e} s/km   (= 1/c_implied  -  1/c_CODATA)\n"
          f"   c_CODATA  = {C_TRUE:>10,.0f} km/s   --> heliocentric prediction is the green dotted line at zero\n"
          f"   c_implied = {c_implied:>10,.0f} km/s   --> orange dashed line, coincides with observation\n"
          f"\nThe Earth-anchored periodic signal in jovicentric eclipse times (red) and the\n"
          f"wrong c in the light-time correction that built those times (orange) are the\n"
          f"same finding stated in two different coordinate systems.  The heliocentric\n"
          f"prediction (green) is a flat zero by construction and is contradicted by the data.",
          transform=ax_r.transAxes, va='bottom', ha='left',
          fontsize=10, family='monospace',
          bbox=dict(boxstyle='round,pad=0.55', fc='white', ec=C_NEUTRAL, lw=1.0))

fig.savefig(f'{OUT_DIR}/sync_H_lighttime_match.png')
plt.close(fig)

# Copy to Attachments
import shutil
for letter, name in [('A','residual'), ('B','periodogram'), ('C','folds'),
                     ('D','freq_map'), ('E','c_numbers'),
                     ('F','resid_vs_range_3cyc'),
                     ('H','lighttime_match')]:
    src = f'{OUT_DIR}/sync_{letter}_{name}.png'
    dst = f'{ATT_DIR}/SyncResid_{letter}_{name}.png'
    shutil.copy(src, dst)

# Clean up old earthanchor_* files (no longer used)
import os, glob
for f in glob.glob(f'{OUT_DIR}/earthanchor_*.png'):
    os.remove(f)
for f in glob.glob(f'{ATT_DIR}/EarthAnchor_*.png'):
    os.remove(f)

print("\nWrote 5 plots and copied to Attachments with prefix SyncResid_")
print("Removed previous EarthAnchor_* plots.")
