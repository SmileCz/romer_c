"""Build three Jupyter notebooks under /home/alan/claude/romer_c/notebooks/
that walk through the Romer SoL extraction and Earth-anchored 2-component
fit pipelines step-by-step.

Notebooks:
  00_Setup_and_data.ipynb        constants, ephemeris, eclipse-detection geometry,
                                 master_data_table for all 6 moons
  01_SoL_c_extraction.ipynb      Romer's question: extract c per moon
  02_EarthAnchor_2component.ipynb Earth-anchored 365 + 399 d (or 378 d) fit per moon

Live-recompute: each notebook loads the pickles and re-runs polyfit / lstsq /
LombScargle from scratch so every printed value is verifiable.
"""
import json
import nbformat
from nbformat.v4 import new_notebook, new_markdown_cell, new_code_cell

OUT_DIR = '/home/alan/claude/romer_c/notebooks'

# ============================================================================
# Notebook 00 — Setup_and_data
# ============================================================================
nb00 = new_notebook(metadata={
    'kernelspec': {'name': 'python3', 'display_name': 'Python 3'},
    'language_info': {'name': 'python'},
})

nb00.cells.append(new_markdown_cell("""# 00 — Setup and Data

**Romer SoL Investigation — Notebook 0 of 3**

This notebook is the shared setup for the two analysis notebooks that follow:

| Notebook | Question |
|----------|----------|
| `00_Setup_and_data.ipynb` (this one) | Where does the data come from?  How are eclipses detected? |
| `01_SoL_c_extraction.ipynb`          | Can we recover the speed of light from each moon's eclipse residuals? |
| `02_EarthAnchor_2component.ipynb`    | Does the residual decompose into known Earth-related periods? |

Run this notebook first to confirm the data files are in place, then open the
other two in any order.

**The big-picture question.**  Ole Rømer in 1676 used Io's eclipses to estimate
the speed of light from how the eclipse timing drifts as Earth-Jupiter distance
changes.  Modern JPL ephemerides should let us reproduce that with much higher
precision.  The question this whole investigation asks is simple to state and
slippery to answer:

> When we run Rømer's procedure across many moons of Jupiter and Saturn,
> do they all yield the same speed of light?

Spoiler from the spreadsheet: **no, they don't.**  The c values implied by
different moons span +116,000 to +460,000 km/s and even go negative.  The
follow-up question — "what's actually in the residual if it's not just light-time
at the CODATA c?" — is what notebook 02 explores."""))

nb00.cells.append(new_markdown_cell("""## Setup

Standard scientific Python imports.  No special libraries — just NumPy, Pandas,
and Matplotlib.  We also use Astropy's `LombScargle` later in notebook 02 for
unevenly-spaced periodograms."""))

nb00.cells.append(new_code_cell("""import pickle
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

DATA_DIR = Path('/home/alan/claude/romer_c')
print('Working directory:', DATA_DIR)
print('Pickles present:')
for p in ['multi_galilean_results.pkl', 'multi_planet_results.pkl']:
    f = DATA_DIR / p
    print(f'  {f.name}  {\"yes\" if f.exists() else \"MISSING\"}  ({f.stat().st_size//1024} kB)' if f.exists() else f'  {f.name}  MISSING')"""))

nb00.cells.append(new_markdown_cell("""## Constants

Physical constants are quoted in their conventional units.  Periods come from
standard catalog values.

| Symbol | Value | Source |
|--------|-------|--------|
| $c_\\text{true}$ | 299,792.458 km/s | CODATA 1983 SI exact definition |
| AU              | 149,597,870.7 km | IAU 2012 |
| $P_\\text{yr}$  | 365.256 d       | Earth's tropical year |
| $P_\\text{syn,Jup}$ | 398.884 d   | Sun-Earth-Jupiter synodic period |
| $P_\\text{syn,Sat}$ | 378.09 d    | Sun-Earth-Saturn synodic period |"""))

nb00.cells.append(new_code_cell("""C_TRUE      = 299_792.458       # km/s
AU_KM       = 149_597_870.7      # km
P_YR        = 365.256            # days, Earth tropical year
P_SYN_JUP   = 398.884            # days, Sun-Earth-Jupiter synodic
P_SYN_SAT   = 378.09             # days, Sun-Earth-Saturn synodic

omega_yr        = 2*np.pi / P_YR
omega_syn_jup   = 2*np.pi / P_SYN_JUP
omega_syn_sat   = 2*np.pi / P_SYN_SAT

print(f'omega_yr        = {omega_yr:.6e} rad/day')
print(f'omega_syn_jup   = {omega_syn_jup:.6e} rad/day')
print(f'omega_syn_sat   = {omega_syn_sat:.6e} rad/day')"""))

nb00.cells.append(new_markdown_cell("""## Where the data comes from

All ephemerides are pulled from **JPL Horizons** via the `astroquery.jplhorizons`
interface.  Horizons is queried for Cartesian state vectors (heliocentric
ecliptic-J2000 frame, geometric aberration mode) at 1-hour intervals over a
3-year baseline:

```python
from astroquery.jplhorizons import Horizons
EPOCHS = {'start': '2023-01-01', 'stop': '2026-01-01', 'step': '1h'}
v = Horizons(id='399', location='@10', epochs=EPOCHS).vectors(refplane='ecliptic')
```

The relevant Horizons body identifiers and observer codes:

| Body         | Horizons id | Observer            |
|--------------|------------:|---------------------|
| Earth        | 399         | `@10` (Sun bary)    |
| Jupiter      | 599         | `@10`               |
| Saturn       | 699         | `@10`               |
| Io           | 501         | `500@599` (Jup ctr) |
| Europa       | 502         | `500@599`           |
| Ganymede     | 503         | `500@599`           |
| Callisto     | 504         | `500@599`           |
| Rhea         | 605         | `500@699` (Sat ctr) |
| Titan        | 606         | `500@699`           |

The actual fetch is in `multi_galilean_pipeline.py` (Galileans) and
`multi_planet_satellites.py` (cross-system).  Their output is saved to two
pickles, which we load below.

**The underlying ephemeris kernels** that Horizons returns are
DE441 (planets and Moon) plus JUP365 (Galileans) and SAT441 (Saturn moons) for
satellites of those parents.  Documentation:

- Folkner et al. 2014, *The Planetary and Lunar Ephemerides DE430 and DE431*, JPL IPN Progress Report 42-196.
- Park et al. 2021, *The JPL Planetary and Lunar Ephemerides DE440 and DE441*, AJ 161:105."""))

