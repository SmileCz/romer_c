# Romer SoL Investigation — Notebooks

Three Jupyter notebooks walking through the Romer-method speed-of-light extraction and the Earth-anchored 2-component fit on JPL Horizons eclipse data for six moons of Jupiter and Saturn.

Read on GitHub: each `.ipynb` renders inline with all plots and outputs already baked in.

| Notebook | Topic |
|---|---|
| `00_Setup_and_data.ipynb` | Constants, ephemeris source, eclipse-detection geometry, master data table preview |
| `01_SoL_c_extraction.ipynb` | Romer's question — extract c per moon (constant-period fit, detrending, slope fit) |
| `02_EarthAnchor_2component.ipynb` | 2-component sin/cos fit at P_yr + P_syn; cross-moon coordinate convergence |

## Run them

Locally:

```bash
pip install -r ../requirements.txt
jupyter lab
```

Then open the three notebooks from the file panel.

The notebooks load `../multi_galilean_results.pkl` and `../multi_planet_results.pkl` (committed in this repo). Every code cell recomputes from those pickles via standard NumPy / SciPy / Astropy — no Horizons re-fetch needed.

## Run on Binder

Click the badge below to launch a temporary cloud kernel and run any cell live, no install required. First launch takes ~1–2 minutes while Binder builds the environment from `requirements.txt`.

[![Binder](https://mybinder.org/badge_logo.svg)](https://mybinder.org/v2/gh/AlanSpaceAudits/romer_c/master?urlpath=lab/tree/notebooks)

## Regenerate

The notebooks are generated programmatically from `../build_notebooks.py`. Edit there and re-run:

```bash
cd ..
python3 build_notebooks.py
cd notebooks
jupyter nbconvert --to notebook --execute --inplace *.ipynb
```
