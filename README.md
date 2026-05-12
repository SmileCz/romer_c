# Rømer c from Io eclipses - JPL Horizons reproduction

This repository is now organized by file role instead of leaving generated data,
plots, scripts, reports, and release material mixed in the project root.

## Directory Layout

- `src/` - original Python scripts and notebook builders.
- `data/` - CSV inputs and generated tabular event data.
- `figures/` - generated PNG plots from the analysis.
- `results/` - generated pickle result files.
- `docs/` - original project notes and PDF reports.
- `notebooks/` - Jupyter notebooks.
- `release_2026/` - release deck, paper, figures, and release data.
- `audit/` - SpaceAudits review, corrected formulas, and audit helper scripts.
- `html/` - static bilingual HTML audit page.

Root-level files are intentionally limited to repository metadata and entry
points: `README.md`, `requirements.txt`, and `.gitignore`.

## Original Project Files

- `src/multi_galilean_pipeline.py` - synodic-residual extraction for Galilean moons.
- `src/multi_planet_satellites.py` - generalized extraction across planet/moon systems.
- `src/build_notebook_04.py` - builds the synthetic-vs-real Rømer notebook.
- `src/build_notebook_05.py` - builds the hypothetical aberration/lock-in notebook.
- `data/romer_immersions.csv` - main Io immersion spreadsheet.
- `data/romer_all_events.csv` - all immersion and emersion events.
- `docs/SUMMARY.txt` - original fitted-c summary.
- `docs/ATTEMPTS.md` - original attempt log.

## Figures

Key original figures now live under `figures/`:

![Light-travel signal - computed, not measured](figures/plot_1_light_travel_signal.png)

![chi2 landscape](figures/plot_2_chi2_landscape.png)

![Residuals comparison](figures/plot_3_residuals_comparison.png)

![Rømer extraction across methods](figures/plot_4_romer_results.png)

![Direct dt vs dR regression](figures/plot_5_dt_vs_dR.png)

![Tautology vs measurement](figures/plot_6_assumed_vs_measured.png)

## SpaceAudits Review

The detailed code review is in:

- `audit/SPACEAUDITS_CALCULATION_REVIEW.md`

The static bilingual audit page is:

- `html/index.html`

The corrected-formula reference script is:

```bash
python3 audit/scripts/correct_romer_implementation.py --lang en
python3 audit/scripts/correct_romer_implementation.py --lang cs
```

The bilingual SVG calculation figures are generated with:

```bash
python3 audit/scripts/generate_bilingual_calculation_figures.py --lang all
```

## Running Original Scripts

Install dependencies first:

```bash
python3 -m pip install -r requirements.txt
```

Then run scripts from the repository root, for example:

```bash
python3 src/multi_galilean_pipeline.py
python3 src/multi_planet_satellites.py
```

Some original scripts contain hard-coded paths from the upstream authoring
environment. Treat them as historical scripts unless those paths are updated.
