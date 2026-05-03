# Rømer c determination — attempts log

Goal: replicate Ole Rømer's 1676 measurement of the speed of light from Io eclipse timing, using JPL Horizons ephemeris data instead of telescope observations. Output a spreadsheet of eclipse times, Earth–Io distances, residuals, and a fitted c.

Setup (constant across all attempts):
- Pull heliocentric ecliptic-J2000 vectors for Earth (399), Jupiter (599), Io (501) from JPL Horizons at 1-hour resolution. Geometric vectors (no light-time aberration).
- Detect Io entering Jupiter's umbra geometrically (Io behind Jupiter from Sun, perpendicular distance from shadow axis < umbra cone radius at that depth).
- Refine ingress/egress via brentq on the signed-shadow function (interpolated positions).
- For each event, solve light-time equation iteratively: `t_obs - t_emit = |r_Earth(t_obs) - r_Io(t_emit)| / c` to get the Earth-observation time.
- Fit slope of (observed − model) seconds vs Earth–Io range km. Slope = 1/c.

CODATA c = 299,792.458 km/s. Expected light-travel signal across Earth-Jupiter range swing (~2 AU ≈ 3 × 10⁸ km): ~1033 s peak-to-peak.

---

## Attempt 1 — fit period from 10 near-opposition immersions
- Window: 2024-09-01 → 2025-09-01 (12 months).
- Period fit: `polyfit(n, t_obs, 1)` on the 10 immersions with smallest Earth–Io range.
- Extrapolate T0 + P·n over all 206 immersions; residual = obs − predicted.
- **Result**: c = 496,037 km/s, error +65.5%. Period fit = 42.477 h.
- **Why off**: even "near opposition" the events span weeks, so the linear period fit absorbs part of the curving light-travel signal. Period biased high → residuals systematically grow over the year, biasing the slope vs distance.

## Attempt 2 — joint least-squares `t = T0 + P·n + k·R`
- Same window. Three-column design matrix `[1, n, R]`. Solve for k = 1/c directly alongside T0 and P.
- **Result**: c = 475,772 km/s, error +58.7%. Slope = 2.10 × 10⁻⁶ s/km.
- **Why off**: design matrix conditioning. Over a 12-month asymmetric window (opposition at month 3, conjunction at month 9), R(n) has a near-linear trend that's partly degenerate with `n`. Part of the light-travel signal leaks into apparent P.

## Attempt 3 — known Io sidereal period (1.769137786 d, Laplace value)
- Same window. Pin T0 from the immersion closest to opposition. Predicted = T0 + P_sidereal·n.
- **Result**: c = 32,802 km/s, error −89%. Slope wildly too large.
- **Why wrong**: used **sidereal** period (Io vs fixed stars) when eclipses recur at the **synodic** period (Io vs Sun–Jupiter line). Sun–Jupiter line itself rotates at Jupiter's orbital rate, so synodic period ≈ 1.769713 d, ~50 s longer per cycle than sidereal. Over 200 cycles that's ~10,000 s of accumulated drift, drowning the ~1000 s Rømer signal.

## Attempt 4 — derive synodic period from data: `P = (t[-1] − t[0]) / (n[-1] − n[0])`
- Same 12-month window. Predict instantaneous-light times with this empirical P.
- **Result**: c = 582,277 km/s, error +94%. Slope = 1.72 × 10⁻⁶ s/km. Residual span = 570 s (vs expected 1033 s).
- **Why off**: window of 365 days = 1 Earth year ≠ Jupiter's synodic period (399 days). R[start] = 5.11 AU but R[end] = 5.86 AU. Net trend in R between endpoints contaminates period derivation, attenuating light-travel signal by ~45%.

## Attempt 5 — opposition-to-opposition window (399 days)
- Re-fetch ephemeris over 2024-12-07 → 2026-01-10. R[start] ≈ R[end] (both near 4.1 AU at opposition). Same first-to-last empirical period derivation.
- **Result**: c = 428,226 km/s, error +42.8%. Slope = 2.34 × 10⁻⁶ s/km. Residual span = 720 s.
- **Notes**: improved (smaller error than 1-year window) but R[start] = 4.09, R[end] = 4.23 — endpoints not exactly equal, so still some leakage. Sub-year window slip is unavoidable since eclipses don't fall exactly at oppositions.