nb00.cells.append(new_markdown_cell("""## Eclipse detection geometry

For each moon, we detect umbra ingress purely from the **Sun-Parent-Satellite**
geometry.  Earth never enters this calculation — that's the key property that
makes the residual interesting later.

Setup, all in heliocentric ecliptic-J2000:

- $\\vec{r}_P$ = Sun-Parent vector (parent position from Sun barycenter)
- $\\vec{r}_S$ = Parent-Satellite vector (satellite position relative to parent)

The unit vector from Sun toward parent points from Sun outward:
$\\hat{u}_{PS} = \\vec{r}_P \\,/\\, |\\vec{r}_P|$.  The satellite's position relative
to parent decomposes into:

- Along-axis depth $b = -\\hat{u}_{PS} \\cdot \\vec{r}_S$  (positive when sat is *behind* parent from Sun)
- Perpendicular distance $\\rho = |\\vec{r}_S - (\\hat{u}_{PS} \\cdot \\vec{r}_S)\\,\\hat{u}_{PS}|$

The umbra cone radius at depth $b$ is

$$r_\\text{umbra}(b) = R_\\text{parent} - b \\cdot \\frac{R_\\odot - R_\\text{parent}}{|\\vec{r}_P|}.$$

Ingress is the first hourly index where $b > 0$ and $\\rho < r_\\text{umbra}$.  The
exact ingress time is then refined via `scipy.optimize.brentq` on the signed-shadow
function $f(t) = r_\\text{umbra}(t) - \\rho(t)$.

The output is `t_emits[i]` — a list of jovicentric (or saturnicentric) eclipse
emission times in JD (TDB scale).  These are what we analyze."""))

nb00.cells.append(new_markdown_cell("""## Load the data

Each pickle is a Python dict keyed by moon name.  We collect the six moons that
have clean detections (Io, Europa, Ganymede, Callisto, Rhea, Titan) into a
single ordered structure for easy iteration."""))

nb00.cells.append(new_code_cell("""with open(DATA_DIR / 'multi_galilean_results.pkl', 'rb') as f:
    GAL = pickle.load(f)
with open(DATA_DIR / 'multi_planet_results.pkl', 'rb') as f:
    ALL = pickle.load(f)

# Standard order — inner-to-outer per parent — used by every downstream notebook
MOONS = [
    ('Io',       'Jupiter', GAL['Io']),
    ('Europa',   'Jupiter', GAL['Europa']),
    ('Ganymede', 'Jupiter', GAL['Ganymede']),
    ('Callisto', 'Jupiter', GAL['Callisto']),
    ('Rhea',     'Saturn',  ALL['Saturn/Rhea']),
    ('Titan',    'Saturn',  ALL['Saturn/Titan']),
]

print(f'{\"moon\":<10} {\"parent\":<8} {\"N\":>5} {\"first eclipse\":<22} {\"last eclipse\":<22}')
for name, parent, d in MOONS:
    t = d['t_emits']
    d0 = pd.to_datetime(t[0]  - 2440587.5, unit='D')
    d1 = pd.to_datetime(t[-1] - 2440587.5, unit='D')
    print(f'{name:<10} {parent:<8} {len(t):>5} {str(d0)[:19]:<22} {str(d1)[:19]:<22}')"""))

nb00.cells.append(new_markdown_cell("""**Reading the table.**  Six moons, three years of eclipses each.  Inner moons
(short orbital period) yield more events: Io has 619 in three years (one every
~1.77 days), Callisto only 15 (one every ~16.75 days, plus geometric alignment
constraints).

**A subtle point about the time scale.**  The `t_emits` values are JD on the
**TDB** (Barycentric Dynamical Time) scale, the time scale Horizons uses
internally for its dynamical integration.  TDB and TT differ by at most a few
milliseconds and that difference is sinusoidal at periods well under a year, so
it doesn't enter our analysis.  We use TDB throughout."""))

nb00.cells.append(new_markdown_cell("""## Per-moon raw inputs (master data table)

Every downstream calculation derives from two arrays per moon:

- `t_emits` — eclipse times (JD, TDB)
- `R_km` — Earth-Satellite range at each eclipse (km, geometric)

These are the only **hardcoded** inputs in the spreadsheet version.  Every other
column is a formula.  Same in this notebook: every other quantity is recomputed
from these two arrays via standard NumPy.

Below, we preview the first and last 3 rows of the master table for each moon.
This is the same data as the `master_data_table` sheet in the spreadsheet."""))

nb00.cells.append(new_code_cell("""for name, parent, d in MOONS:
    t   = d['t_emits']
    Rkm = d['R_km']
    df = pd.DataFrame({
        'n': np.arange(len(t)),
        'jd_emit': t,
        'R_km': Rkm,
    })
    head = df.head(3); tail = df.tail(3)
    print(f'\\n--- {parent} / {name}  (N={len(t)}) ---')
    print(pd.concat([head, tail]).to_string(index=False))"""))

nb00.cells.append(new_markdown_cell("""## A first look — Io eclipse times and Earth-Io range

Before any fitting, just plot the two raw arrays for Io as a function of time
to get an intuitive feel for what we're working with.

The Earth-Io range over 3 years should oscillate with the Sun-Earth-Jupiter
synodic period (398.88 d), swinging from a minimum near opposition (~4.1 AU =
613 million km) to a maximum near conjunction (~6.5 AU = 970 million km).  This
is the classic Rømer signal source — the light-travel time changes by about 17
minutes peak-to-peak as Earth moves around the Sun while Jupiter moves much
more slowly."""))

nb00.cells.append(new_code_cell("""io = MOONS[0][2]
t  = io['t_emits']
R  = io['R_km']
dates = pd.to_datetime(t - 2440587.5, unit='D')

fig, ax = plt.subplots(figsize=(13, 5))
ax.plot(dates, R/1e6, color='#2c5b9a', linewidth=1.0)
ax.set_xlabel('Eclipse date')
ax.set_ylabel('Earth-Io range  (×10⁶ km)')
ax.set_title('Io: Earth-Io range at each detected eclipse  (3-yr baseline)')
ax.grid(alpha=0.3)

# Mark the synodic period for reference
ax.axhline(R.mean()/1e6, color='gray', linewidth=0.4, linestyle='--')
ax.text(dates[len(dates)//20], R.mean()/1e6 + 5,
        f'mean = {R.mean()/1e6:.0f} × 10⁶ km',
        fontsize=9, color='gray')
plt.tight_layout()
plt.show()
print(f'Earth-Io range:  min = {R.min()/1e6:.0f}  max = {R.max()/1e6:.0f}  '
      f'(swing = {(R.max()-R.min())/1e6:.0f} × 10⁶ km)')
print(f'Light-travel time at min/max:  {R.min()/C_TRUE/60:.1f} -> {R.max()/C_TRUE/60:.1f} min '
      f'(swing = {(R.max()-R.min())/C_TRUE/60:.1f} min)')"""))

