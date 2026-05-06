"""
heat_solver.py — ODE integration (Forward Euler) + analytical reference
Intelligent TIM Simulator (Corrected Version)
Myron Zucker Undergraduate Student Design Contest 2026
"""

import numpy as np
import config as C
import material as M


def simulate(pulse_fn, alpha_reord=C.ALPHA_REORD, beta_joule=C.BETA_JOULE,
             gamma=C.GAMMA):
    """
    Integrate the corrected lumped model over [0, T_MAX].

    Returns
    -------
    time  : (N,) array
    E_arr : (N,) array  – electric field
    xi_arr: (N,) array  – reordering variable ξ ∈ [0,1]
    T_arr : (N,) array  – lumped temperature [K]
    """
    N     = C.N_STEPS
    dt    = C.DT
    time  = C.TIME

    E_arr  = np.array([pulse_fn(t, C.E0, C.F0) for t in time])
    xi_arr = np.zeros(N)
    T_arr  = np.zeros(N)

    xi_arr[0] = C.XI_0
    T_arr[0]  = C.T0

    for i in range(1, N):
        xi = xi_arr[i-1]
        T  = T_arr[i-1]
        E  = E_arr[i-1]

        xi_arr[i] = xi + dt * M.dxi_dt(xi, E, alpha_reord)
        xi_arr[i] = np.clip(xi_arr[i], 0.0, 1.0)

        T_arr[i]  = T  + dt * M.dT_dt(T, xi, E, beta_joule, gamma)

    return time, E_arr, xi_arr, T_arr


def simulate_spatial(pulse_fn, alpha_reord=C.ALPHA_REORD, beta_joule=C.BETA_JOULE,
                     gamma=C.GAMMA):
    """
    1-D spatial simulation: temperature field T(z, t).
    The reordering ξ(t) from the lumped model modulates α(z,t) = k_eff(ξ)/(ρ Cp).
    Boundary conditions: T(0,t) = T_HOT, T(L,t) = T_COLD.

    Returns
    -------
    time  : (N,)    array
    z     : (Nz,)   array
    T2D   : (Nz, N) array
    """
    N  = C.N_STEPS
    Nz = C.NZ
    dz = C.L / (Nz - 1)
    dt = C.DT
    time = C.TIME

    E_arr = np.array([pulse_fn(t, C.E0, C.F0) for t in time])
    xi    = C.XI_0
    T2D   = np.zeros((Nz, N))

    # Linear initial profile
    T2D[:, 0] = np.linspace(C.T_HOT, C.T_COLD, Nz)

    for i in range(1, N):
        E   = E_arr[i-1]
        xi += dt * M.dxi_dt(xi, E, alpha_reord)
        xi  = np.clip(xi, 0.0, 1.0)

        alpha_eff = M.k_eff(xi) / (C.RHO * C.CP)
        T_prev = T2D[:, i-1].copy()

        # CFL check (silent clamp)
        r = alpha_eff * dt / dz**2
        r = min(r, 0.49)  # ensure stability

        T_new = T_prev.copy()
        T_new[1:-1] = (T_prev[1:-1]
                       + r * (T_prev[2:] - 2*T_prev[1:-1] + T_prev[:-2])
                       + dt * beta_joule * E**2 / (C.RHO * C.CP)
                       - dt * gamma * (T_prev[1:-1] - C.T_AMB))

        # Dirichlet boundaries
        T_new[0]  = C.T_HOT
        T_new[-1] = C.T_COLD

        T2D[:, i] = T_new

    return time, C.Z, T2D


def analytical_no_pulse(time):
    """
    Analytical solution for E=0 (no Joule, ξ constant = ξ0):
    T(t) = T_ss + (T0 - T_ss) · exp(-γ t)
    where T_ss is the steady-state driven only by conduction.
    """
    k   = M.k_eff(C.XI_0)
    dT_bc = k * (C.T_HOT - C.T_COLD) / (C.RHO * C.CP * C.L**2)
    T_ss = C.T_AMB + dT_bc / C.GAMMA
    return T_ss + (C.T0 - T_ss) * np.exp(-C.GAMMA * time)


def parametric_sweep():
    """
    Correction §6: vary α_reord, report ξ_sat and ΔT_max.
    Returns a list of dicts.
    """
    from pulses import sinusoidal
    results = []
    for alpha in C.ALPHA_SWEEP:
        t, E, xi, T = simulate(sinusoidal, alpha_reord=alpha)
        xi_sat  = xi[-1]
        T_base  = analytical_no_pulse(t)
        dT_max  = np.max(np.abs(T - T_base)) / np.mean(T_base) * 100  # %
        results.append({
            "alpha_reord": alpha,
            "xi_sat":      round(xi_sat, 3),
            "dT_max_pct":  round(dT_max, 2),
        })
    return results
