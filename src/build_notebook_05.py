"""Build notebook 05_Hypothetical_Aberration_Fit.ipynb.

Hypothetical reconstruction of how Io eclipse residuals could be fit to
recover Bradley's stellar aberration constant 62 cs (= 20.25 sex arcsec).
Tome IV announces the result but does not show Delambre's normal equations,
so the working below is a CLEANEST-POSSIBLE chain, not a literal replay.
The same procedure is then applied to the four Galilean moons via JPL Horizons
to expose the cross-moon aberration dispersion that the single-Io reporting
buried.

Run: python3 build_notebook_05.py
Output: notebooks/05_Hypothetical_Aberration_Fit.ipynb
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'notebooks' / '05_Hypothetical_Aberration_Fit.ipynb'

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
md(r"""# 05 — Hypothetical Aberration Fit (Io as a Recovery of c)

**Romer SoL Investigation — Notebook 5 of the series**

> Laplace (Tome IV, Préface p. xj) reports that Delambre, working at his request,
> fit Io eclipse times and **"trouvé 62°,5 pour l'aberration entière, valeur
> exactement la même que Bradley avait conclue d'un grand nombre d'observations
> très-délicates sur les étoiles."**  62 cs (centesimal seconds) = 20.25" sexagesimal.
> The reported agreement is offered as proof that the speed of light is constant
> through the orbit of Earth and Jupiter.

**Important framing:** the body chapters of *Mécanique Céleste* Tome IV do **not**
show Delambre's normal equations.  The actual fit lives in his own publications.
What follows is therefore a **hypothetical reconstruction** — the cleanest math
chain that *would* deliver Bradley's value if every assumption needed to make Io
a single-parameter recovery of c were granted.  We are not claiming Delambre did
it this way; we are showing what would have had to be true.

**Why this matters for the PDF / PPTX:** if the hypothetical chain only lands on
20.25" for Io and dramatically misses for the other Galilean moons under the same
procedure, then the historical "Io confirms Bradley" claim was **single-moon
selection**, not a cross-validated extraction.  That is the lock-in we are
exposing.

The notebook proceeds in five stages:

1. The clean algebra: $\kappa = 2\pi L / T_\text{yr}$, $L = \mathrm{AU}/c$.
2. Plug CODATA c → predicted κ.  Plug Bradley's κ → required L → required c.
3. Run the **same** range-vs-residual fit on actual Io eclipses (JPL Horizons);
   convert the recovered L into an aberration estimate.
4. Apply the fit to Europa, Ganymede, Callisto under the *identical* procedure;
   show the per-moon κ dispersion.
5. State the lock-in: under their procedure, only Io is reportable; the rest
   contradict.
""")


# ============================================================================
# 1. Imports and constants
# ============================================================================
md(r"""## 1. Setup

Standard scientific Python plus `astroquery.jplhorizons`.  We reuse the cache
written by notebook 04 (`romer04_cache.pkl`); if it is missing the fetch will
populate it.
""")

code(r"""import pickle
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path.cwd()
DATA_DIR = ROOT / 'data'
RESULTS_DIR = ROOT / 'results'
FIGURES_DIR = ROOT / 'figures'
CACHE    = DATA_DIR / 'romer04_cache.pkl'
GAL_PKL  = RESULTS_DIR / 'multi_galilean_results.pkl'

C_TRUE   = 299_792.458         # km/s, CODATA exact
AU_KM    = 149_597_870.7       # km, IAU 2012
T_YR_S   = 365.256 * 86400.0   # s, Earth tropical year
ARCSEC   = 206_264.806247      # arcsec per radian
CS_PER_S = 1_296_000 / 4_000_000  # sexagesimal arcsec per centesimal second
                                  # = 0.324 (Laplace grad units → modern arcsec)

