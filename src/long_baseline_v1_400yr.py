"""Long-baseline test, v1 method (matches project's original 3-yr cache pipeline).

Pipeline (same as correct_interval_fetch.py / build_notebook_04.py):
  1. Detect eclipses from JPL emit times.
  2. Fit linear period to emit times. Subtract to get residual_raw.
  3. Order-2 polynomial detrend on residual AND on R_km (global, NOT per-apparition).
  4. Linear slope b of detrended residual vs detrended R.
  5. c_implied = 1 / (1/c_CODATA + b)
     This is algebraically equivalent to c_recovered = 1/b_obs when t_obs is used
     (since t_obs = t_emit + R/c_CODATA shifts the slope by 1/c_CODATA).

Uses the 400-yr Horizons cache: long_baseline_cache_400yr.pkl
Per-body availability windows:
  Galileans: 1625-2025
  Saturn:    1750-2025
"""
import pickle
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import brentq

ROOT     = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / 'data'
RESULTS  = ROOT / 'results'
FIGURES  = ROOT / 'figures'
CACHE    = DATA_DIR / 'long_baseline_cache_400yr.pkl'
OUT      = RESULTS / 'long_baseline_v1_full_results.pkl'
FIG      = FIGURES / 'fig_long_baseline_v1_full.png'

C_TRUE   = 299_792.458
AU_KM    = 149_597_870.7
R_SUN_KM = 695_700.0
R_SUN_AU = R_SUN_KM / AU_KM
R_JUP_KM = 71_492.0
R_SAT_KM = 58_232.0
END_YEAR = 2025

# Per-body earliest: Galileans 1625, Saturn 1750.
# Galilean windows up to 400 yr include 125 yr of pre-1750 JPL backward-
# integration data — i.e. ephemeris values produced by the dynamical model
# (with CODATA c built into its integration) rather than fitted to observation.
EARLIEST = {'Earth': 1625, 'Jupiter': 1625, 'Saturn': 1750,
            'Io': 1625, 'Europa': 1625, 'Ganymede': 1625, 'Callisto': 1625,
            'Rhea': 1750, 'Titan': 1750}

WINDOWS = [10, 20, 30, 50, 75, 100, 150, 200, 275, 300, 400]


def make_interp(jd_grid):
    def interp(arr, t):
        idx = int(np.searchsorted(jd_grid, t) - 1)
        idx = max(0, min(idx, len(jd_grid) - 2))
        f = (t - jd_grid[idx]) / (jd_grid[idx+1] - jd_grid[idx])
        return (1 - f) * arr[idx] + f * arr[idx+1]
    return interp


def detect_eclipses(jd, J_vec, IJ_vec, R_par_AU):
    r_PS_n = np.linalg.norm(-J_vec, axis=1, keepdims=True)
    u_PS = -J_vec / r_PS_n
    along  = np.einsum('ij,ij->i', IJ_vec, u_PS)
    perp   = np.linalg.norm(IJ_vec - along[:, None] * u_PS, axis=1)
    behind = -along
    r_umbra = R_par_AU - behind * (R_SUN_AU - R_par_AU) / r_PS_n[:, 0]
    in_sh = (behind > 0) & (perp < r_umbra)
    ing = np.where(np.diff(in_sh.astype(int)) == 1)[0]
    interp_J  = make_interp(jd); interp_IJ = make_interp(jd)
    def shadow_signed(t):
        Ji  = interp_J(J_vec,  t); IJi = interp_IJ(IJ_vec, t)
        rJS = -Ji; n = np.linalg.norm(rJS); uJS = rJS / n
        al = np.dot(IJi, uJS); pe = np.linalg.norm(IJi - al * uJS); beh = -al
        rum = R_par_AU - beh * (R_SUN_AU - R_par_AU) / n
        return rum - pe if beh > 0 else -1.0
    t_emits = []
    for i in ing:
        try:
            t_emits.append(brentq(shadow_signed, jd[i], jd[i+1]))
        except ValueError:
            pass
    return np.array(t_emits)


def slice_window(H, parent, sat, R_par_km, start_jd, end_jd):
    sat_jd = H[sat]['jd']
    sat_mask = (sat_jd >= start_jd) & (sat_jd <= end_jd)
    if sat_mask.sum() < 100: return None, None
    jd_sat = sat_jd[sat_mask]
    IJ_sat = H[sat]['xyz'][sat_mask]

    par_jd = H[parent]['jd']
    par_mask = (par_jd >= start_jd) & (par_jd <= end_jd)
    jd_par, Jp_par = par_jd[par_mask], H[parent]['xyz'][par_mask]

    e_jd = H['Earth']['jd']
    e_mask = (e_jd >= start_jd) & (e_jd <= end_jd)
    jd_e, E_e = e_jd[e_mask], H['Earth']['xyz'][e_mask]

    interp_par = make_interp(jd_par)
    Jp_on_sat = np.array([interp_par(Jp_par, t) for t in jd_sat])

    R_par_AU = R_par_km / AU_KM
    t_emits = detect_eclipses(jd_sat, Jp_on_sat, IJ_sat, R_par_AU)
    if len(t_emits) < 30: return t_emits, None

    interp_IJ = make_interp(jd_sat)
    interp_Jp = make_interp(jd_par)
    interp_E  = make_interp(jd_e)
    R_km = np.array([
        np.linalg.norm(interp_IJ(IJ_sat, t) + interp_Jp(Jp_par, t) - interp_E(E_e, t)) * AU_KM
        for t in t_emits
    ])
    return t_emits, R_km