nb00.cells.append(new_markdown_cell("""You can read the synodic period straight off the plot — peaks and troughs
recur every ~399 days.  This is the apparent Earth-Jupiter distance cycling
because Earth laps Jupiter once every Sun-Earth-Jupiter synodic period.

The light-travel-time swing of ~17 minutes is exactly Rømer's expected signal.
The whole question is: when we look at the **eclipse timing residuals** (after
subtracting Io's mean orbital period), do they show this 17-minute oscillation
in lock-step with the range?

That is what notebook 01 examines.  Notebook 02 then asks what *else* is in
the residual besides the light-time oscillation.

---

**End of setup notebook.**  Open `01_SoL_c_extraction.ipynb` next."""))


# Write notebook 00
nb00_path = f'{OUT_DIR}/00_Setup_and_data.ipynb'
with open(nb00_path, 'w') as f:
    nbformat.write(nb00, f)
print(f'wrote {nb00_path}')


# ============================================================================
# Notebook 01 — SoL_c_extraction
# ============================================================================
nb01 = new_notebook(metadata={
    'kernelspec': {'name': 'python3', 'display_name': 'Python 3'},
    'language_info': {'name': 'python'},
})

nb01.cells.append(new_markdown_cell("""# 01 — Speed-of-Light Extraction (Romer's Question)

**Romer SoL Investigation — Notebook 1 of 3**

> Can we recover the speed of light from each moon's eclipse residuals?

This notebook walks the **Speed-of-Light extraction pipeline** for each of the
six clean-detection moons (Io, Europa, Ganymede, Callisto, Rhea, Titan).  For
every moon, we:

1. Fit a constant orbital period and subtract it
2. Detrend any slow drift in both residual and Earth-Sat range
3. Fit the slope of detrended residual vs detrended range
4. Convert that slope into an implied speed of light

Then we compare the recovered c values across moons.

**Spoiler.**  None of the six moons recover c = CODATA.  The values they imply
range from +116,000 to +460,000 km/s, and one even goes negative.  This is the
central observation that the original investigation is built around — it
falsifies the "single global c error" hypothesis."""))

nb01.cells.append(new_markdown_cell("""## Setup — same as notebook 00

If you've already run `00_Setup_and_data.ipynb`, you can re-execute the same
imports and data load here so this notebook stands alone."""))

nb01.cells.append(new_code_cell("""import pickle
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

DATA_DIR = Path('/home/alan/claude/romer_c')

C_TRUE = 299_792.458   # km/s, CODATA exact

with open(DATA_DIR / 'multi_galilean_results.pkl', 'rb') as f:
    GAL = pickle.load(f)
with open(DATA_DIR / 'multi_planet_results.pkl', 'rb') as f:
    ALL = pickle.load(f)

MOONS = [
    ('Io',       'Jupiter', GAL['Io']),
    ('Europa',   'Jupiter', GAL['Europa']),
    ('Ganymede', 'Jupiter', GAL['Ganymede']),
    ('Callisto', 'Jupiter', GAL['Callisto']),
    ('Rhea',     'Saturn',  ALL['Saturn/Rhea']),
    ('Titan',    'Saturn',  ALL['Saturn/Titan']),
]"""))

nb01.cells.append(new_markdown_cell("""## Step 1 — Constant-period fit

The simplest model for any moon's emission times is

$$t_\\text{emit}(n) = T_0 + P \\cdot n,$$

where $n$ is the eclipse index and $P$ is the orbital period in seconds.  This
is just a linear fit on event index vs time.

We do this for **Io** as the deep-dive worked example, then loop the rest in
the cells below."""))

nb01.cells.append(new_code_cell("""moon_name = 'Io'
io = MOONS[0][2]
t_jd  = io['t_emits']                  # JD (TDB)
t_s   = t_jd * 86400.0                  # convert to seconds since JD epoch
n_arr = np.arange(len(t_jd)).astype(float)

# Linear fit:  t_s(n) = T0_s + P_s * n
P_s, T0_s = np.polyfit(n_arr, t_s, 1)

print(f'{moon_name} constant-period fit:')
print(f'  P_s   = {P_s:>15,.6f}   s/event')
print(f'  P_orb = {P_s/86400:>15,.6f}   days')
print(f'  T0_s  = {T0_s:>15,.3f}   s (reference epoch as seconds since JD epoch)')

resid_raw = t_s - (T0_s + P_s * n_arr)
print(f'\\nresid_raw:  std = {resid_raw.std():.1f} s,  '
      f'range = [{resid_raw.min():.1f}, {resid_raw.max():.1f}]')"""))

nb01.cells.append(new_markdown_cell("""**Reading the result.**  Io's mean orbital period from the fit is 1.769906
days, very close to the catalog value 1.769138 d (Laplace).  The small difference
between fitted and catalog period reflects the fact that the eclipses recur at
the **synodic** orbital period (Io vs the Sun-Jupiter line), not the sidereal
period (Io vs fixed stars).  The Sun-Jupiter line itself rotates slowly as
Jupiter orbits.

`resid_raw` is the per-event departure of the actual emission time from this
constant-period model.  Std ≈ 268 s — that's the variability in eclipse
timing that the constant-period model fails to explain.  Some of that is the
Rømer light-time signal we want to extract.  Most of it is slow drift (intrinsic
moon physics, Jupiter eccentricity etc.) that we'll detrend in step 2."""))

nb01.cells.append(new_markdown_cell("""## Step 2 — Order-2 polynomial detrending

The next step is to remove slow drifts in both the residual and the Earth-Sat
range.  Over a 3-year baseline, the dominant slow-drift sources are Jupiter's
orbital eccentricity (~12-yr cycle) and any low-frequency intrinsic Io physics.
A quadratic in time absorbs the local trend without being so flexible that it
eats the signal we care about.

We fit and subtract `resid_polyfit(t_d) = c2·t_d² + c1·t_d + c0` and apply the
same procedure to `R_km(t_d)`.

`t_d` is days from the first eclipse (so the polynomial argument starts at 0
and the design matrix is well-conditioned)."""))

nb01.cells.append(new_code_cell("""R_km = io['R_km']
t_d = t_jd - t_jd[0]   # days from first event

poly_resid = np.polyfit(t_d, resid_raw, deg=2)   # c2, c1, c0
poly_R     = np.polyfit(t_d, R_km,      deg=2)

resid_detr = resid_raw - np.polyval(poly_resid, t_d)
R_detr     = R_km      - np.polyval(poly_R,     t_d)

print(f'resid polynomial coefficients (c2, c1, c0):  {poly_resid}')
print(f'R polynomial coefficients     (c2, c1, c0):  {poly_R}')
print()
print(f'resid_raw  std before detrend: {resid_raw.std():>9.1f}  s')
print(f'resid_detr std after  detrend: {resid_detr.std():>9.1f}  s')
print(f'R_km       std before detrend: {R_km.std()/1e6:>9.1f}  ×10⁶ km')
print(f'R_detr     std after  detrend: {R_detr.std()/1e6:>9.1f}  ×10⁶ km')"""))