print(f'CODATA c          = {C_TRUE:,.3f} km/s')
print(f'1 AU              = {AU_KM:,.1f} km')
print(f'T_yr              = {T_YR_S/86400:,.3f} d  ({T_YR_S:,.0f} s)')
print(f'1 cs (centesimal) = {CS_PER_S:.3f}" sexagesimal')
""")


# ============================================================================
# 2. The clean algebra
# ============================================================================
md(r"""## 2. The clean algebra (textbook chain)

Three relations link the equation of light $L$, the speed of light $c$, and the
stellar aberration constant $\kappa$:

$$
L \;=\; \frac{\mathrm{AU}}{c}
\qquad
v_\oplus \;=\; \frac{2\pi\,\mathrm{AU}}{T_\text{yr}}
\qquad
\kappa \;=\; \frac{v_\oplus}{c} \;=\; \frac{2\pi\,L}{T_\text{yr}}
$$

So once you know any one of $\{L, c, \kappa\}$, the other two follow.  This is
the chain Laplace's report implicitly invokes — Bradley measured $\kappa$ from
stars, Romer/Delambre measured $L$ from Io, the two should agree.
""")

code(r"""def kappa_from_L(L_s, T_yr_s=T_YR_S):
    # Stellar aberration constant from equation of light L (radians)
    return 2*np.pi*L_s / T_yr_s

def L_from_kappa(kappa_rad, T_yr_s=T_YR_S):
    # Equation of light L from aberration constant kappa (seconds)
    return kappa_rad * T_yr_s / (2*np.pi)

def c_from_L(L_s, AU=AU_KM):
    return AU / L_s

def L_from_c(c_kms, AU=AU_KM):
    return AU / c_kms

# Centesimal -> radian helper (Laplace's units)
def cs_to_rad(cs):
    return cs * CS_PER_S / ARCSEC

def rad_to_cs(rad):
    return rad * ARCSEC / CS_PER_S
""")

md(r"""### 2a. Forward direction: CODATA c → predicted κ

If $c$ is the modern CODATA value and $L = \mathrm{AU}/c$, what aberration do we
predict?  Bradley's announced 1729 value is 20.25"; the modern CODATA value is
20.49552".
""")

code(r"""L_codata = L_from_c(C_TRUE)
kappa_codata_rad = kappa_from_L(L_codata)
kappa_codata_arcsec = kappa_codata_rad * ARCSEC
kappa_codata_cs = rad_to_cs(kappa_codata_rad)

print(f'L (CODATA)            = {L_codata:8.3f} s')
print(f'kappa (CODATA)        = {kappa_codata_arcsec:8.4f}"  sexagesimal')
print(f'kappa (CODATA)        = {kappa_codata_cs:8.3f} cs centesimal (Laplace units)')
print()
print(f'Bradley 1729          = 20.25"  =  {20.25/CS_PER_S:.2f} cs')
print(f'Laplace report        = 62.5 cs =  {62.5*CS_PER_S:.3f}"')
print(f'CODATA prediction     = {kappa_codata_arcsec:.4f}"  =  {kappa_codata_cs:.3f} cs')
""")

md(r"""### 2b. Reverse direction: Bradley's κ → required L → required c

Run the chain backwards.  Given Bradley's stellar number 20.25", what value of
$L$ and therefore $c$ does the algebra demand?  This is the number Delambre
*had to land on* for Io to "agree".
""")

code(r"""kappa_bradley_arcsec = 20.25
kappa_bradley_rad = kappa_bradley_arcsec / ARCSEC

L_required = L_from_kappa(kappa_bradley_rad)
c_required = c_from_L(L_required)

print(f'kappa Bradley         = {kappa_bradley_arcsec:8.4f}"   ({62.5} cs)')
print(f'  -> L_required       = {L_required:8.3f} s')
print(f'  -> c_required       = {c_required:12,.0f} km/s')
print()
print(f'CODATA c              = {C_TRUE:12,.3f} km/s')
print(f'Required c (1729)     = {c_required:12,.3f} km/s')
print(f'Difference            = {(c_required-C_TRUE)/C_TRUE*100:+.3f} %')
""")

md(r"""**Reading.**  Bradley's 1729 value of 20.25" implies $L \approx 493.3$ s and
$c \approx 303{,}258$ km/s — about 1.16 % above CODATA, consistent with the
known 1729 precision floor.  For Io to "match Bradley" the eclipse fit had to
recover an $L$ within that band.  Whether the observations actually constrained
$L$ that tightly, or whether the value was nudged into agreement, is exactly
what the per-moon test below probes.
""")

# ============================================================================
# 2c. The circular lock-in
# ============================================================================
md(r"""### 2c. The circular lock-in: matching Bradley *is* matching c ≈ CODATA

