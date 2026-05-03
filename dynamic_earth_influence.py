"""Dynamic analysis: can Earth's gravity perturb Io enough to produce the
observed ~200 s synodic-period residual in jovicentric eclipse times?

Strategy
--------
1. Compute the gravitational acceleration Earth exerts on Jupiter and on Io.
2. The relevant quantity for Io's phase is the *differential* (tidal) accel
   of Io relative to Jupiter:  Δa = 2 G M_E r_IJ / r_EJ^3 .
3. Convert to a quasi-static displacement and timing shift.
4. RECIPROCAL: do the same calculation for Jupiter perturbing Earth's Moon.
   Same physics (outer body perturbing an inner planet-moon pair), same
   geometric distance r_EJ, just swap M_E <-> M_J and r_IJ <-> r_EM.
5. Anchor: Sun-on-Earth-Moon, the standard calibration where the analogous
   third-body perturbation is large, well-measured, and central to lunar
   theory (Brown / Hill terms: parallactic inequality, evection, variation).
6. Compare predicted Io timing shift to the observed ~200 s residual, and
   ask whether the reciprocal Moon signal (which would be much larger) is
   actually present.
"""
import numpy as np
import matplotlib.pyplot as plt

# ---------- constants ----------
G    = 6.67430e-11      # m^3 / (kg s^2)
M_E  = 5.972e24         # kg
M_S  = 1.989e30
M_J  = 1.898e27
M_M  = 7.342e22

AU       = 1.495978707e11
r_EJ_opp  = 4.20 * AU     # Earth-Jupiter at opposition (~minimum)
r_EJ_mean = 5.20 * AU     # Earth-Jupiter mean
r_EJ_conj = 6.20 * AU     # Earth-Jupiter at conjunction (~maximum)
r_IJ     = 4.218e8        # Io-Jupiter mean (m)
r_EM     = 3.844e8        # Earth-Moon
r_ES     = 1.000 * AU     # Earth-Sun

P_Io   = 152_853.5                # s (1.769 d)
P_Moon = 27.32 * 86400.0          # s (sidereal)
om_Io  = 2*np.pi / P_Io
om_M   = 2*np.pi / P_Moon

OBS_RES_S = 200.0   # observed peak amplitude of detrended io_resid

# ---------- Earth perturbing the Io-Jupiter system ----------
def earth_on_IoJup(r_EJ):
    a_E_on_J     = G * M_E / r_EJ**2                # direct, on Jupiter
    a_E_on_I     = G * M_E / r_EJ**2                # direct, on Io (≈same)
    da_tidal     = 2 * G * M_E * r_IJ / r_EJ**3     # differential on Io rel Jupiter
    a_J_on_I     = G * M_J / r_IJ**2                # Jupiter's grip on Io
    frac         = da_tidal / a_J_on_I
    disp_radial  = da_tidal / om_Io**2              # quasi-static displacement
    v_Io         = om_Io * r_IJ
    dt_along     = disp_radial / v_Io               # along-track timing shift
    return dict(a_E_on_J=a_E_on_J, a_E_on_I=a_E_on_I, da_tidal=da_tidal,
                a_J_on_I=a_J_on_I, frac=frac, disp_radial=disp_radial,
                v_Io=v_Io, dt_along=dt_along)

# ---------- Jupiter perturbing the Earth-Moon system (RECIPROCAL) ----------
def jupiter_on_EarthMoon(r_EJ):
    a_J_on_E   = G * M_J / r_EJ**2                  # direct, on Earth
    da_tidal   = 2 * G * M_J * r_EM / r_EJ**3       # differential on Moon rel Earth
    a_E_on_M   = G * M_E / r_EM**2                  # Earth's grip on Moon
    frac       = da_tidal / a_E_on_M
    disp       = da_tidal / om_M**2
    v_M        = om_M * r_EM
    dt_along   = disp / v_M
    return dict(a_J_on_E=a_J_on_E, da_tidal=da_tidal, a_E_on_M=a_E_on_M,
                frac=frac, disp=disp, v_M=v_M, dt_along=dt_along)

# ---------- Sun perturbing the Earth-Moon system (calibration anchor) ----------
def sun_on_EarthMoon():
    a_S_on_E  = G * M_S / r_ES**2
    da_tidal  = 2 * G * M_S * r_EM / r_ES**3
    a_E_on_M  = G * M_E / r_EM**2
    frac      = da_tidal / a_E_on_M
    disp      = da_tidal / om_M**2
    v_M       = om_M * r_EM
    dt_along  = disp / v_M
    return dict(a_S_on_E=a_S_on_E, da_tidal=da_tidal, a_E_on_M=a_E_on_M,
                frac=frac, disp=disp, v_M=v_M, dt_along=dt_along)