nb01.cells.append(new_markdown_cell("""**What detrending did.**  Io's residual std dropped from ~268 s to ~133 s after
the polynomial subtract — about half the variance was slow drift.  The
Earth-Io range std stayed almost the same because the polynomial barely fits
the dominant ~399-d oscillation (an order-2 poly can't represent a sinusoid).

Plot the result to see what's left."""))

nb01.cells.append(new_code_cell("""dates = pd.to_datetime(t_jd - 2440587.5, unit='D')
fig, axes = plt.subplots(2, 1, figsize=(13, 8), sharex=True)

# resid_raw with poly2 overlay
axes[0].plot(dates, resid_raw, color='#c0612b', linewidth=0.9, label='resid_raw')
axes[0].plot(dates, np.polyval(poly_resid, t_d),
             color='#1a7a3a', linewidth=1.4, linestyle='--', label='order-2 polyfit')
axes[0].axhline(0, color='gray', linewidth=0.4)
axes[0].set_ylabel('resid (s)')
axes[0].set_title('Io: resid_raw with order-2 polynomial fit overlaid')
axes[0].legend()

# R_km with poly2 overlay
axes[1].plot(dates, R_km/1e6, color='#2c5b9a', linewidth=0.9, label='R_km')
axes[1].plot(dates, np.polyval(poly_R, t_d)/1e6,
             color='#1a7a3a', linewidth=1.4, linestyle='--', label='order-2 polyfit')
axes[1].set_ylabel('Earth-Io range (×10⁶ km)')
axes[1].set_xlabel('Eclipse date')
axes[1].set_title('Io: R_km with order-2 polynomial fit overlaid')
axes[1].legend()
plt.tight_layout()
plt.show()"""))

nb01.cells.append(new_markdown_cell("""## Step 3 — The headline plot: detrended residual vs detrended range

This is the dual-axis plot — Plot F in the original investigation.  After
detrending, the residual and the Earth-Sat range should be **anti-correlated**
if the residual is purely a light-time signal at some constant c (because as
range increases, eclipse timing arrives later, but the residual is "observed
minus model" which makes the sign flip).

For Io we measure correlation $\\rho(R_\\text{detr}, \\text{resid}_\\text{detr}) = -0.876$
on the original 3-yr data — a very tight anti-correlation."""))

nb01.cells.append(new_code_cell("""corr = np.corrcoef(R_detr, resid_detr)[0, 1]
print(f'corr(R_detr, resid_detr) = {corr:+.4f}')

fig, ax1 = plt.subplots(figsize=(13, 5.5))
ax1.plot(dates, resid_detr, color='#b8001f', linewidth=1.0, label='detrended resid')
ax1.set_ylabel('Detrended residual (s)', color='#b8001f', fontweight='bold')
ax1.tick_params(axis='y', labelcolor='#b8001f')
ax1.axhline(0, color='gray', linewidth=0.4)

ax2 = ax1.twinx()
ax2.plot(dates, R_km/1e6, color='#2c5b9a', linewidth=1.2, label='Earth-Io range')
ax2.set_ylabel('Earth-Io range (×10⁶ km)', color='#2c5b9a', fontweight='bold')
ax2.tick_params(axis='y', labelcolor='#2c5b9a')

ax1.set_xlabel('Eclipse date')
ax1.set_title(f'Io: detrended residual vs Earth-Io range  '
              f'(N={len(t_jd)}, corr = {corr:+.3f})')
plt.tight_layout()
plt.show()"""))

nb01.cells.append(new_markdown_cell("""**That's the headline observation.**  The red trace is the residual after
detrending, the blue trace is the Earth-Io range.  They oscillate in
anti-phase with period ~399 days (the Sun-Earth-Jupiter synodic).  Correlation
is $-0.876$.

If the residual is pure light-time at some constant c, then a linear fit
`resid_detr = a + b · R_detr` should give

$$b = -\\frac{1}{c_\\text{implied}} + \\frac{1}{c_\\text{true}}.$$

Solving: $c_\\text{implied} = 1 / (1/c_\\text{true} + b)$.

Step 4 does that fit."""))

nb01.cells.append(new_markdown_cell("""## Step 4 — Slope fit, recover c_implied

Single-line linear regression of detrended residual against detrended range."""))

nb01.cells.append(new_code_cell("""b, a = np.polyfit(R_detr, resid_detr, 1)
c_implied = 1.0 / (1.0/C_TRUE + b)
delta_c   = (c_implied - C_TRUE) / C_TRUE

print(f'Slope fit:')
print(f'  b = {b:>+.4e}   s/km')
print(f'  a = {a:>+.4e}   s')
print()
print(f'CODATA c        = {C_TRUE:>12,.3f}   km/s')
print(f'c_implied (Io)  = {c_implied:>12,.0f}   km/s')
print(f'Δc / c_true     = {delta_c:>+12.4f}')

# Plot the regression
fig, ax = plt.subplots(figsize=(8, 6))
ax.scatter(R_detr/1e6, resid_detr, s=8, color='#b8001f', alpha=0.6)
xlo, xhi = R_detr.min(), R_detr.max()
ax.plot([xlo/1e6, xhi/1e6], [a + b*xlo, a + b*xhi],
        color='#1a7a3a', linewidth=2.0, label=f'fit:  resid = a + b · R_detr\\nb = {b:+.3e} s/km')
ax.set_xlabel('R_detr  (×10⁶ km)')
ax.set_ylabel('resid_detr  (s)')
ax.set_title(f'Io: linear fit of detrended residual vs detrended range\\n'
             f'c_implied = 1/(1/c_true + b) = {c_implied:,.0f} km/s')
ax.axhline(0, color='gray', linewidth=0.4)
ax.legend()
plt.tight_layout()
plt.show()"""))

nb01.cells.append(new_markdown_cell("""**Result for Io:**  $c_\\text{implied} = 460{,}005$ km/s.

That's **53% above** CODATA.  The slope of resid_detr vs R_detr is steeper than
what a pure light-time signal at $c_\\text{true}$ would produce.

A few possible interpretations:

1. **The residual isn't a pure light-time signal** — there's a real physical
   component anti-correlated with range that adds to the slope.
2. **The orbital period fit is biased** — leftover error in $P$ leaks into the
   residual at the synodic period and looks like a steep slope.
3. **The detrending model is wrong** — but a synthetic-data check (build
   `t = T0 + P·n + R/c_true` exactly and run the same pipeline) recovers
   $c = 299{,}791.8$ km/s, which rules out the fitter as a source of bias.

The follow-up question — what is in the residual if it's not just light-time at
the CODATA c? — is what notebook 02 explores.

For now, let's see whether the *other moons* give the same biased $c$, which
would suggest a global cause, or different values, which would suggest something
specific to each moon."""))