## Diagnostic — synthetic-data check of the joint-fit code
- Built `t_synth = T0 + P·n + R/c_true` using the actual R[n] series, fit with `[1, n, R]` basis.
- **Result**: recovered c = 299,791.8 (true 299,792.458). Fit code is correct.
- **Conclusion**: the bias in real-data fits is not a fitter bug — actual `t_obs` series has structure beyond the `T0 + P·n + R/c` model.

## Diagnostic — Io intrinsic perturbation
- Subtract linear period from `t_emit` (jovicentric event time, Earth-independent by construction). Look at residuals `io_resid = t_emit − (T0 + P·n)`.
- 1-year window: io_resid span = 322 s, std = 104 s. Correlation with R: **−0.99**.
- Predicted apparent c bias from this correlation alone: `1/(1/c_true + slope_io_R) = 424,308 km/s`. Matches the joint-fit result of 425,044. So almost the entire bias comes from this io_resid–R correlation.
- **Puzzle**: Earth doesn't enter my heliocentric shadow detection at all, yet `t_emit` carries an annual-period signal anti-correlated with Earth-Jupiter range. Source unknown. Hypotheses ruled out:
  - Heliocentric I−J cancellation precision (re-tested with Io vectors queried directly relative to Jupiter — identical results).
  - Aberration default in `Horizons.vectors` (explicit `aberrations='geometric'` gives identical numbers).
  - Hourly interpolation precision (refining one event with 1-min samples agrees with hourly result to ~8 s).
  - Sidereal-vs-synodic confusion (already corrected).
- Remaining hypotheses (not yet pinned down):
  - Real Laplace-resonance perturbation in Io's mean motion that happens to phase-lock with Earth's orbit over our 3-year window.
  - Jupiter's eccentricity (0.0489) modulating umbra cone geometry — analytically too small (~0.04% of umbra radius) to explain 300 s.
  - Time-scale leak (TDB vs UTC) — also too small (~1.7 ms annual).

## Attempt 6 — extend baseline to 3 years (2023-01-01 → 2026-01-01), joint fit
- 619 immersions across ~2.7 Jupiter-Earth synodic cycles. Joint `[1, n, R]` fit.
- **Result**: c = 544,736 km/s, error +81.7%. Period = 1.769906 d. io_resid span 952 s, FFT peak at 365.2-day period.
- **Why off**: the io_resid signal persists at ~1000 s and remains anti-correlated with R. Longer baseline didn't decouple them because io_resid has annual period, same fundamental frequency as the Earth-Jupiter signal.

## Attempt 7 — segregate immersions, emersions, midpoints
- 3-year baseline, joint fit each separately.
- **Result**: immersions c = 544,736; emersions c = 491,422; midpoints c = 516,696. All similar — bias is not a geometric ingress-vs-egress issue.

## Attempt 8 — period from opposition-to-opposition spacing (3-year data)
- Find local minima of R, use spacing between extreme oppositions to derive P.
- **Result**: P = 1.769917 d (matches joint-fit value ~1.769906 d). c = 538,139, error +79.5%. Same bias.

---

## Internal-consistency tests

**Test A** — `t_obs - t_emit = R/c` by construction (iteration in `observed_time`). Max abs deviation 0.084 ms across 206 events. This is a property of my code, not of the data.

**Test B** — for every consecutive interval, compute `interval[i] - dR[i]/c` and look at the std.
- c = 299,792 (CODATA): std = 8.10 s
- c = 463,000 (chi² min): std = 7.39 s
- c = 150,000: std = 14.71 s
- c → ∞ (no R/c term): std = 9.58 s

I originally framed Test B as "data IS consistent with c=CODATA to 8 s." That was circular — plugging in c=CODATA and observing small residuals doesn't establish c=CODATA when other c values give smaller residuals. With Δχ² ≈ 41 between the two over 205 points, c=CODATA is statistically rejected at ~6σ in favor of c≈463,000 by this dataset.

**Test C — Franco's suggestion (YouTube comment, francoligabue9727)**

> "Have you tried making the same measurement after a 3-months delay (say spring-fall instead of winter-summer)? In principle the distance to jupiter should be the almost same and you should get a zero measurement, giving you some insight about the systematic error."

This is a clean diagnostic: at two epochs with R approximately equal but at opposite phases of Earth's orbit (one approaching, one receding), light-travel difference cancels and the Rømer prediction reduces to zero. Any non-zero result is pure systematic.