def romer_v1(t_emits, R_km):
    """Project's original Romer extraction. Global order-2 polynomial detrend."""
    n_arr  = np.arange(len(t_emits)).astype(float)
    t_emit_s = t_emits * 86400.0
    P_s, T0_s = np.polyfit(n_arr, t_emit_s, 1)
    resid_raw = t_emit_s - (T0_s + P_s * n_arr)
    t_d  = t_emits - t_emits[0]
    resid_detr = resid_raw - np.polyval(np.polyfit(t_d, resid_raw, 2), t_d)
    R_detr     = R_km    - np.polyval(np.polyfit(t_d, R_km,    2), t_d)
    b, _ = np.polyfit(R_detr, resid_detr, 1)
    c_impl = 1.0 / (1.0 / C_TRUE + b)
    corr = float(np.corrcoef(R_detr, resid_detr)[0, 1])
    return dict(
        n=int(len(t_emits)), period_d=P_s/86400.0,
        c_impl=float(c_impl), slope_b=float(b), corr=corr,
        resid_std=float(resid_detr.std()),
    )


def main():
    with open(CACHE, 'rb') as f:
        H = pickle.load(f)
    end_jd = H['Earth']['jd'][-1]

    moons = [
        ('Jupiter', 'Io',       R_JUP_KM),
        ('Jupiter', 'Europa',   R_JUP_KM),
        ('Jupiter', 'Ganymede', R_JUP_KM),
        ('Jupiter', 'Callisto', R_JUP_KM),
        ('Saturn',  'Rhea',     R_SAT_KM),
        ('Saturn',  'Titan',    R_SAT_KM),
    ]

    results = {f'{p}/{m}': {} for p, m, _ in moons}

    for parent, moon, R_par_km in moons:
        max_W = END_YEAR - max(EARLIEST[parent], EARLIEST[moon])
        for W in WINDOWS:
            if W > max_W:
                print(f'{parent}/{moon} W={W:3d}y skip (max={max_W}y)', flush=True)
                results[f'{parent}/{moon}'][W] = None
                continue
            t, R = slice_window(H, parent, moon, R_par_km, end_jd - W*365.25, end_jd)
            if t is None or R is None or len(t) < 30:
                results[f'{parent}/{moon}'][W] = None
                continue
            fit = romer_v1(t, R)
            print(f'{parent}/{moon:9s} W={W:3d}y N={fit["n"]:5d} '
                  f'c_impl={fit["c_impl"]:+,.0f} corr={fit["corr"]:+.3f} '
                  f'b={fit["slope_b"]:+.3e} std={fit["resid_std"]:.1f}s', flush=True)
            results[f'{parent}/{moon}'][W] = fit

    with open(OUT, 'wb') as f:
        pickle.dump(results, f)

    print('\nSUMMARY: c_implied (km/s), original v1 method (global poly detrend)')
    print(f'  CODATA = {C_TRUE:,.3f} km/s')
    hdr = ['W (yr)'] + [m for _, m, _ in moons]
    print('  ' + '  '.join(f'{h:>12s}' for h in hdr))
    for W in WINDOWS:
        row = [f'{W:>12d}']
        for parent, moon, _ in moons:
            r = results[f'{parent}/{moon}'].get(W)
            row.append(f'{r["c_impl"]:>12,.0f}' if r else f'{"-":>12s}')
        print('  ' + '  '.join(row))

    fig, ax = plt.subplots(figsize=(11, 6.5))
    colors = {'Io':'#1F3A68','Europa':'#1A7A3A','Ganymede':'#E8B549',
              'Callisto':'#C0392B','Rhea':'#7E5BEF','Titan':'#4A5568'}
    for parent, moon, _ in moons:
        key = f'{parent}/{moon}'
        ws, cs = [], []
        for W in WINDOWS:
            r = results[key].get(W)
            if r is None: continue
            ws.append(W); cs.append(r['c_impl'])
        if ws:
            ax.plot(ws, cs, 'o-', color=colors[moon], lw=1.6, ms=7, label=f'{moon} ({parent[0]})')
    ax.axhline(C_TRUE, color='black', lw=1.2, ls='--', label=f'CODATA c = {C_TRUE:,.1f} km/s')
    ax.set_xlabel('Baseline length (years, log)')
    ax.set_ylabel('c_implied (km/s)')
    ax.set_xscale('log')
    ax.set_title('Per-moon c vs baseline up to 400 yr\nOriginal Rømer extraction (global polynomial detrend)')
    ax.grid(True, alpha=0.3)
    ax.legend(loc='best', fontsize=10)
    plt.tight_layout()
    plt.savefig(FIG, dpi=140, bbox_inches='tight')
    print(f'\nWrote {OUT}')
    print(f'Wrote {FIG}')


if __name__ == '__main__':
    main()