opp = earth_on_IoJup(r_EJ_opp)
mn  = earth_on_IoJup(r_EJ_mean)
con = earth_on_IoJup(r_EJ_conj)
JM_opp = jupiter_on_EarthMoon(r_EJ_opp)   # reciprocal at same distance
JM_mn  = jupiter_on_EarthMoon(r_EJ_mean)
sm  = sun_on_EarthMoon()

# Acceleration that *would* be required to produce the observed 200 s shift.
# Compare to Earth's MAXIMUM tidal reach (opposition) — kindest case for Earth.
required_disp = opp['v_Io'] * OBS_RES_S
required_a    = required_disp * om_Io**2
shortfall     = required_a / opp['da_tidal']

print("="*78)
print("DYNAMIC ANALYSIS — Earth's gravitational influence on Io")
print("="*78)

print("\nEarth on Jupiter-Io system  (at Earth-Jupiter mean distance 5.2 AU):")
print(f"  Direct accel of Earth on Jupiter:           {mn['a_E_on_J']:.3e} m/s^2")
print(f"  Direct accel of Earth on Io:                {mn['a_E_on_I']:.3e} m/s^2")
print(f"  Differential (tidal) accel on Io rel Jup:   {mn['da_tidal']:.3e} m/s^2")
print(f"  Jupiter's grip on Io:                       {mn['a_J_on_I']:.3e} m/s^2")
print(f"  Tidal / Jupiter ratio:                      {mn['frac']:.3e}")
print(f"  Quasi-static Io displacement:               {mn['disp_radial']*1e3:.3f} mm")
print(f"  Implied along-track timing shift:           {mn['dt_along']*1e9:.3f} ns")

print("\nRange across opposition (4.2 AU) to conjunction (6.2 AU):")
for tag, d in [('opposition', opp), ('mean', mn), ('conjunction', con)]:
    print(f"  {tag:12s}  Δa = {d['da_tidal']:.2e} m/s^2   "
          f"disp = {d['disp_radial']*1e3:.3f} mm   dt = {d['dt_along']*1e9:.3f} ns")

print("\nRECIPROCAL: Jupiter on Earth-Moon system  (at same Earth-Jupiter opposition distance):")
print(f"  Direct accel of Jupiter on Earth:           {JM_opp['a_J_on_E']:.3e} m/s^2")
print(f"  Differential (tidal) accel on Moon rel E:   {JM_opp['da_tidal']:.3e} m/s^2")
print(f"  Earth's grip on Moon:                       {JM_opp['a_E_on_M']:.3e} m/s^2")
print(f"  Tidal / Earth ratio:                        {JM_opp['frac']:.3e}")
print(f"  Quasi-static Moon displacement:             {JM_opp['disp']:.3e} m  ({JM_opp['disp']:.1f} m)")
print(f"  Implied along-track Moon timing shift:      {JM_opp['dt_along']*1e3:.3f} ms")
print(f"  Reciprocal Jupiter-on-Moon vs Earth-on-Io:  Jupiter-on-Moon is {JM_opp['frac']/opp['frac']:.2e} x stronger")

print("\nANCHOR: Sun on Earth-Moon system  (a real, measured perturbation):")
print(f"  Direct accel of Sun on Earth:               {sm['a_S_on_E']:.3e} m/s^2")
print(f"  Differential (tidal) accel on Moon rel E:   {sm['da_tidal']:.3e} m/s^2")
print(f"  Earth's grip on Moon:                       {sm['a_E_on_M']:.3e} m/s^2")
print(f"  Tidal / Earth ratio:                        {sm['frac']:.3e}  ({sm['frac']*100:.2f}%)")
print(f"  Quasi-static Moon displacement:             {sm['disp']:.3e} m  ({sm['disp']/1e3:.1f} km)")
print(f"  Implied along-track timing shift:           {sm['dt_along']:.3e} s")

print("\nObserved residual vs gravitational prediction (Earth on Io):")
print(f"  Observed peak |io_resid|:                   {OBS_RES_S:.0f} s")
print(f"  Implied along-track Io displacement:        {required_disp/1e3:.0f} km")
print(f"  Implied required tidal acceleration:        {required_a:.3e} m/s^2")
print(f"  Earth's actual maximum tidal accel:         {opp['da_tidal']:.3e} m/s^2")
print(f"  Shortfall factor (required / actual):       {required_a/opp['da_tidal']:.2e}")

print("\nRatio of perturbative strength, all three systems:")
print(f"  Sun on Moon       (Δa / a_primary):         {sm['frac']:.3e}  (1.13 % — measured in lunar theory)")
print(f"  Jupiter on Moon   (Δa / a_primary):         {JM_opp['frac']:.3e}  (the RECIPROCAL of Earth-on-Io)")
print(f"  Earth on Io       (Δa / a_primary):         {opp['frac']:.3e}")
print(f"\n  Jupiter-on-Moon / Earth-on-Io = {JM_opp['frac']/opp['frac']:.2e}  (Jupiter is heavier, so the reciprocal effect on Moon is stronger)")
print(f"  Sun-on-Moon / Jupiter-on-Moon = {sm['frac']/JM_opp['frac']:.2e}  (Sun is closer and heavier still)")

