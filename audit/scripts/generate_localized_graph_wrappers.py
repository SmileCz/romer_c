#!/usr/bin/env python3
"""Generate per-language SVG wrappers for every graph shown on the HTML page.

The original repository plots are raster PNGs with baked-in labels. This script
creates separate EN and CS image files for each displayed plot. Each SVG embeds
the original plot and adds a language-specific title plus the repository-vs-
correct interpretation directly inside the image.
"""

from __future__ import annotations

from pathlib import Path
import base64
import csv
import html
import mimetypes


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "html" / "assets" / "graphs"
AU_KM = 149_597_870.7
C_TRUE = 299_792.458


GRAPHS = [
    {
        "id": "plot_1_light_travel_signal",
        "file": "plot_1_light_travel_signal.png",
        "en_title": "Light-travel signal: assumed R/C_TRUE",
        "cs_title": "Světelná doba: předpoklad R/C_TRUE",
        "en_repo": "Repository: displays the expected 17-minute light-time swing.",
        "cs_repo": "Repozitář: zobrazuje očekávaný 17minutový výkyv světelné doby.",
        "en_correct": "Correct: assumption check, not an extracted measurement.",
        "cs_correct": "Správně: kontrola předpokladu, ne extrahované měření.",
    },
    {
        "id": "plot_2_chi2_landscape",
        "file": "plot_2_chi2_landscape.png",
        "en_title": "Chi-square landscape: model-dependent minimum",
        "cs_title": "Chi-square krajina: minimum závislé na modelu",
        "en_repo": "Repository: reads the minimum as rejection of CODATA.",
        "cs_repo": "Repozitář: čte minimum jako odmítnutí CODATA.",
        "en_correct": "Correct: validate residual construction before fitting c.",
        "cs_correct": "Správně: nejdřív ověřit konstrukci reziduí před fitem c.",
    },
    {
        "id": "plot_5_dt_vs_dR",
        "file": "plot_5_dt_vs_dR.png",
        "en_title": "dt versus dR: slope needs independent observed times",
        "cs_title": "dt proti dR: směrnice vyžaduje nezávislé pozorované časy",
        "en_repo": "Repository: treats the slope as the fundamental measurement.",
        "cs_repo": "Repozitář: bere směrnici jako základní měření.",
        "en_correct": "Correct: slope is meaningful only for observed arrival residuals.",
        "cs_correct": "Správně: směrnice má význam jen pro rezidua časů příchodu.",
    },
    {
        "id": "plot_6_assumed_vs_measured",
        "file": "plot_6_assumed_vs_measured.png",
        "en_title": "Assumed versus residual: mismatch is not automatically physics",
        "cs_title": "Předpoklad proti reziduu: nesoulad není automaticky fyzika",
        "en_repo": "Repository: interprets mismatch as physical disagreement.",
        "cs_repo": "Repozitář: interpretuje nesoulad jako fyzikální rozpor.",
        "en_correct": "Correct: likely unmodelled timing or orbital terms.",
        "cs_correct": "Správně: pravděpodobně nemodelované časové nebo orbitální členy.",
    },
    {
        "id": "plot_7_kepler_vs_jpl",
        "file": "plot_7_kepler_vs_jpl.png",
        "en_title": "Kepler versus JPL: orbital model diagnostic",
        "cs_title": "Kepler proti JPL: diagnostika orbitálního modelu",
        "en_repo": "Repository: frames differences as real-data anomaly.",
        "cs_repo": "Repozitář: rámuje rozdíly jako anomálii reálných dat.",
        "en_correct": "Correct: improve the forward orbital model before estimating c.",
        "cs_correct": "Správně: zlepšit orbitální forward model před odhadem c.",
    },
    {
        "id": "diag_1_io_resid_vs_R",
        "file": "diag_1_io_resid_vs_R.png",
        "en_title": "Io residual versus range: correlation diagnostic",
        "cs_title": "Reziduum Io proti vzdálenosti: korelační diagnostika",
        "en_repo": "Repository: treats residual-range structure as signal.",
        "cs_repo": "Repozitář: bere strukturu reziduum-vzdálenost jako signál.",
        "en_correct": "Correct: model diagnostic until residual source is valid.",
        "cs_correct": "Správně: diagnostika modelu, dokud zdroj reziduí není platný.",
    },
    {
        "id": "diag_2_fft_spectrum",
        "file": "diag_2_fft_spectrum.png",
        "en_title": "FFT spectrum: unmodelled periodic structure",
        "cs_title": "FFT spektrum: nemodelovaná periodická struktura",
        "en_repo": "Repository: searches for Earth-anchored periodicity.",
        "cs_repo": "Repozitář: hledá periodicitu ukotvenou k Zemi.",
        "en_correct": "Correct: add missing periodic terms before assigning cause.",
        "cs_correct": "Správně: doplnit periodické členy před určením příčiny.",
    },
    {
        "id": "sync_J_c_per_moon",
        "file": "sync_J_c_per_moon.png",
        "en_title": "Implied c per moon: universality failure test",
        "cs_title": "Implikované c podle měsíce: test univerzality",
        "en_repo": "Repository: reports per-moon implied speeds.",
        "cs_repo": "Repozitář: reportuje implikované rychlosti po měsících.",
        "en_correct": "Correct: disagreement between moons is an extraction failure test.",
        "cs_correct": "Správně: nesoulad mezi měsíci je test selhání extrakce.",
    },
    {
        "id": "sync_L_c_per_moon_3systems",
        "file": "sync_L_c_per_moon_3systems.png",
        "en_title": "Implied c across systems: model contamination",
        "cs_title": "Implikované c napříč systémy: kontaminace modelem",
        "en_repo": "Repository: extends the same extraction to multiple systems.",
        "cs_repo": "Repozitář: rozšiřuje stejnou extrakci na více systémů.",
        "en_correct": "Correct: require one common c plus system-specific nuisance terms.",
        "cs_correct": "Správně: vyžadovat jedno společné c a systémové nuisance členy.",
    },
]