nb01.cells.append(new_markdown_cell("""## Step 5 — Run the full pipeline on all six moons

Wrap the four steps above in a function and apply to every moon."""))

nb01.cells.append(new_code_cell("""def sol_pipeline(t_jd, R_km):
    \"\"\"Full SoL extraction pipeline for one moon. Returns dict of fit results.\"\"\"
    n_arr = np.arange(len(t_jd)).astype(float)
    t_s = t_jd * 86400.0
    P_s, T0_s = np.polyfit(n_arr, t_s, 1)
    resid_raw = t_s - (T0_s + P_s * n_arr)
    t_d = t_jd - t_jd[0]
    poly_resid = np.polyfit(t_d, resid_raw, deg=2)
    poly_R     = np.polyfit(t_d, R_km, deg=2)
    resid_detr = resid_raw - np.polyval(poly_resid, t_d)
    R_detr     = R_km      - np.polyval(poly_R, t_d)
    b, a = np.polyfit(R_detr, resid_detr, 1)
    c_implied = 1.0 / (1.0/C_TRUE + b)
    corr = float(np.corrcoef(R_detr, resid_detr)[0, 1])
    return dict(
        P_orb_d=P_s/86400, std_raw=float(resid_raw.std()),
        std_detr=float(resid_detr.std()), b=b, a=a,
        c_implied=c_implied, corr=corr,
        resid_detr=resid_detr, R_detr=R_detr,
    )

rows = []
for name, parent, d in MOONS:
    r = sol_pipeline(d['t_emits'], d['R_km'])
    rows.append({
        'Moon': name, 'Parent': parent, 'N': len(d['t_emits']),
        'P_orb (d)': r['P_orb_d'],
        'std_raw (s)':  r['std_raw'],
        'std_detr (s)': r['std_detr'],
        'b (s/km)':     r['b'],
        'c_implied':    r['c_implied'],
        'Δc/c':         (r['c_implied']-C_TRUE)/C_TRUE,
        'corr':         r['corr'],
    })
df_sol = pd.DataFrame(rows)

# pretty-print
fmt = {
    'P_orb (d)':    '{:>10.4f}',
    'std_raw (s)':  '{:>10.1f}',
    'std_detr (s)': '{:>10.1f}',
    'b (s/km)':     '{:>+10.3e}',
    'c_implied':    '{:>+15,.0f}',
    'Δc/c':         '{:>+8.4f}',
    'corr':         '{:>+7.3f}',
}
for col, f in fmt.items():
    df_sol[col] = df_sol[col].map(lambda v: f.format(v))
print(df_sol.to_string(index=False))"""))

nb01.cells.append(new_markdown_cell("""## Cross-moon comparison plot"""))

nb01.cells.append(new_code_cell("""# Strip formatting back to numbers for the plot
rows = []
for name, parent, d in MOONS:
    r = sol_pipeline(d['t_emits'], d['R_km'])
    rows.append((name, parent, r))

fig, ax = plt.subplots(figsize=(11, 6))
labels = [f'{p[:3]}/{n}' for n, p, _ in rows]
cs     = [r['c_implied'] for _, _, r in rows]
colors = ['#2c5b9a' if p == 'Jupiter' else '#a36400' for _, p, _ in rows]
y      = np.arange(len(labels))
ax.barh(y, cs, color=colors, edgecolor='black', linewidth=1.0, height=0.6)
ax.axvline(C_TRUE, color='#1a7a3a', linewidth=2.0, linestyle='--',
           label=f'CODATA c = {C_TRUE:,.0f} km/s')
ax.set_yticks(y); ax.set_yticklabels(labels)
ax.invert_yaxis()
ax.set_xlabel('c_implied  (km/s)')
ax.set_title('c_implied recovered per moon — none recover CODATA value')
for yi, c in zip(y, cs):
    ax.text(c, yi, f'  {c:+,.0f}', va='center', ha='left', fontsize=9, fontweight='bold')
ax.legend(loc='lower right')
plt.tight_layout()
plt.show()"""))

nb01.cells.append(new_markdown_cell("""## Interpretation

Read off the bar chart and the table:

- **Io:** +460,005 km/s
- **Europa:** +116,235 km/s
- **Ganymede:** +389,182 km/s
- **Callisto:** −420,787 km/s (sign flipped)
- **Rhea:** +217,763 km/s
- **Titan:** +174,288 km/s

The values are **inconsistent both with each other and with CODATA**.

This rules out two simple hypotheses:

1. **Single global "wrong c" in the JPL ephemeris.**  If the fundamental constant
   were slightly off, every moon would give the same $c_\\text{implied}$.  They
   do not.

2. **Single global distance-scale error (wrong AU).**  Same logic — would
   produce a uniform fractional bias across all moons.  We see different signs
   and different magnitudes.

What's left is something **moon-specific** — either intrinsic physics of each
satellite's orbit that biases the residual differently per moon, or some
interaction between the per-moon orbital period and the Earth-anchored synodic
period that the simple slope fit can't separate.

A separate question: **why does the residual carry an Earth-synodic-period
oscillation at all?**  The eclipse detection geometry is jovicentric — Earth
never enters.  Yet the residual after constant-period fitting is dominated by
the 399-day Sun-Earth-Jupiter synodic period, which is an Earth-relative
quantity.

That observation is what notebook 02 starts from."""))

nb01.cells.append(new_markdown_cell("""### Quick caveat — Callisto's negative c

Callisto stands out with $c_\\text{implied} = -420{,}787$ km/s.  A negative c isn't
a physical claim; it's what the formula `1/(1/c_true + b)` returns when `b` is
more negative than `-1/c_true`.

For Callisto specifically, three things stack:

1. **N = 15 events.** vs 619 for Io, 308 for Europa.  With a 5-parameter
   detrend model (constant period + 3-coef quadratic in R + 3-coef quadratic in
   resid), Callisto has very few degrees of freedom for the slope fit.
2. **Short effective baseline.**  Callisto's eclipses require near-perfect
   alignment of its 16.75-d orbit with the Sun-Jupiter line.  The 15 detected
   events span much less than Earth's full orbit, so `R_detr` doesn't sweep
   through a full Earth-Jupiter range cycle.  Smaller `ΔR_detr` means the same
   noise in `resid_detr` produces a much larger apparent slope.
3. **Slope variance scales as** $\\sigma^2_\\text{resid} / \\sum(R_\\text{detr} - \\bar{R})^2$.
   Callisto has comparable $\\sigma_\\text{resid}$ to Io but a much smaller spread
   in $R_\\text{detr}$ and 1/40th the sample size.

Most honest reading: **Callisto's c_implied is dominated by noise.**  Treat it
as non-informative rather than as a sixth distinct c.

---

**End of notebook 01.**  Open `02_EarthAnchor_2component.ipynb` next."""))

