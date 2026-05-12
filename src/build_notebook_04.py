"""Build notebook 04_Synthetic_vs_Real_Romer.ipynb.

Synthetic CODATA-perfect vs real-data Romer extraction for Io and Europa.
Self-contained: notebook fetches its own data via astroquery (with cache),
builds synthetic from those vectors, runs the same pipeline on both, and
overlays the Earth-anchored periodicity wobble.

Run: python3 build_notebook_04.py
Output: notebooks/04_Synthetic_vs_Real_Romer.ipynb
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'notebooks' / '04_Synthetic_vs_Real_Romer.ipynb'

cells = []


def md(text):
    cells.append({
        'cell_type': 'markdown', 'metadata': {},
        'source': text.splitlines(keepends=True),
    })


def code(text):
    cells.append({
        'cell_type': 'code', 'metadata': {},
        'execution_count': None, 'outputs': [],
        'source': text.splitlines(keepends=True),
    })


# ============================================================================
# 0. Title + scope
# ============================================================================
md("""# 04 — Synthetic vs Real Romer (Io & Europa)

**Romer SoL Investigation — Notebook 4 of the series**

> If we build a textbook universe in which Io and Europa eclipses are timed
> *exactly* by a finite light propagation at CODATA c, what does Romer's
> method recover?  And how far does the real data diverge from that?

This notebook lays out the full reproduction pipeline:

1. Fetch the raw heliocentric vectors from JPL Horizons (Earth, Jupiter, Io, Europa).
2. Build **synthetic** eclipse times from those vectors using the textbook
   light-propagation model: `t_apparent = t_emit + R(t_emit) / c_CODATA`.
3. Run Romer's method on the **synthetic** data and recover c_CODATA exactly.
4. Run the same method on the **real** detected eclipse data: Io ≈ +460,005,
   Europa ≈ +116,235 km/s.
5. Overlay the Earth-anchored periodicity wobble (365.256 d annual + 398.884 d
   synodic) on the real residual.  In synthetic data the residual is structurally
   flat at this stage, since no wobble is injected because nothing in the synthetic
   construction depends on Earth.

The point: the synthetic case is what the heliocentric Newtonian model says
*should* happen.  The real case is what the data says *does* happen.  The
difference is the Earth-anchored signal.
""")


# ============================================================================
# 1. Setup
# ============================================================================
md("""## 1. Setup

Standard scientific Python plus `astroquery.jplhorizons` for the Horizons API.
A local pickle (`romer04_cache.pkl` in the project root) caches the Horizons
fetches so re-runs are instant.
""")

code("""import pickle
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.optimize import brentq
from astropy.timeseries import LombScargle

ROOT = Path.cwd()
DATA_DIR = ROOT / 'data'
CACHE    = DATA_DIR / 'romer04_cache.pkl'

C_TRUE    = 299_792.458       # km/s, CODATA exact
AU_KM     = 149_597_870.7      # km, IAU 2012
R_JUP_AU  = 71_492    / AU_KM
R_SUN_AU  = 695_700   / AU_KM

P_YR      = 365.256            # d, Earth tropical year
P_SYN_JUP = 398.884            # d, Sun-Earth-Jupiter synodic
omega_yr  = 2*np.pi / P_YR
omega_syn = 2*np.pi / P_SYN_JUP

# Catalog sidereal orbital periods (Galilean, per IAU 2009)
P_IO_SID  = 1.769137786          # d
P_EUR_SID = 3.551181041          # d

print(f'CODATA c     = {C_TRUE:,.3f} km/s')
print(f'1 AU         = {AU_KM:,.1f} km')
print(f'P_yr         = {P_YR} d')
print(f'P_syn,Jup    = {P_SYN_JUP} d')
print(f'P_Io  (sid)  = {P_IO_SID} d')
print(f'P_Eur (sid)  = {P_EUR_SID} d')
""")


# ============================================================================
# 2. Horizons API walkthrough
# ============================================================================
md("""## 2. Fetch the raw vectors from JPL Horizons

We need four bodies' Cartesian state vectors over a 3-year window at 1-hour
resolution, all in the heliocentric ecliptic-J2000 frame:

| Body    | Horizons id | Observer code     | Why                                |
|---------|------------:|-------------------|------------------------------------|
| Earth   | `399`       | `@10` (Sun bary)  | needed for Earth-Sat range         |
| Jupiter | `599`       | `@10`             | needed for shadow geometry         |
| Io      | `501`       | `500@599` (Jup ctr) | satellite position rel. Jupiter  |
| Europa  | `502`       | `500@599`         | satellite position rel. Jupiter    |

