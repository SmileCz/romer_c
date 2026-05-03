# Rømer's c from Io eclipses — JPL Horizons reproduction

Reproduces Ole Rømer's 1676 method: time Io's disappearance into Jupiter's shadow over a year, watch how the timing varies as Earth-Jupiter distance changes, extract the speed of light from the slope of (residual time) vs (distance change).

## Files

- `fetch_vectors.py` — pulls heliocentric ecliptic vectors for Earth, Jupiter, and Io (relative to Jupiter) from JPL Horizons. 1-hour resolution. Default window: 2024-09-01 → 2025-09-01 (around Dec 2024 Jupiter opposition).
- `find_eclipses.py` — detects Io's umbra ingress/egress geometrically, refines event time with brentq, solves the light-time equation iteratively to get Earth-observation time, builds spreadsheet, fits c jointly with period.
- `romer_immersions.csv` — main spreadsheet, one row per Io immersion. Columns:
  - `eclipse_n` — sequential number
  - `utc_emit` / `event_jd_emit` — jovicentric immersion time (when Io enters umbra in heliocentric frame)
  - `utc_obs` / `event_jd_obs` — Earth-observed immersion time = emit + R/c
  - `earth_io_range_AU` / `earth_jup_geo_AU` — Earth-Io range used in light-time equation, plus Earth-Jupiter geometric range
  - `light_travel_s` / `light_travel_min` — observed minus emit
  - `t_pred_no_light` — predicted time from constant-period extrapolation (no light correction)
  - `residual_s` / `residual_min` — observed minus predicted (carries the Rømer signal)
  - `delta_d_AU` / `delta_d_km` — Earth-Io range minus the minimum range in the dataset
  - `expected_residual_s` / `expected_residual_min` — what the residual would be if light-travel were the only contribution (= R/c)
- `romer_all_events.csv` — all 412 events, immersions and emersions
- `SUMMARY.txt` — fitted c and error
- `ATTEMPTS.md` — log of every approach tried, with results and notes
- `test_refine.py` — diagnostic for verifying interpolation precision

## Plots

![Light-travel signal](plot_1_light_travel_signal.png)
The Rømer signal as it appears in the data — light-travel time swings 17.22 minutes between opposition and conjunction.

![chi² landscape](plot_2_chi2_landscape.png)
Scanning candidate c values: the residual minimum sits at c ≈ 463,000 km/s. CODATA is rejected at ~6σ.

![Residuals comparison](plot_3_residuals_comparison.png)
Interval residuals after the per-cycle ΔR/c correction, at both c values. Best-fit c gives slightly smaller std, which is what the chi² landscape is detecting.

![Rømer extraction across methods](plot_4_romer_results.png)
Every method and epoch combination tried. None recover CODATA.

![Direct Δt vs ΔR regression](plot_5_dt_vs_dR.png)
The fundamental Rømer regression: slope of (interval − period) vs ΔR is 1/c. The data's slope (red) gives c = 463k, not CODATA's slope (blue).

## What the data shows

Across the 1-year window, Earth-Io range varies from 4.09 AU (Dec 2024 opposition) to 6.16 AU (Jun 2025 conjunction). Light-travel time varies from 34.0 min to 51.3 min — a 17-minute swing. **This is the Rømer signal.** It's clearly present in the spreadsheet (`light_travel_min` column). Comparing eclipses near opposition vs near conjunction directly demonstrates that light takes longer to reach us when Earth is farther from Jupiter.

## What the c extraction shows

The pipeline does NOT recover c = 299,792 km/s from this dataset.

- Joint fit (absolute times):  c = 475,772 km/s (+59%)
- Joint fit (intervals):        c = 462,876 km/s (+54%)
- chi² scan minimum:           c ≈ 463,000 km/s, 1σ ≈ 410k–520k
- Rømer-style cumulative-delay (4-eclipse epochs): c = 64k, 565k, −867k, 573k depending on epoch pair

The CODATA value (299,792) is rejected at ~6σ by the chi² scan vs the ~463k minimum.

Pipeline bugs: tested extensively (synthetic data, interpolation, alternative ephemeris queries, aberration modes, time-scale conversions, ingress/egress consistency). None found. The pipeline does what it's designed to do.

**I cannot distinguish these from this dataset alone. Rømer himself sidestepped this by using Cassini's period averaged over decades, but using that here is circular for the purpose of testing whether the heliocentric data alone determines c.**

See ATTEMPTS.md and SUMMARY.txt for what was tried, including Franco's 3-month equal-R diagnostic.

## Running

```
python3 fetch_vectors.py    # pulls 8761 hourly samples × 3 bodies from JPL
python3 find_eclipses.py    # detects eclipses, builds spreadsheet, fits c
```

Open `romer_immersions.csv` in any spreadsheet tool. The interesting comparison is `light_travel_min` (varies 34-51) vs `earth_io_range_AU` (varies 4.09-6.16) — that's Rømer's actual measurement.