def linreg(x: list[float], y: list[float]) -> tuple[float, float]:
    xm = sum(x) / len(x)
    ym = sum(y) / len(y)
    cov = sum((a - xm) * (b - ym) for a, b in zip(x, y))
    var = sum((a - xm) ** 2 for a in x)
    slope = cov / var
    return slope, ym - slope * xm


def residual_slope(rows: list[dict[str, str]], time_column: str) -> float:
    n = [float(i) for i in range(len(rows))]
    times_s = [float(row[time_column]) * 86400.0 for row in rows]
    ranges = [float(row["earth_io_range_AU"]) * AU_KM for row in rows]
    period_s, t0_s = linreg(n, times_s)
    residuals = [t - (t0_s + period_s * idx) for idx, t in zip(n, times_s)]
    slope, _ = linreg(ranges, residuals)
    return slope


def compute_metrics() -> dict[str, float]:
    with (ROOT / "data" / "romer_immersions.csv").open(newline="") as handle:
        rows = list(csv.DictReader(handle))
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
        "emit_direct_c": 1.0 / emit_slope,
        "emit_repo_c": 1.0 / (1.0 / C_TRUE + emit_slope),
        "obs_direct_c": 1.0 / obs_slope,
        "obs_repo_c": 1.0 / (1.0 / C_TRUE + obs_slope),
    }


def fmt_slope(value: float) -> str:
    return f"{value:.12e}"


def fmt_c(value: float) -> str:
    return f"{value:,.0f} km/s"


def esc(value: str) -> str:
    return html.escape(value, quote=True)


