"""Characterize the Earth-anchored signal in computed jovicentric event times.

Goal: find what frequencies are present in io_resid (t_emit minus best linear fit)
and compare to candidate physical / computational sources."""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

AU_KM = 149_597_870.7

df = pd.read_csv('/home/alan/claude/romer_c/romer_immersions.csv')
df['utc_obs']  = pd.to_datetime(df['utc_obs'])
df['utc_emit'] = pd.to_datetime(df['utc_emit'])
n_arr  = df['eclipse_n'].values.astype(float)
t_emit = df['event_jd_emit'].values * 86400.0
R_km   = df['earth_io_range_AU'].values * AU_KM

# Linear period fit on t_emit (jovicentric — Earth not in this calculation)
P, T0 = np.polyfit(n_arr, t_emit, 1)
io_resid = t_emit - (T0 + P*n_arr)

print(f"=== io_resid (1 year, 206 events) ===")
print(f"  span: {io_resid.max()-io_resid.min():.1f} s")
print(f"  std:  {io_resid.std():.1f} s")
print(f"  corr(io_resid, R): {np.corrcoef(io_resid, R_km)[0,1]:+.4f}")

# FFT — find dominant frequencies
sig = io_resid - io_resid.mean()
fft = np.fft.rfft(sig)
freqs = np.fft.rfftfreq(len(sig), d=1.0)   # cycles per eclipse-index
power = np.abs(fft)**2
print(f"\n=== FFT (top 8 frequencies, period in days at synodic rate ~1.77 d/cycle) ===")
P_syn = P / 86400.0
top = np.argsort(power)[-1:-9:-1]
for i in top:
    if freqs[i] == 0:
        print(f"  DC component:    power = {power[i]:.1e}")
        continue
    period_in_n     = 1/freqs[i]
    period_in_days  = period_in_n * P_syn
    print(f"  cycles/index={freqs[i]:.5f}   period={period_in_n:6.1f} indices = {period_in_days:6.1f} days   power={power[i]:.1e}")

# Earth orbital period in our index units (cycles per Earth year)
year_d = 365.25
freqs_earth = P_syn / year_d   # cycles per index when one Earth orbit elapses
print(f"\nEarth's annual frequency in index units: {freqs_earth:.5f} cycles/index   ({year_d:.1f} days)")
print(f"Jupiter-Earth synodic in index units:    {P_syn/398.88:.5f} cycles/index   ({398.88:.1f} days)")
print(f"Jupiter sidereal in index units:         {P_syn/4332.59:.5f} cycles/index   ({4332.59:.1f} days)")

# ============================================================
# Make 3 diagnostic plots
# ============================================================
plt.rcParams.update({'figure.facecolor':'white','axes.facecolor':'#fafafa',
                     'savefig.dpi':140, 'savefig.bbox':'tight'})

# (a) io_resid vs date with R overlay
fig, ax1 = plt.subplots(figsize=(11, 5.5))
ax1.plot(df['utc_emit'], io_resid, color='#d7301f', linewidth=1.4, label='io_resid (jovicentric residual)')
ax1.axhline(0, color='#888', linewidth=0.6)
ax1.set_ylabel('io_resid  (seconds)', color='#d7301f')
ax1.tick_params(axis='y', labelcolor='#d7301f')
ax2 = ax1.twinx()
ax2.plot(df['utc_emit'], R_km/1e6, color='#2c7fb8', linewidth=1.4, alpha=0.8, label='Earth-Io range')
ax2.set_ylabel('Earth-Io range  (×10⁶ km)', color='#2c7fb8')
ax2.tick_params(axis='y', labelcolor='#2c7fb8')
ax1.set_xlabel('Eclipse date')
ax1.set_title(f'Jovicentric eclipse-time residual vs Earth-Io range  (corr = {np.corrcoef(io_resid, R_km)[0,1]:+.3f})')
ax1.xaxis.set_major_locator(mdates.MonthLocator(interval=1))
ax1.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
plt.setp(ax1.get_xticklabels(), rotation=35, ha='right')
fig.savefig('/home/alan/claude/romer_c/diag_1_io_resid_vs_R.png')
plt.close(fig)

# (b) FFT spectrum
fig, ax = plt.subplots(figsize=(11, 5.5))
periods_days = np.zeros_like(freqs)
periods_days[1:] = (1/freqs[1:]) * P_syn
mask = (periods_days > 30) & (periods_days < 2000)
ax.plot(periods_days[mask], power[mask], color='#222', linewidth=1.0)
ax.set_xscale('log')
ax.set_yscale('log')
ax.set_xlabel('Period  (days)')
ax.set_ylabel('FFT power  (s²)')
ax.set_title('Power spectrum of io_resid — locate the periodicities')
for label, period, color in [('Earth year (365.25 d)', 365.25, '#2c7fb8'),
                              ('Jupiter-Earth synodic (398.88 d)', 398.88, '#d7301f'),
                              ('Half year (182.6 d)', 182.6, '#999')]:
    if period < periods_days[mask].max() and period > periods_days[mask].min():
        ax.axvline(period, color=color, linewidth=1.5, linestyle='--', label=label)
ax.legend(loc='upper right')
fig.savefig('/home/alan/claude/romer_c/diag_2_fft_spectrum.png')
plt.close(fig)

# (c) io_resid vs Earth heliocentric longitude
# Approximate Earth heliocentric longitude from date
days_since_perihelion = (df['utc_emit'] - pd.Timestamp('2024-01-03')).dt.total_seconds() / 86400
earth_lon_deg = (days_since_perihelion / 365.25 * 360) % 360

fig, ax = plt.subplots(figsize=(10, 6))
sc = ax.scatter(earth_lon_deg, io_resid, c=R_km/1e6, cmap='viridis', s=20, edgecolor='white', linewidth=0.4)
ax.set_xlabel('Earth heliocentric longitude  (deg, approximate)')
ax.set_ylabel('io_resid  (seconds)')
ax.set_title('io_resid vs Earth\'s position in its orbit')
cb = plt.colorbar(sc); cb.set_label('Earth-Io range  (×10⁶ km)')
ax.axhline(0, color='#888', linewidth=0.6)
fig.savefig('/home/alan/claude/romer_c/diag_3_io_resid_vs_earth_lon.png')
plt.close(fig)

print("\nWrote diagnostic plots:")
print("  diag_1_io_resid_vs_R.png")
print("  diag_2_fft_spectrum.png")
print("  diag_3_io_resid_vs_earth_lon.png")