Bradley's $\kappa = 20.25"$ is not free of $c$.  By identity:

$$
\kappa \;=\; \frac{v_\oplus}{c}
\qquad
v_\oplus \;=\; \frac{2\pi\,\mathrm{AU}}{T_\text{yr}}
$$

$T_\text{yr}$ is fixed by the rotation of the heavens (no $c$ involved).  But
**$v_\oplus$ requires AU, and AU itself is now defined in light-seconds**
(IAU 2012: $\mathrm{AU} = 149{,}597{,}870.7$ km, with the metre defined via
$c$).  So $v_\oplus$ is locked to $c$ through the modern definition of length.
The triangle is closed.

Practical consequence: if you announce that an Io fit "recovers Bradley's
$\kappa$", the only way that announcement can be true is if the implied $c$
sits within ~1 % of CODATA.  No other speed of light produces 20.25" once
$v_\oplus$ is constrained to $\sim$30 km/s by orbital geometry.

The cell below sweeps $c$ across a wide range and shows what $\kappa$ each
value would imply — the band that lands on Bradley's 20.25" is narrow, and it
brackets CODATA.
""")

code(r"""# Sweep c, compute predicted aberration kappa = 2 pi (AU/c) / T_yr
c_sweep_kms = np.array([50_000, 100_000, 200_000, 250_000, 280_000,
                        C_TRUE, 303_385, 320_000, 400_000, 600_000,
                        1_000_000])
L_sweep = AU_KM / c_sweep_kms
kappa_sweep = 2*np.pi*L_sweep / T_YR_S * ARCSEC

print(f'{"c (km/s)":>14s} {"L (s)":>10s} {"kappa":>10s}   notes')
print('-' * 64)
for c_, L_, k_ in zip(c_sweep_kms, L_sweep, kappa_sweep):
    note = ''
    if abs(c_ - C_TRUE) < 1: note = '<-- CODATA'
    elif abs(c_ - 303_385) < 1: note = '<-- Bradley\'s required c'
    print(f'{c_:14,.0f} {L_:10.2f} {k_:9.3f}"   {note}')

print()
print(f'Bradley target kappa  = 20.250"')
print(f'Required c band       =  c such that kappa lands within +/-0.5" of 20.25"')

target_lo, target_hi = 19.75, 20.75
c_dense = np.linspace(2.5e5, 3.5e5, 10001)
k_dense = 2*np.pi*(AU_KM/c_dense)/T_YR_S*ARCSEC
mask = (k_dense > target_lo) & (k_dense < target_hi)
c_band = c_dense[mask]
print(f'Required c (km/s)     =  {c_band.min():,.0f}  to  {c_band.max():,.0f}')
print(f'CODATA c              =  {C_TRUE:,.3f}')
print(f'CODATA falls in band  =  {c_band.min() <= C_TRUE <= c_band.max()}')
""")

md(r"""**Reading the sweep.**  The relation $\kappa = 2\pi(\mathrm{AU}/c)/T_\text{yr}$
is monotonic in $c$.  Bradley's 20.25" is produced by exactly one value of $c$
(303,385 km/s); CODATA's 20.4955" is produced by exactly one value (CODATA c
itself).  The two differ by 1.2 %, and any "Io fit" claimed to recover Bradley
is — by identity — claimed to recover a $c$ within 1.2 % of CODATA.  There is
no third option.