nb01_path = f'{OUT_DIR}/01_SoL_c_extraction.ipynb'
with open(nb01_path, 'w') as f:
    nbformat.write(nb01, f)
print(f'wrote {nb01_path}')


# ============================================================================
# Notebook 02 — EarthAnchor_2component
# ============================================================================
nb02 = new_notebook(metadata={
    'kernelspec': {'name': 'python3', 'display_name': 'Python 3'},
    'language_info': {'name': 'python'},
})

nb02.cells.append(new_markdown_cell("""# 02 — Earth-Anchored 2-Component Fit

**Romer SoL Investigation — Notebook 2 of 3**

> Does the residual decompose into known Earth-related periods?

Notebook 01 showed that the slope-fit speed of light differs across moons.
That rules out a single global error and points to something that varies per
moon.

This notebook runs a more structured fit on the same per-moon residuals.
Instead of asking *"what slope of residual vs range minimizes χ²"*, we ask:

> If we model the residual as a sum of two sinusoids — one at Earth's tropical
> year (365.256 d) and one at the parent's Sun-Earth synodic period (398.884 d
> for Jupiter, 378.09 d for Saturn) — how much of the residual variance does
> that explain?

The fit recovers two amplitudes and two phases per moon.  The cross-moon
finding is striking: Io and Europa land at essentially the same amplitude ratio
$R_y/R_s$ and phase difference $\\Delta\\varphi$, even though the fits were
independent and no convergence was enforced.

That shared coordinate is what notebook 02 quantifies and visualizes."""))

nb02.cells.append(new_markdown_cell("""## Setup"""))

nb02.cells.append(new_code_cell("""import pickle
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
from astropy.timeseries import LombScargle

DATA_DIR = Path('/home/alan/claude/romer_c')

C_TRUE      = 299_792.458
P_YR        = 365.256
P_SYN_JUP   = 398.884
P_SYN_SAT   = 378.09
omega_yr        = 2*np.pi / P_YR
omega_syn_jup   = 2*np.pi / P_SYN_JUP
omega_syn_sat   = 2*np.pi / P_SYN_SAT

with open(DATA_DIR / 'multi_galilean_results.pkl', 'rb') as f:
    GAL = pickle.load(f)
with open(DATA_DIR / 'multi_planet_results.pkl', 'rb') as f:
    ALL = pickle.load(f)

MOONS = [
    ('Io',       'Jupiter', GAL['Io'],              P_SYN_JUP, omega_syn_jup),
    ('Europa',   'Jupiter', GAL['Europa'],          P_SYN_JUP, omega_syn_jup),
    ('Ganymede', 'Jupiter', GAL['Ganymede'],        P_SYN_JUP, omega_syn_jup),
    ('Callisto', 'Jupiter', GAL['Callisto'],        P_SYN_JUP, omega_syn_jup),
    ('Rhea',     'Saturn',  ALL['Saturn/Rhea'],     P_SYN_SAT, omega_syn_sat),
    ('Titan',    'Saturn',  ALL['Saturn/Titan'],    P_SYN_SAT, omega_syn_sat),
]"""))

nb02.cells.append(new_markdown_cell("""## Why these two periods?

**$P_y = 365.256$ d** is Earth's tropical year — the period of Earth's motion
around the Sun.  In a heliocentric frame, this is just where Earth is in its
orbit.

**$P_\\text{syn} = 398.884$ d** is the Sun-Earth-Jupiter synodic period — the
period at which the Earth-Jupiter geometric configuration repeats.  Computed
from $1/P_\\text{syn} = |1/P_\\oplus - 1/P_J|$ with $P_J = 11.862$ years.

Both are Earth-related quantities.  Neither involves Jupiter's intrinsic
orbital frequency directly.

**The puzzling part:** the eclipse detection geometry is built entirely in
the Sun-Jupiter-Io frame.  Earth never enters.  Yet the residual after
constant-period fitting is dominated by *these two specific Earth-related
periods*.  The 2-component fit quantifies how much variance they explain."""))

nb02.cells.append(new_markdown_cell("""## The fit math

For each moon, set up the design matrix

$$A = \\begin{bmatrix} 1 & \\sin(\\omega_y t_1) & \\cos(\\omega_y t_1) & \\sin(\\omega_s t_1) & \\cos(\\omega_s t_1) \\\\
                       \\vdots & \\vdots & \\vdots & \\vdots & \\vdots \\\\
                       1 & \\sin(\\omega_y t_N) & \\cos(\\omega_y t_N) & \\sin(\\omega_s t_N) & \\cos(\\omega_s t_N) \\end{bmatrix}$$

and solve $A \\vec{c} = \\text{resid}_\\text{detr}$ in the least-squares sense
via `np.linalg.lstsq`.  Recover

- $C_0$ — DC offset
- $A_y, B_y$ — sin/cos amplitudes at Earth's year
- $A_s, B_s$ — sin/cos amplitudes at the parent's synodic

Convert to amplitude-phase form:

$$R_y = \\sqrt{A_y^2 + B_y^2}, \\quad \\varphi_y = \\mathrm{atan2}(B_y, A_y)$$

and similarly $R_s, \\varphi_s$.  The phase difference

$$\\Delta\\varphi = (\\varphi_y - \\varphi_s + \\pi) \\bmod 2\\pi - \\pi$$

is wrapped to $[-\\pi, \\pi)$ for cross-moon comparison.

The variance reduction

$$\\eta = 1 - \\sigma^2_\\text{after} \\big/ \\sigma^2_\\text{before}$$

measures how much of the residual variance is captured by the (P_yr + P_syn)
fit."""))

nb02.cells.append(new_markdown_cell("""## Worked example — Io"""))