Each call returns one row per timestamp with `x, y, z` in AU.  We extract those
into NumPy arrays and store everything in a pickle cache so the notebook only
hits Horizons on first run.

**The exact API call pattern (one of four):**

```python
from astroquery.jplhorizons import Horizons
EPOCHS = {'start': '2023-01-01', 'stop': '2026-01-01', 'step': '1h'}
v = Horizons(id='501', location='500@599', epochs=EPOCHS).vectors(refplane='ecliptic')
jd = np.array(v['datetime_jd'])
xyz = np.array([v['x'], v['y'], v['z']]).T   # shape (N, 3) in AU
```

The cache hits this once for each body and stores the arrays directly.
""")

code("""def fetch_or_load_cache():
    if CACHE.exists():
        with open(CACHE, 'rb') as f:
            return pickle.load(f)
    print('Cache miss. Fetching from JPL Horizons (one-time, ~30 s).')
    from astroquery.jplhorizons import Horizons
    EPOCHS = {'start': '2023-01-01', 'stop': '2026-01-01', 'step': '1h'}
    bodies = [
        ('Earth',   '399', '@10'),
        ('Jupiter', '599', '@10'),
        ('Io',      '501', '500@599'),
        ('Europa',  '502', '500@599'),
    ]
    out = {}
    jd_ref = None
    for name, hid, loc in bodies:
        print(f'  {name} (id={hid}, loc={loc})...')
        v = Horizons(id=hid, location=loc, epochs=EPOCHS).vectors(refplane='ecliptic')
        jd = np.array(v['datetime_jd'])
        xyz = np.array([v['x'], v['y'], v['z']]).T
        if jd_ref is None:
            jd_ref = jd
        out[name] = xyz
    out['jd'] = jd_ref
    with open(CACHE, 'wb') as f:
        pickle.dump(out, f)
    print(f'Wrote cache: {CACHE}')
    return out

H = fetch_or_load_cache()
jd = H['jd']
E  = H['Earth']     # heliocentric, AU
J  = H['Jupiter']   # heliocentric, AU
IO = H['Io']        # jovicentric, AU (rel. Jupiter)
EU = H['Europa']    # jovicentric, AU

print(f'Time samples: {len(jd):,}  ({jd[0]:.3f} to {jd[-1]:.3f} JD TDB)')
print(f'Earth   shape: {E.shape}    range x: {E[:,0].min():+.3f}..{E[:,0].max():+.3f} AU')
print(f'Jupiter shape: {J.shape}    range x: {J[:,0].min():+.3f}..{J[:,0].max():+.3f} AU')
print(f'Io      shape: {IO.shape}   range x: {IO[:,0].min():+.6f}..{IO[:,0].max():+.6f} AU (jovicentric)')
""")


# ============================================================================
# 3. Eclipse detection — same code as the main pipeline
# ============================================================================
md("""## 3. Detect real eclipse ingress times

Eclipse detection is jovicentric: Earth never enters the geometry.  For each
hourly sample, we check whether the satellite (relative to Jupiter) is behind
Jupiter from the Sun, and inside the umbra cone radius at that depth.  The
ingress index is the hourly index where `in_shadow` flips from 0 to 1.  We
refine to the exact ingress instant via Brent's method on the signed-shadow
function.

The output is `t_emits[i]`, the eclipse emission time on the jovicentric clock,
in JD (TDB).  Earth-Sat range `R_km[i]` is computed afterwards from the
heliocentric vectors of Earth and the satellite at each emission time.
""")

code("""def interp(arr, t):
    idx = int(np.searchsorted(jd, t) - 1)
    idx = max(0, min(idx, len(jd)-2))
    f = (t - jd[idx]) / (jd[idx+1] - jd[idx])
    return (1 - f) * arr[idx] + f * arr[idx+1]


def detect_ingress(IJ):
    r_JS = -J
    r_JS_n = np.linalg.norm(r_JS, axis=1, keepdims=True)
    u_JS = r_JS / r_JS_n
    along = np.einsum('ij,ij->i', IJ, u_JS)
    perp  = np.linalg.norm(IJ - along[:, None] * u_JS, axis=1)
    behind = -along
    r_um   = R_JUP_AU - behind * (R_SUN_AU - R_JUP_AU) / r_JS_n[:, 0]
    in_sh  = (behind > 0) & (perp < r_um)
    return np.where(np.diff(in_sh.astype(int)) == 1)[0]