def make_svg(graph: dict[str, str], lang: str, metrics: dict[str, float]) -> str:
    title = graph[f"{lang}_title"]
    repo = graph[f"{lang}_repo"]
    correct = graph[f"{lang}_correct"]
    image_path = ROOT / "figures" / graph["file"]
    mime = mimetypes.guess_type(image_path.name)[0] or "image/png"
    encoded = base64.b64encode(image_path.read_bytes()).decode("ascii")
    image_href = f"data:{mime};base64,{encoded}"
    label_repo = "Repository" if lang == "en" else "Repozitář"
    label_correct = "Correct" if lang == "en" else "Správně"
    values_title = "Corrected calculation values" if lang == "en" else "Opravené výpočetní hodnoty"
    constructed = "Constructed CSV check" if lang == "en" else "Kontrola konstrukce CSV"
    direct_emit = "Direct c from emission residual slope" if lang == "en" else "Přímé c ze směrnice emisních reziduí"
    repo_emit = "Repository formula on same slope" if lang == "en" else "Vzorec repozitáře na stejné směrnici"
    direct_obs = "Direct c from constructed observed residual slope" if lang == "en" else "Přímé c ze směrnice konstruovaných pozorovaných reziduí"
    repo_obs = "Repository formula on constructed observed slope" if lang == "en" else "Vzorec repozitáře na konstruované pozorované směrnici"
    not_measurement = "Diagnostic only: valid c needs independent observed arrival times." if lang == "en" else "Pouze diagnostika: platné c vyžaduje nezávislé pozorované časy příchodu."
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1500" height="1240" viewBox="0 0 1500 1240" role="img" aria-label="{esc(title)}">
  <defs>
    <style>
      text{{font-family:Inter,Segoe UI,Arial,sans-serif;fill:#111827}}
      .title{{font-size:40px;font-weight:850}}
      .label{{font-size:22px;font-weight:850;fill:#ffffff}}
      .body{{font-size:24px;fill:#374151}}
      .metricTitle{{font-size:30px;font-weight:850;fill:#111827}}
      .metricLabel{{font-size:22px;fill:#4b5563}}
      .metricValue{{font-size:24px;font-weight:850;fill:#111827}}
      .note{{font-size:23px;font-weight:850;fill:#b42318}}
    </style>
  </defs>
  <rect width="1500" height="1240" fill="#ffffff"/>
  <rect x="32" y="30" width="1436" height="92" rx="18" fill="#eef4ff" stroke="#d9e0ea" stroke-width="2"/>
  <text x="64" y="88" class="title">{esc(title)}</text>
  <rect x="32" y="145" width="1436" height="560" rx="14" fill="#ffffff" stroke="#d9e0ea" stroke-width="2"/>
  <image href="{image_href}" x="56" y="165" width="1388" height="520" preserveAspectRatio="xMidYMid meet"/>
  <rect x="32" y="730" width="220" height="54" rx="10" fill="#155eef"/>
  <text x="58" y="765" class="label">{esc(label_repo)}</text>
  <text x="280" y="766" class="body">{esc(repo)}</text>
  <rect x="32" y="806" width="220" height="54" rx="10" fill="#0f766e"/>
  <text x="58" y="841" class="label">{esc(label_correct)}</text>
  <text x="280" y="842" class="body">{esc(correct)}</text>
  <rect x="32" y="892" width="1436" height="300" rx="14" fill="#f8fafc" stroke="#d9e0ea" stroke-width="2"/>
  <text x="64" y="942" class="metricTitle">{esc(values_title)}</text>
  <text x="64" y="990" class="metricLabel">{esc(constructed)}</text>
  <text x="620" y="990" class="metricValue">max error = {metrics["max_construct_err"]:.1f} s</text>
  <text x="980" y="990" class="metricValue">slope = {fmt_slope(metrics["light_slope"])}</text>
  <text x="64" y="1036" class="metricLabel">{esc(direct_emit)}</text>
  <text x="620" y="1036" class="metricValue">{esc(fmt_c(metrics["emit_direct_c"]))}</text>
  <text x="980" y="1036" class="metricLabel">{esc(repo_emit)}: {esc(fmt_c(metrics["emit_repo_c"]))}</text>
  <text x="64" y="1082" class="metricLabel">{esc(direct_obs)}</text>
  <text x="620" y="1082" class="metricValue">{esc(fmt_c(metrics["obs_direct_c"]))}</text>
  <text x="980" y="1082" class="metricLabel">{esc(repo_obs)}: {esc(fmt_c(metrics["obs_repo_c"]))}</text>
  <text x="64" y="1140" class="note">{esc(not_measurement)}</text>
</svg>
'''


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    metrics = compute_metrics()
    for graph in GRAPHS:
        for lang in ("en", "cs"):
            path = OUT / f"{graph['id']}-{lang}.svg"
            path.write_text(make_svg(graph, lang, metrics), encoding="utf-8")
            print(f"Wrote {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