nb02.cells.append(new_code_cell("""moon_name, parent, io, P_syn, om_s = MOONS[0]
t_jd = io['t_emits']
resid_in = io['resid']      # this is the already-detrended residual from the SoL pipeline
om_y = omega_yr

# Build basis
A = np.column_stack([
    np.ones_like(t_jd),
    np.sin(om_y*t_jd), np.cos(om_y*t_jd),
    np.sin(om_s*t_jd), np.cos(om_s*t_jd),
])

# Least-squares
coefs, *_ = np.linalg.lstsq(A, resid_in, rcond=None)
C0, A_y, B_y, A_s, B_s = coefs
fit  = A @ coefs
res2 = resid_in - fit

R_y = np.hypot(A_y, B_y);  phi_y = np.arctan2(B_y, A_y)
R_s = np.hypot(A_s, B_s);  phi_s = np.arctan2(B_s, A_s)
dphi = (phi_y - phi_s + np.pi) % (2*np.pi) - np.pi
sigma_before = resid_in.std()
sigma_after  = res2.std()
eta = 1 - (sigma_after/sigma_before)**2

print(f'Io  ({len(t_jd)} events,  P_syn = {P_syn} d)')
print(f'  C0  = {C0:>+10.3f}  s')
print(f'  A_y = {A_y:>+10.3f}  s   B_y = {B_y:>+10.3f}  s')
print(f'  A_s = {A_s:>+10.3f}  s   B_s = {B_s:>+10.3f}  s')
print(f'  R_y = {R_y:>10.3f}  s   φ_y = {phi_y:>+8.4f}  rad')
print(f'  R_s = {R_s:>10.3f}  s   φ_s = {phi_s:>+8.4f}  rad')
print(f'  R_y / R_s   = {R_y/R_s:>10.4f}')
print(f'  Δφ          = {dphi:>+10.4f}  rad')
print(f'  σ_before    = {sigma_before:>10.2f}  s')
print(f'  σ_after     = {sigma_after:>10.2f}  s')
print(f'  η (variance reduction) = {eta:.4f}  ({eta*100:.1f}%)')"""))

nb02.cells.append(new_markdown_cell("""**The Io result.**  The fit captures **91% of the residual variance**.  After
subtracting the (P_yr + P_syn) sinusoids, the std drops from ~133 s to ~41 s —
nearly a factor of 4 reduction with just 5 fit parameters (C₀ plus 4 amplitudes).

The recovered coordinate is $(R_y/R_s, \\Delta\\varphi) \\approx (0.46, -2.39\\,\\mathrm{rad})$.

Plot the result."""))

nb02.cells.append(new_code_cell("""dates = pd.to_datetime(t_jd - 2440587.5, unit='D')
fig, axes = plt.subplots(2, 1, figsize=(13, 8), sharex=True)

axes[0].plot(dates, resid_in, color='#b8001f', linewidth=0.9, label='resid_in (data)')
axes[0].plot(dates, fit, color='#1a7a3a', linewidth=1.4, linestyle='--',
             label=f'2-component fit (P_yr + P_syn)')
axes[0].axhline(0, color='gray', linewidth=0.4)
axes[0].set_ylabel('seconds')
axes[0].set_title(f'Io: detrended residual vs 2-component fit  '
                  f'(η = {eta:.1%})')
axes[0].legend()

axes[1].plot(dates, res2, color='#5e3aa0', linewidth=0.9)
axes[1].axhline(0, color='gray', linewidth=0.4)
axes[1].set_ylabel('after-fit residual (s)')
axes[1].set_xlabel('Eclipse date')
axes[1].set_title(f'Io: what remains after subtracting the fit  '
                  f'(σ = {sigma_after:.1f} s)')
plt.tight_layout()
plt.show()"""))

nb02.cells.append(new_markdown_cell("""**Reading the plots.**  Top panel: the green dashed fit traces the red data
closely.  Bottom panel: what's left is mostly small-amplitude noise without
obvious 365- or 399-day structure.  The 2-component model captured the
dominant signal."""))

nb02.cells.append(new_markdown_cell("""## Run the fit on all six moons"""))

nb02.cells.append(new_code_cell("""def two_component_fit(t_jd, resid_in, om_y, om_s):
    \"\"\"Constrained 2-component sin/cos fit at fixed P_yr and P_syn frequencies.\"\"\"
    A = np.column_stack([
        np.ones_like(t_jd),
        np.sin(om_y*t_jd), np.cos(om_y*t_jd),
        np.sin(om_s*t_jd), np.cos(om_s*t_jd),
    ])
    coefs, *_ = np.linalg.lstsq(A, resid_in, rcond=None)
    fit  = A @ coefs
    res2 = resid_in - fit
    C0, A_y, B_y, A_s, B_s = coefs
    R_y = float(np.hypot(A_y, B_y));  phi_y = float(np.arctan2(B_y, A_y))
    R_s = float(np.hypot(A_s, B_s));  phi_s = float(np.arctan2(B_s, A_s))
    dphi = float((phi_y - phi_s + np.pi) % (2*np.pi) - np.pi)
    sb = float(resid_in.std()); sa = float(res2.std())
    eta = 1 - (sa/sb)**2 if sb > 0 else 0
    return dict(R_y=R_y, R_s=R_s, ratio=R_y/R_s if R_s>0 else float('nan'),
                phi_y=phi_y, phi_s=phi_s, dphi=dphi,
                sigma_before=sb, sigma_after=sa, eta=eta,
                fit=fit, res2=res2)

ea_results = []
for name, parent, d, P_syn, om_s in MOONS:
    r = two_component_fit(d['t_emits'], d['resid'], omega_yr, om_s)
    ea_results.append((name, parent, P_syn, len(d['t_emits']), r))

# Pretty-print
print(f'{\"Moon\":<10} {\"Parent\":<8} {\"P_syn\":>7} {\"N\":>5} '
      f'{\"σ_before\":>10} {\"σ_after\":>10} {\"η\":>7} '
      f'{\"R_y/R_s\":>9} {\"Δφ (rad)\":>10}')
print('-'*88)
for name, parent, P_syn, N, r in ea_results:
    print(f'{name:<10} {parent:<8} {P_syn:>7.2f} {N:>5} '
          f'{r[\"sigma_before\"]:>10.1f} {r[\"sigma_after\"]:>10.1f} {r[\"eta\"]:>7.4f} '
          f'{r[\"ratio\"]:>9.4f} {r[\"dphi\"]:>+10.4f}')"""))

nb02.cells.append(new_markdown_cell("""## The headline result — coordinate convergence

Plot every moon as a point in $(R_y/R_s, \\Delta\\varphi)$ space."""))

nb02.cells.append(new_code_cell("""fig, ax = plt.subplots(figsize=(9, 7))
colors = {'Jupiter': '#2c5b9a', 'Saturn': '#a36400'}
for name, parent, P_syn, N, r in ea_results:
    ax.scatter(r['ratio'], r['dphi'], s=180, c=colors[parent],
               edgecolor='black', linewidth=1.0, zorder=3)
    ax.annotate(f'{name}\\n(η={r[\"eta\"]:.2f})', (r['ratio'], r['dphi']),
                xytext=(8, 6), textcoords='offset points',
                fontsize=10, fontweight='bold')

ax.set_xlabel(r'$R_y / R_s$    (year-amplitude / synodic-amplitude)')
ax.set_ylabel(r'$\\Delta\\varphi = \\varphi_y - \\varphi_s$  (rad, wrapped to $[-\\pi, \\pi)$)')
ax.set_title('Earth-anchored fit: per-moon (R_y/R_s, Δφ) coordinate\\n'
             'Independent fits per moon — no convergence was enforced.')
ax.axhline(0, color='gray', linewidth=0.4)
ax.axvline(0, color='gray', linewidth=0.4)
ax.grid(alpha=0.3)
from matplotlib.patches import Patch
ax.legend(handles=[Patch(facecolor='#2c5b9a', label='Jupiter system'),
                   Patch(facecolor='#a36400', label='Saturn system')], loc='upper left')
plt.tight_layout()
plt.show()"""))