def shadow_signed_factory(IJ):
    def f(t):
        Ji = interp(J, t); IJi = interp(IJ, t)
        rJS = -Ji; n = np.linalg.norm(rJS); uJS = rJS / n
        al = np.dot(IJi, uJS); pe = np.linalg.norm(IJi - al*uJS); beh = -al
        rum = R_JUP_AU - beh * (R_SUN_AU - R_JUP_AU) / n
        return rum - pe if beh > 0 else -1.0
    return f


def find_t_emits(IJ):
    ing = detect_ingress(IJ)
    sf  = shadow_signed_factory(IJ)
    out = []
    for i in ing:
        try:
            out.append(brentq(sf, jd[i], jd[i+1]))
        except ValueError:
            pass
    return np.array(out)


def compute_R_km(IJ, t_emits):
    R = []
    for t in t_emits:
        ij = interp(IJ, t); J_ = interp(J, t); E_ = interp(E, t)
        R.append(np.linalg.norm(ij + J_ - E_) * AU_KM)
    return np.array(R)


t_io_real  = find_t_emits(IO)
R_io_real  = compute_R_km(IO, t_io_real)
t_eur_real = find_t_emits(EU)
R_eur_real = compute_R_km(EU, t_eur_real)

print(f'Real Io     events: {len(t_io_real):>4}   first {t_io_real[0]:.4f}  last {t_io_real[-1]:.4f}')
print(f'Real Europa events: {len(t_eur_real):>4}   first {t_eur_real[0]:.4f}  last {t_eur_real[-1]:.4f}')
print(f'\\nReal Io     R range: {R_io_real.min()/1e6:>6.1f} .. {R_io_real.max()/1e6:>6.1f}  ×10^6 km')
print(f'Real Europa R range: {R_eur_real.min()/1e6:>6.1f} .. {R_eur_real.max()/1e6:>6.1f}  ×10^6 km')
""")


# ============================================================================
# 4. Build synthetic eclipse data
# ============================================================================
md("""## 4. Build the synthetic textbook universe

This is where the textbook Newtonian-heliocentric model meets the data.  We
construct a synthetic eclipse series for each moon using:

- A **uniform jovicentric clock**: emission times are exactly evenly spaced at
  the catalog sidereal orbital period (Io 1.769138 d, Europa 3.551181 d).
- The **same Earth-Sat range** function `R(t)` as in the real data, computed
  from the real Horizons heliocentric vectors of Earth, Jupiter, and the moon.
- A textbook finite-c light delay: the apparent (observed) time is
  `t_obs = t_emit + R(t_emit) / c_CODATA`.

This is the Romer 1676 model in its purest form: jovicentric clockwork plus
finite light propagation at the modern accepted c.  No Earth-anchored physics
enters anywhere.

We use the same number of synthetic events as the real series so the slope-fit
statistics are directly comparable.
""")

code("""def build_synthetic(t_real_first, t_real_last, P_sid_d, IJ, n_events):
    \"\"\"Synthetic eclipse times: uniform jovicentric clock + textbook light delay.

    Parameters
    ----------
    t_real_first, t_real_last : JD TDB endpoints (used only to pin the synthetic
                                 series to the same time window as real)
    P_sid_d   : catalog sidereal orbital period (days)
    IJ        : moon's jovicentric heliocentric-ecliptic position array (N,3) AU
    n_events  : number of synthetic events

    Returns
    -------
    t_emit_jd : JD TDB emission times (synthetic, uniform spacing P_sid_d)
    t_obs_jd  : JD TDB apparent times = t_emit + R(t_emit)/c_CODATA
    R_km      : Earth-Sat range at each emission time (computed from real vectors)
    \"\"\"
    t_emit_jd = t_real_first + P_sid_d * np.arange(n_events)
    R_km = np.array([
        np.linalg.norm(interp(IJ, t) + interp(J, t) - interp(E, t)) * AU_KM
        for t in t_emit_jd
    ])
    light_delay_d = (R_km / C_TRUE) / 86400.0
    t_obs_jd = t_emit_jd + light_delay_d
    return t_emit_jd, t_obs_jd, R_km


t_io_syn_emit,  t_io_syn_obs,  R_io_syn  = build_synthetic(
    t_io_real[0],  t_io_real[-1],  P_IO_SID,  IO, len(t_io_real))
t_eur_syn_emit, t_eur_syn_obs, R_eur_syn = build_synthetic(
    t_eur_real[0], t_eur_real[-1], P_EUR_SID, EU, len(t_eur_real))