Implementation: `romer_method.py` runs the procedure for two pairs:
- 3 months pre-opposition (Sep 14 2024) → opposition (Dec 15 2024): R went 4.88 → 4.11 AU (not equal — Earth swings faster than Jupiter, so 3-month-symmetric points around opposition don't have equal R)
- Opposition (Dec 15 2024) → 3 months post-opposition (Mar 15 2025): R went 4.11 → 5.26 AU (also not equal)

Closest actually-equal-R pair in the data (`equal_R_test.py`, ≥30 cycles apart, |ΔR| < 100,000 km): events n=14 and n=93, R = 4.7335 vs 4.7333 AU (ΔR = −32,723 km), 79 cycles apart. Light-travel difference: −0.11 s (negligible). Implied period from this pair: 152,918.08 s.

So Franco's "zero measurement" insight: the data has very few near-equal-R pairs because Earth-Jupiter geometry over a single year is dominated by Earth's faster motion, not symmetric reflections around opposition. Across a Jupiter synodic cycle (~399 days) there would be more, but in our 365-day window only one pair clears the equal-R threshold.

For that one pair, the implied period (152918 s) does NOT match the chi²-minimum period (152917.4 s) or the period that would yield c=CODATA in Test B (152916.8 s). The three values disagree by 1–2 seconds. With a noise floor of ~8 s, this is below the noise floor — but it's also exactly the kind of small inconsistency that, propagated over 200 cycles, biases the c extraction by 50%.

**Tautology vs measurement**: the 17.22-min light-travel "signal" reported in `light_travel_min` is not a measurement of c. It is `R/c` computed with c = CODATA inserted by the pipeline. Plotting it back gives the curve you must see if you assume CODATA c is correct. The actual c-extraction is the slope of (interval residual) vs (ΔR per cycle), which gives c = 463,000 km/s. Plot 6 shows the contrast: cumulative R/c drift computed at CODATA = 1033 s, but cumulative residual of the actual eclipse-interval data = 681 s. The data delivers ~66% of the drift the model predicts.

**Honest conclusion**: this dataset, analyzed by my pipeline, prefers c ≈ 463,000 km/s with 1σ range roughly 410k–520k. The CODATA value lies outside that range.

I cannot distinguish these from this dataset alone. Rømer himself sidestepped this by using Cassini's period averaged over decades, but using that here is circular for the purpose of testing whether the heliocentric data alone determines c.

## Why the joint fits gave wrong c

`scan_c.py` shows the chi² landscape: minimum residual std at c = 463,000 km/s (std=7.39 s) vs c=CODATA (std=8.10 s). The fit "prefers" c=463k by only 0.7 s of std improvement, but with 205 data points that's statistically significant (~20% variance reduction). 

The 7-10 s noise floor in eclipse intervals is correlated with R at low level (~−0.1 corr at all c values tested). This is small but enough to bias the joint fit by ~50% in c when the signal you're trying to extract is also correlated with R.

This is exactly the systematic Rømer himself fought, and exactly why his actual procedure used Cassini's pre-calibrated period (averaged over decades of observations) rather than fitting period and c jointly. With period externally constrained, c falls out cleanly from the cumulative drift. Without that constraint, period and c are degenerate over a single year of data.

## Romer-method reproduction (`romer_method.py`)

Reproducing the YouTube/Romer approach (4-eclipse periods at two epochs, predict, measure cumulative delay):

| Test | Epoch A → B | ΔR (AU) | Δdelay (s) | c (km/s) | Error |
|------|-------------|---------|------------|----------|-------|
| 6-month spring/fall | Sep 2024 → Mar 2025 | +0.38 | +880 | 64,105 | -79% |
| Opposition → Conjunction | Dec 2024 → Jun 2025 | +2.07 | +548 | 564,172 | +88% |
| 3-mo pre-opposition | Sep → Dec 2024 | -0.77 | +132 | -866,614 | -389% |
| 3-mo post-opposition | Dec 2024 → Mar 2025 | +1.14 | +298 | 572,988 | +91% |

Wildly different answers. Reason: 4-eclipse period fits have noise of ~1-2 s/cycle, which propagates to >100 s prediction uncertainty over 50-100 cycles. The actual Rømer signal is also of order minutes. SNR ≈ 1, hence lottery-like c estimates.

The YouTube author got c=227,000 km/s (76% of true) from his particular Stellarium-derived dataset — that's within the noise envelope of this method, not a precise measurement.