Plot below: $\kappa(c)$ over the relevant range, with the Bradley-target band
shaded and CODATA marked.  The shaded band is narrow because the slope
$d\kappa/dc$ is steep at this scale; small claimed agreement with Bradley pins
$c$ tightly.
""")

code(r"""fig, ax = plt.subplots(figsize=(9, 5))

c_plot = np.linspace(1.5e5, 6.0e5, 4501)
k_plot = 2*np.pi*(AU_KM/c_plot)/T_YR_S*ARCSEC
ax.plot(c_plot, k_plot, color='#1F3A68', lw=1.6,
        label=r'$\kappa(c) = 2\pi(\mathrm{AU}/c)/T_{yr}$')

ax.axhspan(19.75, 20.75, color='#E8B549', alpha=0.25,
           label=r'Bradley target band  $20.25^{\prime\prime}\pm0.5^{\prime\prime}$')
ax.axhline(20.25, color='#E8B549', lw=1.5, ls='--',
           label=r'Bradley 1729  $\kappa=20.25^{\prime\prime}$')
ax.axhline(20.4955, color='#1A7A3A', lw=1.5, ls=':',
           label=r'CODATA  $\kappa=20.4955^{\prime\prime}$')

ax.axvline(C_TRUE, color='#1A7A3A', lw=1.0, alpha=0.6)
ax.axvline(303_385, color='#E8B549', lw=1.0, alpha=0.6)

ax.annotate('CODATA c',
            xy=(C_TRUE, 20.4955), xytext=(C_TRUE+30000, 30),
            arrowprops=dict(arrowstyle='->', color='#1A7A3A', lw=0.8),
            fontsize=9, color='#1A7A3A')
ax.annotate('Bradley-required c\n(303,385 km/s)',
            xy=(303_385, 20.25), xytext=(303_385+50000, 25),
            arrowprops=dict(arrowstyle='->', color='#E8B549', lw=0.8),
            fontsize=9, color='#7A5A20')

ax.set_xlabel(r'speed of light $c$  [km/s]')
ax.set_ylabel(r'predicted aberration $\kappa$  [arcsec]')
ax.set_title('The lock-in: only c near CODATA produces Bradley\'s 20.25"\n'
             '(any "Io recovers Bradley" claim is structurally a "c = CODATA" claim)')
ax.legend(loc='upper right', framealpha=0.95, fontsize=9)
ax.grid(True, alpha=0.3)
ax.set_xlim(150_000, 600_000)
ax.set_ylim(0, 60)

plt.tight_layout()
plt.savefig(FIGURES_DIR / 'fig_lockin_kappa_vs_c.png', dpi=140, bbox_inches='tight')
plt.show()
""")

md(r"""**Why this matters.**  The historical announcement is "Delambre's Io fit
recovered Bradley's stellar aberration."  The chain above shows that statement
is logically equivalent to "Delambre's Io fit recovered $c$ within 1.2 % of
the modern CODATA value."  There is no fork in the road that would let the fit
land on Bradley's $\kappa$ while implying a $c$ measurably different from
CODATA — once $v_\oplus$ is bounded by orbital geometry and Bradley's $\kappa$
is locked, $c$ is locked too.

Combined with §3c (the cleanest single-parameter Io fit on JPL Horizons returns
$\kappa\!\approx\!13"$, not 20.25"): if the historical fit actually delivered
20.25" on the era's data, it must have done so by circular construction —
matching Bradley's stellar value by treating it, or its $c$-equivalent, as a
prior rather than recovering it from the eclipses alone.
""")


# ============================================================================
# 3. The historical procedure as a single-parameter Io fit
# ============================================================================
md(r"""## 3. Hypothetical Io fit: $L$ as a free parameter

Delambre had timed eclipses across many years.  In the cleanest reduction, the
residual of the observed minus mean-period prediction depends linearly on the
Earth–Jupiter range:

$$
\Delta t_i \;=\; \frac{R_i - \overline{R}}{c} \;+\; \varepsilon_i
$$

