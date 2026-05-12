#!/usr/bin/env python3
"""Generate bilingual calculation-comparison SVGs for the HTML audit.

This script intentionally uses only the Python standard library so it can run
even when the repository's scientific dependencies are not installed.
It reads the repository's generated CSV and reproduces the key numerical checks
used in the audit:

- event_jd_obs - event_jd_emit is exactly the stored light_travel_s column.
- light_travel_s versus range has slope equal to 1 / C_TRUE.
- direct slope conversion and the repository conversion produce different
  meanings for the same diagnostic slope.
"""

from __future__ import annotations

import argparse
import csv
import html
import math
from pathlib import Path


AU_KM = 149_597_870.7
C_TRUE = 299_792.458
ROOT = Path(__file__).resolve().parents[2]
CSV_PATH = ROOT / "data" / "romer_immersions.csv"
OUT_DIR = ROOT / "html" / "assets"


TEXT = {
    "en": {
        "title": "Repository calculation versus corrected formula",
        "repo": "Repository diagnostic",
        "correct": "Correct interpretation",
        "csv": "CSV construction check",
        "obs_emit": "max |obs - emit - light_travel_s|",
        "lt_slope": "slope(light_travel_s, R)",
        "inv_c": "1 / C_TRUE",
        "emit": "Emission-time residual slope",
        "obs": "Constructed observed-time residual slope",
        "direct": "direct c = 1 / slope",
        "repo_formula": "repo c = 1 / (1/C_TRUE + slope)",
        "meaning_emit": "Emission-time residuals do not contain Earth light-time.",
        "meaning_obs": "Constructed observed times already contain R/C_TRUE.",
        "valid": "A valid measurement must fit independent observed arrival times with c free.",
        "not_measurement": "This is a diagnostic result, not a speed-of-light measurement.",
    },
    "cs": {
        "title": "Výpočet v repozitáři proti opravenému vzorci",
        "repo": "Diagnostika repozitáře",
        "correct": "Správná interpretace",
        "csv": "Kontrola konstrukce CSV",
        "obs_emit": "max |obs - emit - light_travel_s|",
        "lt_slope": "směrnice(light_travel_s, R)",
        "inv_c": "1 / C_TRUE",
        "emit": "Směrnice reziduí emisních časů",
        "obs": "Směrnice reziduí konstruovaných pozorovaných časů",
        "direct": "přímé c = 1 / směrnice",
        "repo_formula": "repo c = 1 / (1/C_TRUE + směrnice)",
        "meaning_emit": "Rezidua emisních časů neobsahují světelnou dobu k Zemi.",
        "meaning_obs": "Konstruované pozorované časy už obsahují R/C_TRUE.",
        "valid": "Platné měření musí fitovat nezávislé pozorované časy s volným c.",
        "not_measurement": "Toto je diagnostický výsledek, ne měření rychlosti světla.",
    },
}


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle))


def linreg(x: list[float], y: list[float]) -> tuple[float, float]:
    xm = sum(x) / len(x)
    ym = sum(y) / len(y)
    cov = sum((a - xm) * (b - ym) for a, b in zip(x, y))
    var = sum((a - xm) ** 2 for a in x)
    slope = cov / var
    intercept = ym - slope * xm
    return slope, intercept


def residual_slope(rows: list[dict[str, str]], time_column: str) -> float:
    n = [float(i) for i in range(len(rows))]
    t_s = [float(row[time_column]) * 86400.0 for row in rows]
    ranges = [float(row["earth_io_range_AU"]) * AU_KM for row in rows]
    period_s, t0_s = linreg(n, t_s)
    residuals = [t - (t0_s + period_s * idx) for idx, t in zip(n, t_s)]
    slope, _ = linreg(ranges, residuals)
    return slope


def compute_metrics(rows: list[dict[str, str]]) -> dict[str, float]:
    ranges = [float(row["earth_io_range_AU"]) * AU_KM for row in rows]
    light_s = [float(row["light_travel_s"]) for row in rows]
    emit = [float(row["event_jd_emit"]) for row in rows]
    obs = [float(row["event_jd_obs"]) for row in rows]
    max_construct_err = max(abs((o - e) * 86400.0 - lt) for o, e, lt in zip(obs, emit, light_s))
    light_slope, _ = linreg(ranges, light_s)
    emit_slope = residual_slope(rows, "event_jd_emit")
    obs_slope = residual_slope(rows, "event_jd_obs")
    return {
        "max_construct_err": max_construct_err,
        "light_slope": light_slope,
        "inv_c_true": 1.0 / C_TRUE,
        "emit_slope": emit_slope,
        "obs_slope": obs_slope,
        "emit_direct_c": 1.0 / emit_slope,
        "obs_direct_c": 1.0 / obs_slope,
        "emit_repo_c": 1.0 / (1.0 / C_TRUE + emit_slope),
        "obs_repo_c": 1.0 / (1.0 / C_TRUE + obs_slope),
    }