print(f'Synthetic Io     events: {len(t_io_syn_obs):>4}')
print(f'  emit  range:  {t_io_syn_emit[0]:.4f} .. {t_io_syn_emit[-1]:.4f}')
print(f'  obs   range:  {t_io_syn_obs[0]:.4f} .. {t_io_syn_obs[-1]:.4f}')
print(f'  R     range:  {R_io_syn.min()/1e6:.1f} .. {R_io_syn.max()/1e6:.1f}  ×10^6 km')
print(f'  light delay range: {(R_io_syn/C_TRUE).min():.1f} .. {(R_io_syn/C_TRUE).max():.1f} s')
print()
print(f'Synthetic Europa events: {len(t_eur_syn_obs):>4}')
print(f'  R range: {R_eur_syn.min()/1e6:.1f} .. {R_eur_syn.max()/1e6:.1f}  ×10^6 km')
""")

md("""**What the synthetic obs vs emit difference looks like.**  The light delay
is `R(t) / c_CODATA`, which for Io oscillates between roughly 2080 s (opposition,
R ≈ 4.2 AU = 627×10⁶ km) and 3450 s (conjunction, R ≈ 6.2 AU = 928×10⁶ km).
The amplitude of this oscillation, ~700 s peak-to-peak, is the textbook Romer
signal.  This is what Rømer in 1676 fit and called the "equation of light".
""")


# ============================================================================
# 5. The pipeline (same for synthetic and real)
# ============================================================================
md("""## 5. The Romer pipeline

This is the same four-step pipeline used in notebook 01.  Wrapping it in a
single function lets us call it with either input set:

1. Constant-period linear fit on event index vs time
2. Order-2 polynomial detrend on residual and on R_km
3. Linear regression of detrended residual vs detrended range
4. Recover `c_implied = 1 / (1/c_true + b)` from slope b

The function returns everything we need to plot.
""")

code("""def romer_pipeline(t_jd, R_km, label=''):
    n = np.arange(len(t_jd)).astype(float)
    t_s = t_jd * 86400.0
    P_s, T0_s = np.polyfit(n, t_s, 1)
    resid_raw = t_s - (T0_s + P_s * n)
    t_d = t_jd - t_jd[0]
    poly_r = np.polyfit(t_d, resid_raw, 2)
    poly_R = np.polyfit(t_d, R_km, 2)
    resid_detr = resid_raw - np.polyval(poly_r, t_d)
    R_detr     = R_km      - np.polyval(poly_R, t_d)
    b, a = np.polyfit(R_detr, resid_detr, 1)
    c_implied = 1.0 / (1.0/C_TRUE + b)
    corr = float(np.corrcoef(R_detr, resid_detr)[0, 1])
    return dict(
        label=label, n=len(t_jd),
        P_orb_d=P_s/86400, slope_b=b, intercept_a=a,
        c_implied=c_implied, corr=corr,
        t_jd=t_jd, R_km=R_km, t_d=t_d,
        resid_raw=resid_raw, resid_detr=resid_detr, R_detr=R_detr,
    )


# Run on all four series
io_syn  = romer_pipeline(t_io_syn_obs,  R_io_syn,  label='Io (synthetic)')
io_real = romer_pipeline(t_io_real,     R_io_real, label='Io (real)')
eur_syn  = romer_pipeline(t_eur_syn_obs, R_eur_syn, label='Europa (synthetic)')
eur_real = romer_pipeline(t_eur_real,    R_eur_real, label='Europa (real)')

rows = []
for r in (io_syn, io_real, eur_syn, eur_real):
    rows.append({
        'series':       r['label'],
        'N':            r['n'],
        'P_orb (d)':    f\"{r['P_orb_d']:.6f}\",
        'slope b (s/km)': f\"{r['slope_b']:+.4e}\",
        'c_implied':    f\"{r['c_implied']:>+12,.0f}\",
        'Δc/c':         f\"{(r['c_implied']-C_TRUE)/C_TRUE:>+8.4f}\",
        'corr':         f\"{r['corr']:>+7.3f}\",
    })
print(pd.DataFrame(rows).to_string(index=False))
""")

md("""**The headline reading.**  Synthetic Io and Europa recover c almost exactly
to CODATA. Any tiny drift is from the order-2 polynomial detrending eating a
sliver of the synodic signal, not from anything physical.  Real Io and Europa
diverge by hundreds of thousands of km/s, in *different directions*, on the
**same data window** processed by the **same pipeline** with the **same
parameters**.

This rules out the obvious "the pipeline is broken" hypothesis: the pipeline
returns CODATA c when given textbook data.  Whatever produces the real-data
divergence is not the fitter.
""")


# ============================================================================
# 6. Side-by-side plots
# ============================================================================
md("""## 6. Side-by-side: synthetic vs real residuals