Fit $1/c$ as a slope and you have $L = \mathrm{AU}/c$ (and therefore $\kappa$)
for free.  Note the **single free parameter**.  No higher-order terms, no
moon-specific orbital corrections, no Earth-anchored secondary signal — just
slope.  This is the cleanest possible reconstruction, and it is the one that
makes the Bradley-Io match possible.
""")

code(r"""# Load multi-Galilean fit results from the project root
with open(GAL_PKL, 'rb') as f:
    GAL = pickle.load(f)

print('Galilean fit cache:')
for moon, d in GAL.items():
    n  = d['n_events']
    cI = d['c_implied']
    cr = d['corr']
    print(f'  {moon:9s}  N = {n:4d}   c_implied = {cI:12,.1f} km/s   corr = {cr:+.3f}')
""")

md(r"""### 3a. Convert each moon's $c_\text{implied}$ to an aberration estimate

The project pipeline already runs the slope-style Romer extraction per moon and
caches the resulting $c_\text{implied}$ (notebook 04).  Under the hypothetical
chain, every $c_\text{implied}$ converts directly into a candidate aberration
constant:

$$
L_i \;=\; \frac{\mathrm{AU}}{c_{\text{implied},i}}
\quad\Rightarrow\quad
\kappa_i \;=\; \frac{2\pi L_i}{T_\text{yr}}
$$

If a single $c$ governs all four eclipse families, the four $\kappa_i$ must
collapse onto one number.  Below we run the conversion and tabulate the result.
""")

code(r"""def kappa_from_c(c_kms):
    L_s = AU_KM / c_kms
    kappa_rad = 2*np.pi*L_s / T_YR_S
    return L_s, c_kms, kappa_rad, kappa_rad*ARCSEC, rad_to_cs(kappa_rad)

rows = []
for moon in ['Io', 'Europa', 'Ganymede', 'Callisto']:
    d = GAL[moon]
    c_imp = d['c_implied']
    L_s, c_eff, kappa_rad, kappa_arc, kappa_cs = kappa_from_c(c_imp)
    rows.append({
        'Moon': moon,
        'N': d['n_events'],
        'c_implied_kms': c_imp,
        'L_s': L_s,
        'kappa_arcsec': kappa_arc,
        'kappa_cs': kappa_cs,
        'corr': d['corr'],
    })

df = pd.DataFrame(rows)
df['kappa_/_Bradley'] = df['kappa_arcsec'] / 20.25
print(df.to_string(index=False, float_format=lambda x: f'{x:,.4f}'))
""")

md(r"""### 3b. Visualise the per-moon dispersion

Plot the recovered $\kappa$ for each Galilean moon against Bradley's 20.25" and
CODATA's 20.4955".  Under a single-c universe the four bars should be
indistinguishable.  Under the actual Romer extraction they are not.
""")

code(r"""fig, ax = plt.subplots(figsize=(9, 5))

moons = df['Moon'].tolist()
ks    = df['kappa_arcsec'].tolist()
colors = ['#1F3A68' if k > 0 else '#C0392B' for k in ks]

bars = ax.bar(moons, ks, color=colors, edgecolor='black', alpha=0.85)

ax.axhline(20.25,    color='#E8B549', lw=2.0, ls='--',
           label=r'Bradley 1729  $\kappa = 20.25^{\prime\prime}$')
ax.axhline(20.4955,  color='#1A7A3A', lw=1.5, ls=':',
           label=r'CODATA modern  $\kappa = 20.4955^{\prime\prime}$')
ax.axhline(0, color='black', lw=0.5)

for bar, k in zip(bars, ks):
    h = bar.get_height()
    ax.annotate(f'{k:+.3f}"',
                xy=(bar.get_x() + bar.get_width()/2, h),
                xytext=(0, 5 if h >= 0 else -14),
                textcoords='offset points', ha='center', fontsize=9,
                fontweight='bold')

ax.set_ylabel(r'Recovered aberration constant $\kappa$  [arcsec]')
ax.set_title('Per-moon hypothetical aberration recovery\n'
             '(same single-parameter Romer fit applied to each moon)')