def fmt_float(value: float) -> str:
    if value == 0:
        return "0.0"
    if abs(value) < 0.001:
        return f"{value:.12e}"
    return f"{value:,.3f}"


def fmt_c(value: float) -> str:
    return f"{value:,.0f} km/s"


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def svg_text(x: int, y: int, text: str, cls: str = "s") -> str:
    return f'<text x="{x}" y="{y}" class="{cls}">{esc(text)}</text>'


def make_svg(lang: str, metrics: dict[str, float]) -> str:
    t = TEXT[lang]
    rows = [
        (t["obs_emit"], fmt_float(metrics["max_construct_err"]) + " s"),
        (t["lt_slope"], fmt_float(metrics["light_slope"]) + " s/km"),
        (t["inv_c"], fmt_float(metrics["inv_c_true"]) + " s/km"),
    ]
    repo_rows = [
        (t["emit"], fmt_float(metrics["emit_slope"]) + " s/km", t["direct"], fmt_c(metrics["emit_direct_c"]), t["repo_formula"], fmt_c(metrics["emit_repo_c"])),
        (t["obs"], fmt_float(metrics["obs_slope"]) + " s/km", t["direct"], fmt_c(metrics["obs_direct_c"]), t["repo_formula"], fmt_c(metrics["obs_repo_c"])),
    ]

    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1500" height="860" viewBox="0 0 1500 860" role="img">',
        "<defs><style>",
        "text{font-family:Inter,Segoe UI,Arial,sans-serif;fill:#111827}.h{font-size:38px;font-weight:800}.m{font-size:28px;font-weight:800}.s{font-size:23px;fill:#4b5563}.v{font-size:25px;font-weight:800}.box{fill:#fff;stroke:#cbd5e1;stroke-width:3}.bad{fill:#fff1f2;stroke:#fb7185;stroke-width:3}.good{fill:#ecfdf5;stroke:#34d399;stroke-width:3}.note{font-size:24px;font-weight:800;fill:#be123c}.ok{font-size:24px;font-weight:800;fill:#047857}",
        "</style></defs>",
        '<rect width="1500" height="860" fill="#f8fafc"/>',
        svg_text(70, 72, t["title"], "h"),
        '<rect x="70" y="115" width="1360" height="170" rx="22" class="box"/>',
        svg_text(110, 160, t["csv"], "m"),
    ]
    y = 205
    for label, value in rows:
        out.append(svg_text(110, y, label, "s"))
        out.append(svg_text(720, y, value, "v"))
        y += 38

    out.extend([
        '<rect x="70" y="330" width="650" height="390" rx="22" class="bad"/>',
        svg_text(110, 380, t["repo"], "m"),
        '<rect x="780" y="330" width="650" height="390" rx="22" class="good"/>',
        svg_text(820, 380, t["correct"], "m"),
    ])

    y = 430
    for label, slope, direct_label, direct_value, repo_label, repo_value in repo_rows:
        out.append(svg_text(110, y, label, "v"))
        out.append(svg_text(110, y + 38, slope, "s"))
        out.append(svg_text(110, y + 78, repo_label, "s"))
        out.append(svg_text(110, y + 116, repo_value, "v"))

        out.append(svg_text(820, y, label, "v"))
        out.append(svg_text(820, y + 38, slope, "s"))
        out.append(svg_text(820, y + 78, direct_label, "s"))
        out.append(svg_text(820, y + 116, direct_value, "v"))
        y += 175

    out.extend([
        svg_text(110, 760, t["meaning_emit"], "note"),
        svg_text(110, 795, t["meaning_obs"], "note"),
        svg_text(820, 760, t["valid"], "ok"),
        svg_text(820, 795, t["not_measurement"], "ok"),
        "</svg>",
    ])
    return "\n".join(out)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--lang", choices=["en", "cs", "all"], default="all")
    args = parser.parse_args()

    rows = read_rows(CSV_PATH)
    metrics = compute_metrics(rows)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    langs = ["en", "cs"] if args.lang == "all" else [args.lang]
    for lang in langs:
        output = OUT_DIR / f"calculation-comparison-{lang}.svg"
        output.write_text(make_svg(lang, metrics), encoding="utf-8")
        print(f"Wrote {output.relative_to(ROOT)}")

    print("Key metrics:")
    for key, value in metrics.items():
        print(f"  {key}: {value}")


if __name__ == "__main__":
    main()
