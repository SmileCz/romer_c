#!/usr/bin/env python3
"""Reference implementation of the corrected Rømer formulas.

This is not a claim that the repository CSV contains independent observations.
It provides the correct formulas and a minimal fitting scaffold:

1. Distinguish emission time from observed arrival time.
2. Treat c as a free parameter.
3. Use c = 1 / slope only when the slope is truly dt/dR from independent
   observed timing residuals.

The script uses only the standard library. It can therefore run in this cloned
repository even without numpy/scipy/astroquery installed.
"""

from __future__ import annotations

import csv
import math
import argparse
from pathlib import Path


AU_KM = 149_597_870.7
C_TRUE = 299_792.458
ROOT = Path(__file__).resolve().parents[2]

MESSAGES = {
    "en": {
        "title": "Repository CSV construction check",
        "max_err": "max |event_jd_obs - event_jd_emit - light_travel_s|",
        "slope": "slope(light_travel_s, R_km)",
        "inv": "1 / C_TRUE",
        "interpretation": "Interpretation:",
        "line1": "event_jd_obs is constructed from event_jd_emit + R/C_TRUE.",
        "line2": "It is not independent observed timing data, so it must not be used",
        "line3": "as proof that the pipeline measured c.",
        "formula": "Correct direct formula when slope = dt/dR: c = 1 / slope",
    },
    "cs": {
        "title": "Kontrola konstrukce CSV v repozitáři",
        "max_err": "max |event_jd_obs - event_jd_emit - light_travel_s|",
        "slope": "směrnice(light_travel_s, R_km)",
        "inv": "1 / C_TRUE",
        "interpretation": "Interpretace:",
        "line1": "event_jd_obs je zkonstruováno jako event_jd_emit + R/C_TRUE.",
        "line2": "Nejde o nezávislá pozorovaná časová data, takže se nesmí použít",
        "line3": "jako důkaz, že pipeline změřila c.",
        "formula": "Správný přímý vzorec pro směrnici = dt/dR: c = 1 / směrnice",
    },
}


def light_time_seconds(range_km: float, c_km_s: float) -> float:
    """Forward model light-time term R/c."""
    return range_km / c_km_s


def observed_time_jd(t_emit_jd: float, range_km: float, c_km_s: float) -> float:
    """Convert an emission time into an Earth arrival time."""
    return t_emit_jd + light_time_seconds(range_km, c_km_s) / 86400.0


def c_from_direct_slope(slope_s_per_km: float) -> float:
    """Correct direct conversion when slope = dt/dR = 1/c."""
    if slope_s_per_km == 0:
        raise ValueError("Cannot infer c from a zero slope")
    return 1.0 / slope_s_per_km


def c_from_residual_slope_against_reference(slope_s_per_km: float, reference_c_km_s: float = C_TRUE) -> float:
    """Conversion only for slope = 1/c_measured - 1/reference_c.

    This is the formula used in the repository. It is only correct if the input
    slope has that residual-against-reference definition.
    """
    denom = 1.0 / reference_c_km_s + slope_s_per_km
    if denom == 0:
        raise ValueError("Residual slope implies infinite propagation speed")
    return 1.0 / denom


def linreg(x: list[float], y: list[float]) -> tuple[float, float]:
    xm = sum(x) / len(x)
    ym = sum(y) / len(y)
    cov = sum((a - xm) * (b - ym) for a, b in zip(x, y))
    var = sum((a - xm) ** 2 for a in x)
    slope = cov / var
    intercept = ym - slope * xm
    return slope, intercept


def fit_period_and_residuals(times_jd: list[float]) -> tuple[float, float, list[float]]:
    """Fit t = T0 + P*n and return residuals in seconds."""
    n = [float(i) for i in range(len(times_jd))]
    times_s = [t * 86400.0 for t in times_jd]
    period_s, t0_s = linreg(n, times_s)
    residuals_s = [t - (t0_s + period_s * i) for i, t in zip(n, times_s)]
    return period_s, t0_s / 86400.0, residuals_s


def estimate_c_from_independent_observed_times(observed_jd: list[float], range_km: list[float]) -> float:
    """Minimal direct-slope estimator.

    This function is valid only if observed_jd are independent observed arrival
    times. Do not pass times that were created as t_emit + R/C_TRUE.
    """
    _, _, residuals_s = fit_period_and_residuals(observed_jd)
    slope, _ = linreg(range_km, residuals_s)
    return c_from_direct_slope(slope)


def demo_with_repository_csv(lang: str = "en") -> None:
    """Show why the repository CSV should be treated as constructed data."""
    msg = MESSAGES[lang]
    path = ROOT / "data" / "romer_immersions.csv"
    with path.open(newline="") as handle:
        rows = list(csv.DictReader(handle))

    ranges = [float(row["earth_io_range_AU"]) * AU_KM for row in rows]
    light_s = [float(row["light_travel_s"]) for row in rows]
    emit = [float(row["event_jd_emit"]) for row in rows]
    obs = [float(row["event_jd_obs"]) for row in rows]

    max_err = max(abs((o - e) * 86400.0 - lt) for o, e, lt in zip(obs, emit, light_s))
    light_slope, _ = linreg(ranges, light_s)

    print(msg["title"])
    print(f"  {msg['max_err']} = {max_err:.6g} s")
    print(f"  {msg['slope']} = {light_slope:.12e} s/km")
    print(f"  {msg['inv']} = {1.0 / C_TRUE:.12e} s/km")
    print()
    print(msg["interpretation"])
    print(f"  {msg['line1']}")
    print(f"  {msg['line2']}")
    print(f"  {msg['line3']}")
    print()
    print(msg["formula"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--lang", choices=["en", "cs"], default="en")
    args = parser.parse_args()
    demo_with_repository_csv(args.lang)