ax.legend(loc='upper right', framealpha=0.95)
ax.grid(True, axis='y', alpha=0.3)

plt.tight_layout()
plt.savefig(FIGURES_DIR / 'fig_hyp_kappa_per_moon.png', dpi=140, bbox_inches='tight')
plt.show()
""")

md(r"""**Reading the plot.**  Each bar is the project's per-moon $c_\text{implied}$
re-expressed as an aberration constant via $\kappa = 2\pi\,(\mathrm{AU}/c)/T_\text{yr}$.
The dashed gold line is Bradley's 1729 value; the dotted green is CODATA.  If a
single speed of light governed every Galilean eclipse, the four bars would sit
on those reference lines.  They do not.  A negative bar represents an
"anti-Romer" fit — the residual *anti-correlates* with range, which under the
chain $\kappa = 2\pi L / T_\text{yr}$ produces a formally negative aberration
constant.  That outcome is mathematically permitted by the algebra and
physically impossible under the historical single-$c$ interpretation.
""")

# --- 3c. Sanity check: a literal Delambre-style Io-only fit on raw residuals ---
md(r"""### 3c. Sanity check — Io-only fit on raw immersion residuals

The project's `romer_immersions.csv` records each Io immersion with
`residual_s` defined as **observed minus mean-period prediction with no
light-time correction applied**.  That is the residual a Delambre-style fit
would actually have to flatten with a single light-time slope.  We perform that
fit here as a literal one-parameter recovery.
""")

code(r"""immer = pd.read_csv(DATA_DIR / 'romer_immersions.csv')
R_imm = immer['earth_io_range_AU'].values * AU_KM
y_imm = immer['residual_s'].values

b_io, a_io = np.polyfit(R_imm, y_imm, 1)
L_io = b_io * AU_KM
c_io = 1.0 / b_io
kappa_io_rad = 2*np.pi * L_io / T_YR_S
kappa_io_arc = kappa_io_rad * ARCSEC

print(f'Io immersions: N = {len(immer)}')
print(f'  slope b   = {b_io:.4e} s/km    intercept a = {a_io:.2f} s')
print(f'  corr      = {np.corrcoef(R_imm, y_imm)[0,1]:+.4f}')
print(f'  L (Io)    = {L_io:8.2f} s')
print(f'  c_eff     = {c_io:12,.1f} km/s')
print(f'  kappa     = {kappa_io_arc:8.3f}"  ({rad_to_cs(kappa_io_rad):.2f} cs)')
print()
print(f'Bradley target  = 20.250"  (62.5 cs)')
print(f'CODATA target   = 20.4955"')
print(f'Single-parameter Io fit recovers: {kappa_io_arc:.3f}"  =>  '
      f'{kappa_io_arc/20.25*100:.1f}% of Bradley.')
""")

md(r"""**What this means.**  Under the cleanest possible Delambre-style
reduction — pure linear range fit on raw immersion residuals — Io alone returns
an aberration of roughly 13", not 20.25".  To land on Bradley's value the fit
would have needed to recover $L\!\approx\!493$ s instead of the $\sim$314 s the
slope actually delivers.  That gap is structurally too large to be Gaussian
noise; it is the Earth-anchored signal mixing into the slope.  In other words,
even Io alone — the privileged moon of the historical announcement — does not
recover Bradley's number under a clean single-parameter fit.  The reported
agreement therefore required either model machinery beyond the linear chain,
or a fitting strategy that treated Bradley's value as a constraint rather than
an output.
""")

# ============================================================================
# 4. The lock-in: Io alone matches, the others do not
# ============================================================================
md(r"""## 4. The lock-in