# ---------- Plot: orders-of-magnitude comparison ----------
plt.rcParams.update({
    'figure.facecolor':'white', 'axes.facecolor':'#f7f7f9',
    'axes.edgecolor':'#1a1a1a', 'axes.linewidth':1.4,
    'savefig.dpi':220, 'savefig.bbox':'tight',
    'axes.titlesize':16, 'axes.titleweight':'bold',
    'axes.labelsize':13,
})

fig, ax = plt.subplots(figsize=(13, 8.5))
labels = [
    'Sun on Moon\n(known, in lunar theory)',
    'Jupiter on Moon\n(reciprocal, at opposition)',
    'Earth on Io\n(at opposition, max)',
    'Earth on Io required\nto explain ~200 s signal',
]
values = [sm['frac'], JM_opp['frac'], opp['frac'], required_a / opp['a_J_on_I']]
colors = ['#2c7fb8', '#7a4ea0', '#3a3a3a', '#b8001f']

bars = ax.barh(labels, values, color=colors, edgecolor='black', linewidth=1.0, height=0.6)
ax.set_xscale('log')
ax.set_xlabel('Tidal perturbation / primary gravitational grip   (log scale)')
ax.set_title("Gravitational reach: three real systems vs what would be required to explain the Io signal")

for bar, v in zip(bars, values):
    ax.text(v * 1.4, bar.get_y() + bar.get_height()/2, f'{v:.2e}',
            va='center', ha='left', fontsize=11, fontweight='bold')

ax.axvline(1.0, color='#888', linestyle='--', linewidth=1.0)
ax.text(1.1, 3.6, '100% of primary grip', color='#888', fontsize=10, va='top')

# Push annotation below the plot area so it doesn't overlap any bar.
fig.text(0.06, -0.04,
        f"Reciprocal check:  if Earth's pull on Io produced a 200 s signal, then Jupiter's pull on Earth's Moon\n"
        f"(which is {JM_opp['frac']/opp['frac']:.0e} x stronger as a fractional perturbation, by direct calculation) would produce\n"
        f"a comparably anchored synodic signal in the lunar ephemeris.  None is observed.\n"
        f"To produce the observed 200 s Io residual, Earth's tidal reach would have to be {shortfall:.0e} x its\n"
        f"actual value — equivalent to placing {shortfall:.0e} Earth masses where Earth actually sits.",
        va='top', ha='left',
        fontsize=10.5, family='monospace',
        bbox=dict(boxstyle='round,pad=0.55', fc='#fff4e0', ec='#b8001f', lw=1.2))

fig.savefig('/home/alan/claude/romer_c/dyn_earth_influence_bars.png')
plt.close(fig)

# ---------- Plot: tidal acceleration vs Earth-Jupiter distance over a synodic cycle ----------
r_grid = np.linspace(r_EJ_opp, r_EJ_conj, 200)
da_grid = 2 * G * M_E * r_IJ / r_grid**3
dt_grid = (da_grid / om_Io**2) / (om_Io * r_IJ)   # ns per peak

fig, ax = plt.subplots(figsize=(13, 6))
ax.plot(r_grid/AU, da_grid, color='#3a3a3a', linewidth=2.0, label='Earth tidal accel on Io')
ax.set_xlabel('Earth-Jupiter distance  (AU)')
ax.set_ylabel('Tidal acceleration on Io  (m/s$^2$)', color='#3a3a3a')
ax.set_yscale('log')
ax2 = ax.twinx()
ax2.plot(r_grid/AU, dt_grid*1e9, color='#b8001f', linewidth=2.0, linestyle='--',
         label='Implied timing shift')
ax2.set_ylabel('Implied along-track timing shift  (nanoseconds)', color='#b8001f')
ax2.set_yscale('log')
ax2.grid(False)

ax.axhline(required_a, color='#b8001f', linewidth=1.5, alpha=0.6)
ax.text(5.2, required_a*1.2, f'Required to explain 200 s residual ({required_a:.2e} m/s²)',
        color='#b8001f', fontsize=10, ha='center')

ax.set_title("Earth's tidal acceleration on Io across a synodic cycle vs what's required")
fig.savefig('/home/alan/claude/romer_c/dyn_earth_tidal_vs_distance.png')
plt.close(fig)

# Copy to vault Attachments
import shutil
ATT = '/home/alan/Documents/multi_2/Attachments'
shutil.copy('/home/alan/claude/romer_c/dyn_earth_influence_bars.png',
            f'{ATT}/DynEarth_bars.png')
shutil.copy('/home/alan/claude/romer_c/dyn_earth_tidal_vs_distance.png',
            f'{ATT}/DynEarth_tidal_vs_distance.png')

print("\nWrote two plots to Attachments (DynEarth_*.png)")
