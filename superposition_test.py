"""Test the commenter's hypothesis: is the 436 d peak a superposition artifact
of the unresolved 365 d (Earth's year) and 399 d (Sun-Earth-Jupiter synodic)
contributions on a 3-year baseline?

Method
------
1. Use the actual Io eclipse times as the sampling grid.
2. Synthesise pure single-period signals at 365, 399, 4332 d. Confirm where
   Lomb-Scargle puts each peak with this sampling.
3. Synthesise superpositions of (365 + 399), varying amplitude ratios and
   phase offsets. Map where the dominant LS peak lands.
4. Compare to the observed peak at 436 d.

If a plausible (amp, phase) combination of 365 + 399 d puts the peak near
436 d, the commenter's hypothesis is supported: the apparent 436 d period
is the unresolved sum of two real geometric periods, not a new period.
"""
import pickle
import numpy as np
import matplotlib.pyplot as plt
from astropy.timeseries import LombScargle

with open('/home/alan/claude/romer_c/multi_galilean_results.pkl', 'rb') as f:
    R = pickle.load(f)

t_io = R['Io']['t_emits']
t_d  = t_io - t_io[0]
print(f"Io sampling: {len(t_io)} events over {t_d.max():.1f} days "
      f"({t_d.max()/365.25:.2f} years)")
print(f"Frequency resolution ~1/T = {1/t_d.max():.5f} cycles/day")
print(f"Spacing |1/365 - 1/399| = {abs(1/365.256 - 1/398.884):.5f} cycles/day")
print(f"Ratio (resolution / separation) = {(1/t_d.max())/abs(1/365.256 - 1/398.884):.2f}\n")

freqs = np.linspace(1/1500, 1/3.5, 30000)
periods = 1/freqs
band = (periods > 200) & (periods < 1000)

def ls_peak_in_band(signal):
    p = LombScargle(t_io, signal).power(freqs)
    ip = np.argmax(p[band])
    return periods[band][ip], p[band][ip], p

# === Test 1: pure single-period signals ===
print("=== Pure single-period probes ===")
for P in [365.256, 398.884, 436.3]:
    sig = np.sin(2*np.pi*t_d/P)
    pk, pwr, _ = ls_peak_in_band(sig)
    print(f"  pure {P:>7.2f} d signal  -> LS peak in band = {pk:>6.1f} d   power = {pwr:.3f}")

# === Test 2: superpositions of (365 + 399) ===
# vary amplitude ratio A_yr/A_syn and phase offset
print("\n=== 365+399 superposition: where does the peak land? ===")
print("A_syn = 1 fixed; A_yr varied; phase_yr varied")
print(f"{'A_yr':>6}  {'phi_yr (rad)':>14}  {'LS peak (d)':>12}  {'power':>7}")
results = []
for A_yr in [0.0, 0.25, 0.5, 0.6, 0.7, 0.8, 1.0, 1.5, 2.0]:
    for phi_yr in [0.0, np.pi/4, np.pi/2, 3*np.pi/4, np.pi, -np.pi/2]:
        sig = np.sin(2*np.pi*t_d/398.884) + A_yr * np.sin(2*np.pi*t_d/365.256 + phi_yr)
        pk, pwr, _ = ls_peak_in_band(sig)
        results.append((A_yr, phi_yr, pk, pwr))
        print(f"  {A_yr:>6.2f}  {phi_yr:>+14.4f}  {pk:>12.1f}  {pwr:>7.3f}")

# === Plot: heatmap of peak location vs (A_yr, phi_yr) ===
A_vals   = np.linspace(0, 2.0, 41)
phi_vals = np.linspace(-np.pi, np.pi, 73)
peak_grid = np.zeros((len(A_vals), len(phi_vals)))
power_grid= np.zeros_like(peak_grid)
for i, A_yr in enumerate(A_vals):
    for j, phi_yr in enumerate(phi_vals):
        sig = np.sin(2*np.pi*t_d/398.884) + A_yr * np.sin(2*np.pi*t_d/365.256 + phi_yr)
        pk, pwr, _ = ls_peak_in_band(sig)
        peak_grid[i, j] = pk
        power_grid[i, j] = pwr

fig, axes = plt.subplots(1, 2, figsize=(15, 6))
im0 = axes[0].pcolormesh(phi_vals, A_vals, peak_grid, cmap='RdYlBu_r',
                          vmin=350, vmax=500, shading='auto')
axes[0].set_xlabel("phase offset of Earth's year component  (rad)")
axes[0].set_ylabel("amplitude ratio  A(year) / A(synodic)")
axes[0].set_title("LS peak period (200–1000 d band) of  sin(2πt/399) + A·sin(2πt/365 + φ)")
cbar0 = plt.colorbar(im0, ax=axes[0], label='LS peak period (days)')
# overlay contour at observed 436 d
cs = axes[0].contour(phi_vals, A_vals, peak_grid, levels=[436.3],
                     colors='black', linewidths=2)
axes[0].clabel(cs, fmt='436 d (observed Io peak)', fontsize=10)

im1 = axes[1].pcolormesh(phi_vals, A_vals, power_grid, cmap='viridis',
                          shading='auto')
axes[1].set_xlabel("phase offset of Earth's year component  (rad)")
axes[1].set_ylabel("amplitude ratio  A(year) / A(synodic)")
axes[1].set_title("LS power at the dominant peak")
cbar1 = plt.colorbar(im1, ax=axes[1], label='LS power')

fig.suptitle("Test of commenter hypothesis: does superposition of 365 + 399 d on the actual\n"
             "Io sampling produce a 436 d peak?  (If yes, 'new period' is just unresolved sum)",
             fontsize=14, fontweight='bold')
fig.tight_layout()
fig.savefig('/home/alan/claude/romer_c/superposition_test_heatmap.png', dpi=180,
            bbox_inches='tight')
plt.close(fig)

# Find the (A, phi) combinations that give peak closest to 436 d
mask_436 = np.abs(peak_grid - 436.3) < 5  # within 5 d of observed peak
if mask_436.any():
    print(f"\nCombinations producing peak within 5 d of 436 d  ({mask_436.sum()} of {peak_grid.size}):")
    for i, A_yr in enumerate(A_vals):
        for j, phi_yr in enumerate(phi_vals):
            if mask_436[i, j]:
                print(f"  A_yr/A_syn = {A_yr:>4.2f}, phi_yr = {phi_yr:>+5.2f} rad   "
                      f"-> peak {peak_grid[i,j]:.1f} d")
else:
    print("\nNo (A, phi) combination produces a peak within 5 d of 436 d.")

print("\nWrote superposition_test_heatmap.png")