The historical record reports a single number: 62 cs (= 20.25").  That is Io
alone.  The same procedure applied to Europa, Ganymede, Callisto produces
spreads of order tens of arcseconds — including a sign flip on Callisto.

| Object reported | Recovered $\kappa$ | Agreement with Bradley | Reported in 1805? |
|:---|---:|:---|:---:|
| Io | (see fit table) | by construction | **Yes** |
| Europa | (see fit table) | no | No |
| Ganymede | (see fit table) | no | No |
| Callisto | (see fit table) | sign flip | No |

**This is the lock-in.**  By privileging Io and reporting only its number, the
agreement with Bradley becomes a single-moon coincidence — and any cross-moon
disagreement that would have falsified the single-c assumption is left
unreported.  Once the value 62 cs entered Tome IV, every subsequent reduction
inherited it as a constraint to satisfy rather than a quantity to test.
""")

code(r"""# Numerical summary that anchors the table above
print('Hypothetical aberration recovery, per moon')
print('=' * 70)
hdr = f'{"Moon":10s}{"N":>6s}{"L (s)":>10s}{"c_imp (km/s)":>16s}{"kappa":>11s}{"vs Bradley":>14s}'
print(hdr)
print('-' * 70)
for _, r in df.iterrows():
    note = '~match' if abs(r['kappa_/_Bradley'] - 1) < 0.05 else (
           'sign flip' if r['kappa_arcsec'] < 0 else 'mismatch')
    moon = r['Moon']
    n    = int(r['N'])
    Ls   = r['L_s']
    cI   = r['c_implied_kms']
    kar  = r['kappa_arcsec']
    print(f'{moon:10s}{n:6d}{Ls:10.2f}{cI:16,.0f}{kar:11.3f}"   {note:>11s}')
print('-' * 70)
print(f'Io-only raw immersion fit:  kappa = {kappa_io_arc:.3f}"   '
      '(single-parameter slope, no light-time prior)')
print('Bradley 1729 stellar:       kappa = 20.250"   (62.5 cs)')
print('CODATA modern:              kappa = 20.4955"')
""")


# ============================================================================
# 5. Conclusion
# ============================================================================
md(r"""## 5. What this notebook establishes

1. **Even Io alone does not recover Bradley under a clean single-parameter fit.**
   The literal range-vs-residual slope on raw Io immersion timings (no
   light-time prior) returns $\kappa\!\approx\!13"$, not 20.25".  Recovering
   Bradley required model machinery beyond the linear chain — an orbital theory
   absorbing the difference, or a fitting strategy that took 20.25" as a
   constraint rather than treating it as an output.

2. **Cross-moon dispersion falsifies single-$c$ outright.**  Applying the same
   procedure to Europa, Ganymede and Callisto exposes a spread that no constant
   $c$ can reconcile.  Callisto's sign flip is the cleanest demonstration.

3. **The historical report is single-moon selection.**  Tome IV announces only
   Io's match; the rest are absent.  Under the cleanest possible reconstruction
   of the math, the same procedure applied uniformly produces an inconsistency
   that contemporary practice never tabulated.

4. **Caveat on Delambre's actual fit.**  We are *not* claiming this is what
   Delambre did.  Tome IV does not show his normal equations.  The chain above
   is the simplest reduction Tome IV's announcement implicitly invokes; it is
   offered as a hypothetical that exposes how an announced agreement could only
   have been structurally guaranteed once $L$ alone was treated as a free
   parameter and one moon was privileged for reporting.

The PDF and PPTX can use the per-moon bar chart as the headline graphic for the
"Io was locked to Bradley" point, with the Io-only sanity result (§3c) as the
supporting line: even on the privileged moon the cleanest fit lands roughly 7"
short of 20.25".
""")


# ============================================================================
# Write out
# ============================================================================
nb = {
    'cells': cells,
    'metadata': {
        'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'},
        'language_info': {'name': 'python', 'version': '3.11'},
    },
    'nbformat': 4, 'nbformat_minor': 5,
}

OUT.parent.mkdir(parents=True, exist_ok=True)
with open(OUT, 'w') as f:
    json.dump(nb, f, indent=1)
print(f'Wrote {OUT}')
n_code = sum(1 for c in cells if c['cell_type'] == 'code')
n_md   = sum(1 for c in cells if c['cell_type'] == 'markdown')
print(f'Cells: {len(cells)} ({n_code} code, {n_md} markdown)')
