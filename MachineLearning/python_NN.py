import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
import matplotlib.pyplot as plt
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), "..", "mule_local", "python", "postprocessing"))

from Sphere2DDataOperators import Sphere2DDataOperators

#  Rescaling data 
PHI_SCALE = 15000
VORT_SCALE = 2e-4
DIV_SCALE = 5e-6

#  Convert SWEET spectral data to grid tensor 
def spec_to_tensor(spec, file_info):
    ops = Sphere2DDataOperators(file_info=file_info)
    spec = np.asarray(spec, dtype=np.complex128).flatten()
    nmax = file_info["modes_n_max"]
    nlm = (nmax + 1) * (nmax + 2) // 2

    phi = spec[0:nlm]
    vort = spec[nlm:2*nlm]
    div = spec[2*nlm:3*nlm]

    phi_grid = ops.spec2phys(phi).real
    vort_grid = ops.spec2phys(vort).real
    div_grid = ops.spec2phys(div).real

    phi_grid /= PHI_SCALE
    vort_grid /= VORT_SCALE
    div_grid /= DIV_SCALE

    stacked = np.stack([phi_grid, vort_grid, div_grid], axis=0)
    return torch.tensor(stacked, dtype=torch.float64)

#  Save training data pair 
def save_training_pair(t, u_t_spec, u_tpdt_spec, file_info, outdir="./data/xi_ti_pairs_10D"):
    if not os.path.exists(outdir):
        os.makedirs(outdir)

    try:
        xi = spec_to_tensor(u_t_spec, file_info)
        ti = spec_to_tensor(u_tpdt_spec, file_info)

        xi_path = os.path.join(outdir, f"xi_t{int(t):04d}.pt")
        ti_path = os.path.join(outdir, f"ti_t{int(t):04d}.pt")

        torch.save(xi, xi_path)
        torch.save(ti, ti_path)
        print(f"[Data] Saved (xi, ti) pair at t={t} → {xi_path}, {ti_path}")
    except Exception as e:
        print(f"[Error] Failed to save training pair at t={t}: {e}")

#  Interface for SWEET to call 
def gen_database(t, u_t_spec, u_tpdt_spec, file_info):
    save_training_pair(t, u_t_spec, u_tpdt_spec, file_info)
    print(f"[TrainDataOnly] t={t} pair saved.")