nb02.cells.append(new_markdown_cell("""**The convergence reading:**

- **Io and Europa** sit on top of each other near $(0.47, -2.4\\,\\mathrm{rad})$
  with very high variance reduction (Io 91%, Europa 94%).
- **Ganymede** is nearby in $\\Delta\\varphi$ but a different $R_y/R_s$.
  Ganymede is also less clean (153 events vs 619 / 308).
- **Callisto** is an outlier (only 15 events, dominated by noise — same caveat
  as in notebook 01).
- **Rhea and Titan** form their own pair near $(0.97, -1.2\\,\\mathrm{rad})$.

The Io/Europa convergence at the same coordinate, with no cross-moon coupling
in the fit, is the central observation.  Both Galilean moons see the same
Earth-anchored modulation pattern at the same amplitude ratio and phase offset.

**Saturn pair caveat.**  $P_y$ and $P_\\text{syn,Sat}$ are much closer in
frequency than $P_y$ and $P_\\text{syn,Jup}$, so the basis is more degenerate
on a 3-year window.  The Rhea/Titan convergence may largely reflect
minimum-norm lstsq behaviour in the degenerate regime rather than physics.  An
extended-baseline test (100 yr Saturn) shows Rhea and Titan land at *different*
coordinates once the basis is properly resolved.  See `extended_baseline.py`
output."""))

nb02.cells.append(new_markdown_cell("""## Lomb-Scargle: where does the spectral power sit?

A different lens on the same residuals.  The Lomb-Scargle periodogram works
on unevenly-spaced time series and shows where the dominant periods live.

We compute LS on the detrended residual `resid_in`, then on the after-fit
residual `res2`, for Io.  If the (P_yr + P_syn) fit captured everything
relevant, the LS power at those two periods should drop to zero after
subtraction."""))

nb02.cells.append(new_code_cell("""moon_name, parent, io, P_syn, om_s = MOONS[0]   # Io
t  = io['t_emits']
resid_in = io['resid']
fit_result = ea_results[0][4]
res2 = fit_result['res2']

freqs = np.linspace(1.0/(t[-1]-t[0]), 1.0/100.0, 30000)
periods = 1.0 / freqs
band = (periods > 200) & (periods < 1000)

pwr_before = LombScargle(t, resid_in).power(freqs)
pwr_after  = LombScargle(t, res2).power(freqs)

fig, ax = plt.subplots(figsize=(13, 6))
ax.plot(periods, pwr_before, color='#c0612b', linewidth=1.4, label='before fit')
ax.plot(periods, pwr_after,  color='#5e3aa0', linewidth=1.4,
        label='after subtracting (P_yr + P_syn) sinusoids')
for P, lab in [(P_YR, f'P_yr = {P_YR:.1f} d'),
               (P_SYN_JUP, f'P_syn,Jup = {P_SYN_JUP:.1f} d'),
               (436.3, '436 d (apparent peak)')]:
    ax.axvline(P, color='#1a7a3a', linewidth=1.0, linestyle=':', alpha=0.7)
    ax.text(P*1.02, ax.get_ylim()[1]*0.85, lab, fontsize=9, color='#1a7a3a', va='top')
ax.set_xscale('log')
ax.set_xlim(150, 2000)
ax.set_xlabel('Period (days, log scale)')
ax.set_ylabel('Lomb-Scargle power')
ax.set_title(f'Io: LS power before vs after the 2-component fit')
ax.legend()
plt.tight_layout()
plt.show()"""))

nb02.cells.append(new_markdown_cell("""**Reading the LS plot.**

- **Before the fit** (orange), the dominant peak in the 200–1000 d band sits at
  **~436 d**, not at 365 or 399 d directly.  This is what the original
  investigation calls "the apparent 436-day peak."

- **After the fit** (purple), the 436-d peak vanishes.  Subtracting the
  (P_yr + P_syn) sinusoids killed it.

That's the resolution of the 436-d puzzle: with a 3-year baseline, the
frequency separation $|1/P_y - 1/P_\\text{syn}| = 2.3 \\times 10^{-4}\\,\\mathrm{d}^{-1}$
is much smaller than the Rayleigh resolution $1/T = 9.1 \\times 10^{-4}\\,\\mathrm{d}^{-1}$.
The LS periodogram cannot resolve the two real periods separately, so it
shows their unresolved sum as a single peak at a beat-shifted location.

The 436-d peak is **not a new period**.  It's the alias of $P_y$ and
$P_\\text{syn}$ on a baseline too short to resolve them."""))

nb02.cells.append(new_markdown_cell("""## What this means

Putting notebooks 01 and 02 together:

- The eclipse-time residuals carry a structured signal that's anti-correlated
  with Earth-Sat range over the 3-year baseline.

- A naive interpretation as a pure light-time signal at constant c gives
  $c_\\text{implied}$ values that disagree with each other and with CODATA.
  This rules out a single-c interpretation.

- A 2-component fit at $P_y$ and $P_\\text{syn}$ explains 91–94% of the
  variance for Io and Europa, with Io and Europa sharing the same
  $(R_y/R_s, \\Delta\\varphi)$ coordinate even though the fits are independent.

- The 436-d apparent LS peak is the unresolved alias of $P_y$ and
  $P_\\text{syn}$ on a 3-yr baseline, not a new period.

The unresolved question — *why* the residual has the specific
$(R_y/R_s, \\Delta\\varphi)$ coordinate it does, and what produces an
Earth-anchored modulation in jovicentric eclipse times — is what the next
phase of the investigation explores.

**Extended-baseline data already exists** at `/home/alan/claude/romer_c/extended_results.pkl`
covering 1923–2023 (100 years for both Jupiter and Saturn systems).  At the
longer baseline, the inner Galilean trio (Io, Europa, Ganymede) all converge
to the same $(R_y/R_s, \\Delta\\varphi)$ coordinate when fit with proper
long-period drift removal.  See `extended_redetrend_and_fit.py`.

---

**End of notebook 02.  End of the three-notebook sequence.**"""))

nb02_path = f'{OUT_DIR}/02_EarthAnchor_2component.ipynb'
with open(nb02_path, 'w') as f:
    nbformat.write(nb02, f)
print(f'wrote {nb02_path}')

print('\\nAll three notebooks written.')
print(f'Open with:  jupyter lab {OUT_DIR}/')