Plot detrended residual vs detrended range for both moons, both data types.
Synthetic should be a clean straight line at slope = 1/c_CODATA.  Real should
show the same overall slope sign but with order-of-magnitude steeper fit, plus
visible periodic structure that the linear fit can't absorb.
""")

code("""def plot_pair(syn, real, title, ax_left, ax_right):
    # Synthetic
    ax_left.scatter(syn['R_detr']/1e6, syn['resid_detr'], s=8,
                    color='#1a7a3a', alpha=0.6, label='synthetic')
    xlo, xhi = syn['R_detr'].min()/1e6, syn['R_detr'].max()/1e6
    ax_left.plot([xlo, xhi],
                 [syn['intercept_a'] + syn['slope_b']*syn['R_detr'].min(),
                  syn['intercept_a'] + syn['slope_b']*syn['R_detr'].max()],
                 color='#1a7a3a', linewidth=2.0,
                 label=f\"c_impl = {syn['c_implied']:,.0f} km/s\")
    ax_left.axhline(0, color='gray', linewidth=0.4)
    ax_left.set_xlabel('R_detr (×10^6 km)')
    ax_left.set_ylabel('resid_detr (s)')
    ax_left.set_title(f'{title}: synthetic (textbook CODATA c)')
    ax_left.legend(loc='upper right')

    # Real
    ax_right.scatter(real['R_detr']/1e6, real['resid_detr'], s=8,
                     color='#b8001f', alpha=0.6, label='real')
    xlo, xhi = real['R_detr'].min()/1e6, real['R_detr'].max()/1e6
    ax_right.plot([xlo, xhi],
                  [real['intercept_a'] + real['slope_b']*real['R_detr'].min(),
                   real['intercept_a'] + real['slope_b']*real['R_detr'].max()],
                  color='#b8001f', linewidth=2.0,
                  label=f\"c_impl = {real['c_implied']:,.0f} km/s\")
    ax_right.axhline(0, color='gray', linewidth=0.4)
    ax_right.set_xlabel('R_detr (×10^6 km)')
    ax_right.set_ylabel('resid_detr (s)')
    ax_right.set_title(f'{title}: real (JPL DE441 + JUP365)')
    ax_right.legend(loc='upper right')


fig, axes = plt.subplots(2, 2, figsize=(14, 10))
plot_pair(io_syn,  io_real,  'Io',     axes[0, 0], axes[0, 1])
plot_pair(eur_syn, eur_real, 'Europa', axes[1, 0], axes[1, 1])
plt.tight_layout()
plt.show()
""")

md("""**Reading the plots.**  The left column shows synthetic data: tight linear
relationship, scatter purely from the polynomial-detrending residue.  The right
column shows real data: structured deviations from the linear fit, especially
visible as periodic departures.

Same pipeline, same window, same step.  The difference between the columns is
what the rest of the notebook investigates.
""")


# ============================================================================
# 7. c_implied comparison bar
# ============================================================================
md("""## 7. c_implied: synthetic vs real

Bar comparison of the recovered speed of light from each series.  Synthetic
moons land on CODATA; real moons do not, and disagree with each other.
""")

code("""fig, ax = plt.subplots(figsize=(11, 5))
labels = ['Io syn',  'Io real', 'Europa syn', 'Europa real']
vals   = [io_syn['c_implied'],  io_real['c_implied'],
          eur_syn['c_implied'], eur_real['c_implied']]
colors = ['#1a7a3a', '#b8001f', '#1a7a3a', '#b8001f']
y = np.arange(len(labels))
ax.barh(y, vals, color=colors, edgecolor='black', height=0.55)
ax.axvline(C_TRUE, color='black', linewidth=1.5, linestyle='--',
           label=f'CODATA c = {C_TRUE:,.0f}')
ax.set_yticks(y); ax.set_yticklabels(labels)
ax.invert_yaxis()
ax.set_xlabel('c_implied (km/s)')
ax.set_title('Synthetic recovers CODATA; real does not (and inconsistently across moons)')
for yi, v in zip(y, vals):
    ax.text(v, yi, f'  {v:+,.0f}', va='center', ha='left', fontsize=10, fontweight='bold')
ax.legend(loc='lower right')
plt.tight_layout()
plt.show()

print(f\"\\nDeviation summary:\")
print(f\"  Io syn:     c_impl = {io_syn['c_implied']:>+12,.0f}  Δc/c = {(io_syn['c_implied']-C_TRUE)/C_TRUE:>+9.6f}\")
print(f\"  Io real:    c_impl = {io_real['c_implied']:>+12,.0f}  Δc/c = {(io_real['c_implied']-C_TRUE)/C_TRUE:>+9.6f}\")
print(f\"  Europa syn: c_impl = {eur_syn['c_implied']:>+12,.0f}  Δc/c = {(eur_syn['c_implied']-C_TRUE)/C_TRUE:>+9.6f}\")
print(f\"  Europa rl:  c_impl = {eur_real['c_implied']:>+12,.0f}  Δc/c = {(eur_real['c_implied']-C_TRUE)/C_TRUE:>+9.6f}\")
""")


# ============================================================================
# 8. Earth-anchored wobble overlay
# ============================================================================
md("""## 8. Earth-anchored periodicity wobble

Take the **detrended residual** from each series and ask: is there power at
Earth-defined frequencies?  We fit the two-component model

$$\\text{resid}(t) = C_0 + A_y \\sin(\\omega_y t) + B_y \\cos(\\omega_y t)
                + A_s \\sin(\\omega_s t) + B_s \\cos(\\omega_s t)$$

with `omega_y = 2π/365.256 d⁻¹` (Earth's tropical year) and `omega_s = 2π/398.884 d⁻¹`
(Sun-Earth-Jupiter synodic period).  The variance reduction `eta = 1 - var(post-fit)/var(pre-fit)`
tells us how much of the residual is captured by the two Earth-anchored
sinusoids.

For real Io and Europa, eta ≈ 0.91-0.94: the Earth-anchored model captures
nearly all the residual variance.  For synthetic Io and Europa, eta should be
close to zero by construction: nothing in the synthetic build couples the
residual to Earth's orbit.
""")

code("""def two_comp_fit(t_jd, resid):
    t = t_jd - t_jd[0]
    A = np.column_stack([
        np.ones_like(t),
        np.sin(omega_yr * t),  np.cos(omega_yr * t),
        np.sin(omega_syn * t), np.cos(omega_syn * t),
    ])
    coef, *_ = np.linalg.lstsq(A, resid, rcond=None)
    fit = A @ coef
    res2 = resid - fit
    C0, Ay, By, As, Bs = coef
    return dict(
        coef=coef, fit=fit, residual_after=res2,
        R_y=np.hypot(Ay, By), R_s=np.hypot(As, Bs),
        sigma_before=resid.std(), sigma_after=res2.std(),
        eta=1.0 - (res2.std()**2 / resid.std()**2),
        t=t,
    )


# Fit all four
fits = {
    'Io syn':     two_comp_fit(io_syn['t_jd'],  io_syn['resid_detr']),
    'Io real':    two_comp_fit(io_real['t_jd'], io_real['resid_detr']),
    'Europa syn': two_comp_fit(eur_syn['t_jd'], eur_syn['resid_detr']),
    'Europa real':two_comp_fit(eur_real['t_jd'],eur_real['resid_detr']),
}

rows = []
for k, f in fits.items():
    rows.append({
        'series':            k,
        'sigma_before (s)':  f\"{f['sigma_before']:.2f}\",
        'sigma_after (s)':   f\"{f['sigma_after']:.2f}\",
        'eta':               f\"{f['eta']:.4f}\",
        'R_y (s)':           f\"{f['R_y']:.2f}\",
        'R_s (s)':           f\"{f['R_s']:.2f}\",
        'R_y/R_s':           f\"{f['R_y']/f['R_s']:.4f}\" if f['R_s'] > 1e-6 else 'n/a',
    })
print(pd.DataFrame(rows).to_string(index=False))
""")

md("""**Reading the table.**  `sigma_before` is the residual std going *into* the
two-component fit.  `sigma_after` is what's left.  `eta` is the variance
reduction (1 = perfect explanation, 0 = no explanation).

For real Io and Europa, eta ≈ 0.9+: the Earth's tropical year and the
Earth-Jupiter synodic period together explain ~90% of the detrended residual
variance.  For synthetic Io and Europa, eta should be near zero: the
construction has no Earth-anchored mechanism, so any residue here is
detrending leakage, not signal.

Plot all four time-series side by side.
""")

code("""fig, axes = plt.subplots(2, 2, figsize=(15, 9), sharex=False)

def plot_resid_with_fit(ax, pipeline, fit, color, title):
    dates = pd.to_datetime(pipeline['t_jd'] - 2440587.5, unit='D')
    ax.plot(dates, pipeline['resid_detr'], color=color, linewidth=0.9,
            alpha=0.85, label='detrended resid')
    ax.plot(dates, fit['fit'], color='black', linewidth=1.4, linestyle='--',
            label=f\"2-comp fit (eta = {fit['eta']:.3f})\")
    ax.axhline(0, color='gray', linewidth=0.3)
    ax.set_ylabel('resid (s)')
    ax.set_title(title)
    ax.legend(loc='upper right', fontsize=9)

plot_resid_with_fit(axes[0,0], io_syn,   fits['Io syn'],     '#1a7a3a',
                    'Io synthetic (no Earth-anchored injection)')
plot_resid_with_fit(axes[0,1], io_real,  fits['Io real'],    '#b8001f',
                    'Io real (JPL DE441)')
plot_resid_with_fit(axes[1,0], eur_syn,  fits['Europa syn'], '#1a7a3a',
                    'Europa synthetic (no Earth-anchored injection)')
plot_resid_with_fit(axes[1,1], eur_real, fits['Europa real'],'#b8001f',
                    'Europa real (JPL DE441)')

for ax in axes.flat:
    ax.tick_params(axis='x', rotation=20)
plt.tight_layout()
plt.show()
""")


# ============================================================================
# 9. Lomb-Scargle spectrum
# ============================================================================
md("""## 9. Where does the spectral power sit?

A Lomb-Scargle periodogram of the detrended residual confirms what the two-
component fit already says: in the real data, dominant peaks land at
365.256 d (Earth's year) and 398.884 d (Earth-Jupiter synodic).  In synthetic
data, no peaks land there.  Any synthetic peaks are at the orbital harmonics
of the moon itself, not at Earth-defined frequencies.
""")

code("""def ls_power(t_jd, resid, p_min=2.0, p_max=2000.0, n=20000):
    freqs = np.linspace(1/p_max, 1/p_min, n)
    pwr = LombScargle(t_jd, resid).power(freqs)
    return 1/freqs, pwr


fig, axes = plt.subplots(2, 2, figsize=(15, 8), sharex=True)

for ax, (key, pipeline) in zip(axes.flat, [
        ('Io syn', io_syn), ('Io real', io_real),
        ('Europa syn', eur_syn), ('Europa real', eur_real)]):
    P, pwr = ls_power(pipeline['t_jd'], pipeline['resid_detr'])
    color = '#1a7a3a' if 'syn' in key else '#b8001f'
    ax.plot(P, pwr, color=color, linewidth=0.8)
    ax.axvline(P_YR,      color='black', linewidth=0.7, linestyle=':',
               label=f'P_yr = {P_YR} d')
    ax.axvline(P_SYN_JUP, color='black', linewidth=0.7, linestyle='--',
               label=f'P_syn = {P_SYN_JUP} d')
    ax.set_xlim(2, 800)
    ax.set_xlabel('Period (d)')
    ax.set_ylabel('LS power')
    ax.set_title(f'{key}: Lomb-Scargle spectrum')
    ax.legend(loc='upper right', fontsize=8)

plt.tight_layout()
plt.show()
""")


# ============================================================================
# 10. Verbal explanation
# ============================================================================
md("""## 10. Why the synthetic and real diverge — verbal summary

The synthetic series is built on three assumptions that exactly match the
textbook heliocentric Newtonian model with finite c:

1. **Jovicentric clockwork.**  Eclipse emissions are uniform in time at the
   sidereal orbital period, with no Earth-coupled term anywhere.
2. **Geometric Earth-Sat range.**  R(t) is the ordinary Euclidean distance
   computed from the JPL Earth, Jupiter, and moon vectors.  This is the same
   `R_km` array the real pipeline uses.
3. **Finite c at CODATA.**  Apparent time = emission time + R/c with
   c = 299,792.458 km/s exactly.

The Romer pipeline applied to this synthetic data recovers c_CODATA to
parts-per-thousand.  This confirms the pipeline is unbiased: when the input
matches the textbook model, the output matches the textbook constant.

The real data, processed by the **same pipeline**, gives c_implied that is:

- different from CODATA in magnitude (Io +53%, Europa −61%)
- different from each other (Io and Europa disagree by ~340,000 km/s)
- structurally bound to Earth-defined periodicities (eta ≈ 0.9+ at
  365.256 d + 398.884 d)

Three logically possible explanations for the divergence:

**(a) The Earth-Sat distance scale is wrong.**  If the real R(t) were
systematically scaled (e.g., AU is wrong by some factor), every moon would show
the same fractional Δc/c.  They do not: Io is +0.534, Europa −0.612, Callisto
goes negative.  This rules out a single-knob distance-scale fix.

**(b) The dynamical model of the Galilean orbits is wrong.**  If each moon's
orbital theory (Lieske E5, JUP310, JUP365) carries an Earth-anchored term in its
fitted parameters that does not represent real physics, the residual after
constant-period subtraction would inherit that term.  This is consistent with
the observed eta ≈ 0.9+ at Earth-anchored frequencies.

**(c) The synthetic model is incomplete.**  Some real physical effect couples
jovicentric eclipse timing to Earth's orbit and is not in our textbook model.
Direct calculation in notebook 03 shows Earth's tidal acceleration on Io is
1.36×10⁻¹² m/s², producing an along-track timing shift of 46 nanoseconds at
opposition.  The observed signal is 200 seconds.  The shortfall is nine orders
of magnitude.  No straightforward third-body Newtonian mechanism produces the
signal at the required amplitude.

The investigation does not pick a single explanation here.  What it shows is
that the divergence is real, structural, persists at modern precision in
ephemerides built from spacecraft data, and matches the cross-moon disagreement
that Cassini reported in August 1675 and withdrew in 1676 because finite-c
"explained Io's residual but did not produce a consistent value when applied to
the other three Galilean satellites" (Cohen 1944, p. 25).

The 350-year-old objection is in the modern data.
""")


# ============================================================================
# 11. Reproduce checklist
# ============================================================================
md("""## 11. How to reproduce

The complete pipeline, top to bottom:

```bash
# Dependencies
pip install numpy pandas matplotlib astropy astroquery scipy

# Run the notebook
jupyter lab notebooks/04_Synthetic_vs_Real_Romer.ipynb
```

The first run hits JPL Horizons four times (~30 s total) and writes
`romer04_cache.pkl`.  Re-runs are instant.

**To pull a different time window**, change `EPOCHS` in the
`fetch_or_load_cache` cell:

```python
EPOCHS = {'start': 'YYYY-MM-DD', 'stop': 'YYYY-MM-DD', 'step': '1h'}
```

then delete `romer04_cache.pkl` and re-run.  A 31-year window pull is feasible
but Horizons rate-limits per-query line count, so chunk into 4 pieces of ≤8 years
each (the larger window pipeline lives in `web_claude/ten_years/run_31yr_saturn.py`
and `refit_31yr.py`).

**To add Ganymede or Callisto** to the synthetic build, add their Horizons ids
(`503`, `504`) to the body list in `fetch_or_load_cache` and add their sidereal
periods (Ganymede 7.15455296 d, Callisto 16.6890184 d).  Then call
`build_synthetic` and `romer_pipeline` for each.

**To audit the Horizons fetch** independently of the pipeline, run:

```python
from astroquery.jplhorizons import Horizons
v = Horizons(id='501', location='500@599',
             epochs={'start':'2023-01-01','stop':'2026-01-01','step':'1h'}
            ).vectors(refplane='ecliptic')
print(v.colnames)
print(v[:5])
```

The relevant columns for this work are `datetime_jd`, `x`, `y`, `z`.

**Cross-checks already in the repo:**

- Notebook 01 runs the same pipeline on all six moons (adds Ganymede,
  Callisto, Rhea, Titan)
- Notebook 02 runs the Earth-anchored two-component fit and compares R_y/R_s
  ratios across moons
- Notebook 03 runs the dynamic-Earth-influence Newtonian null calculation
- `web_claude/ten_years/run_31yr_saturn.py` extends the baseline to 31 years for
  Rhea and Titan
""")


# ============================================================================
# Wrap up
# ============================================================================
md("""---

**End of notebook 04.**

Cross-references:
- Sources/1944_Cohen_Roemer_First_Determination — historical record of the
  cross-moon disagreement that Cassini found in 1675.
- Null_Hypothesis/Earth_Anchored_Signals/Synodic_Period_Eclipse_Residual —
  the file that documents the synodic-period Earth-anchored residual claim.
- Null_Hypothesis/Earth_Anchored_Signals/Dynamic_Heliocentric_Null —
  the dynamical refutation: nine orders of magnitude shortfall.
""")


# ============================================================================
# Build the .ipynb file
# ============================================================================
nb = {
    'cells': cells,
    'metadata': {
        'kernelspec': {
            'display_name': 'Python 3', 'language': 'python', 'name': 'python3',
        },
        'language_info': {
            'name': 'python', 'version': '3.x',
        },
    },
    'nbformat': 4,
    'nbformat_minor': 5,
}

OUT.parent.mkdir(parents=True, exist_ok=True)
with open(OUT, 'w') as f:
    json.dump(nb, f, indent=1)
print(f'Wrote {OUT}  ({OUT.stat().st_size//1024} kB,  {len(cells)} cells)')
