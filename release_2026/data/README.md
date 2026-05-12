# Per-moon eclipse data — 3-yr window (2023–2026)

Raw eclipse-event tables used in the Earth-Anchored Signals v2 release.
One CSV per moon. Window matches §1.1 of the v2 PDF.

## Files

| File | Moon | Parent | N events |
|------|------|--------|----------|
| `Jupiter_Io_3yr.csv` | Io | Jupiter | 619 |
| `Jupiter_Europa_3yr.csv` | Europa | Jupiter | 308 |
| `Jupiter_Ganymede_3yr.csv` | Ganymede | Jupiter | 153 |
| `Jupiter_Callisto_3yr.csv` | Callisto | Jupiter | 15 |
| `Saturn_Rhea_3yr.csv` | Rhea | Saturn | 144 |
| `Saturn_Titan_3yr.csv` | Titan | Saturn | 23 |

## Columns

| Column | Type | Description |
|--------|------|-------------|
| `t_emit_JD` | float | Emission time, Julian Date in TDB. Geometric (no light-time correction applied). |
| `t_emit_ISO_UTC` | string | Same instant, ISO-8601 UTC, for human reading. |
| `R_km` | float | Earth-Sat range at the emission time, in km. Computed at `t_emit_JD` from interpolated Earth, Parent, and Satellite heliocentric ecliptic-J2000 position vectors. |
| `resid_s` | float | Residual after linear-period subtraction on event index, in seconds. Computed as `t_emit_s − (T0 + P · n)` where `n` is the event-index and `P, T0` come from `numpy.polyfit(n, t_emit_s, 1)`. |

## Pipeline upstream of this CSV

1. JPL Horizons emit-time / state-vector fetches for Earth (399), Jupiter (599) / Saturn (699), and the moon (501–504, 605–606). Heliocentric ecliptic-J2000 frame, geometric.
2. Eclipse detection from Sun–Parent–Satellite geometry only (Earth is not used in the detection step). Umbra-cone test on perpendicular distance from the shadow axis at the satellite depth.
3. Brentq root refinement on the signed shadow function within the hourly bracket to get sub-second emit-time precision.
4. Linear period fit on event index → `resid_s`.

## What this CSV does NOT include

- Polynomial detrend (the next step in the pipeline that produces the detrended residual used for slope-to-c, Lomb-Scargle, and the two-component fit). Anyone replicating the pipeline can apply their own detrend choice.
- The detrended Earth-Sat range `R_detr` used in the slope fit.
- The slope-to-c step itself.

The reason: this is the minimum-reduction artefact. The choice of detrend is the most-questioned analytic step, so leaving the data at the residual-after-linear-period stage lets a downstream analyst apply their own choice and compare.

## To reproduce the project's headline numbers from these CSVs

```python
import pandas as pd
import numpy as np

C_TRUE = 299_792.458   # km/s
df = pd.read_csv('Jupiter_Io_3yr.csv')
t  = df['t_emit_JD'].values
r  = df['resid_s'].values        # already linear-period-subtracted
Rk = df['R_km'].values
td = t - t[0]                    # days since first event

# Order-2 polynomial detrend on both resid and R
resid_detr = r  - np.polyval(np.polyfit(td, r,  2), td)
R_detr     = Rk - np.polyval(np.polyfit(td, Rk, 2), td)

# Slope fit
b, _ = np.polyfit(R_detr, resid_detr, 1)
c_implied = 1.0 / (1.0/C_TRUE + b)
print(f'Io c_implied = {c_implied:+,.0f} km/s')
# Expected: +460,005 km/s (matches release PDF v2 Section 1.1)
```

## Provenance and license

JPL Horizons data is in the public domain. The derivation pipeline (eclipse detection, linear-period subtraction) is documented in Appendix A.2-A.3 of the Earth-Anchored Signals release PDF v2 in this repository. CSV format and column choices are by SpaceAudits / Aether Cosmology Research Group, 2026; reuse is unrestricted.

## Companion materials

- **Release PDF v2:** `../Earth_Anchored_Signals_v2.pdf`
- **Round 2 Objections refutation:** `../Round2_Objections_Refutation.pdf`
- **Code repository:** [github.com/AlanSpaceAudits/romer_c](https://github.com/AlanSpaceAudits/romer_c)
- **Vault notes:** [publish.obsidian.md/spaceaudits/Null_Hypothesis/Earth_Anchored_Signals/00_Index](https://publish.obsidian.md/spaceaudits/Null_Hypothesis/Earth_Anchored_Signals/00_Index)
