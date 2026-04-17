# ============================================================
#  simulation.py  —  Núcleo de simulación (modelo mejorado)
#  Combina material.py + heat_solver.py en cada paso temporal.
# ============================================================
import numpy as np
import config
import material
import heat_solver
import pulses


def run_simulation(params: dict) -> dict:
    """
    Ejecuta la simulación completa con el modelo mejorado.

    Mejoras respecto al paper original:
    - ξ usa dinámica de equilibrio Hill (material.py)
    - La PDE de calor se resuelve espacialmente (heat_solver.py)
    - α_eff alimenta el solver en cada paso

    Parameters
    ----------
    params : dict con llaves:
        pulse_name, E0, f,
        gamma, tau_r, E_c, n_order,
        T_hot, T_cold, alpha_0,
        Nz, L, dt, t_max, xi0

    Returns
    -------
    dict con: z, time, T_history (Nt, Nz),
              xi_history, E_history, alpha_history
    """
    Nz    = int(params.get("Nz",    config.Nz))
    L     = params.get("L",     config.L)
    dt    = params.get("dt",    config.dt)
    t_max = params.get("t_max", config.t_max)
    T_hot  = params.get("T_hot",  config.T_hot)
    T_cold = params.get("T_cold", config.T_cold)
    alpha0 = params.get("alpha_0", config.alpha_0)
    gamma  = params.get("gamma",   config.gamma)
    tau_r  = params.get("tau_r",   config.tau_r)
    E_c    = params.get("E_c",     config.E_c)
    n_ord  = params.get("n_order", config.n_order)
    xi0    = params.get("xi0",     config.xi0)
    E0     = params.get("E0",      1.5)
    f      = params.get("f",       5.0)
    pulse_name = params.get("pulse_name", "Senoidal")

    pulse_fn = pulses.PULSE_FUNCTIONS.get(pulse_name, pulses.pulse_sin)

    z    = np.linspace(0, L, Nz)
    Nt   = int(t_max / dt)
    time = np.arange(Nt) * dt

    # Condición inicial: perfil frío excepto en las fronteras
    T = np.full(Nz, T_cold)
    T[0]    = T_hot
    T[Nz-1] = T_cold

    xi = float(xi0)

    T_history     = np.empty((Nt, Nz))
    xi_history    = np.empty(Nt)
    E_history     = np.empty(Nt)
    alpha_history = np.empty(Nt)

    for s in range(Nt):
        t = time[s]

        # --- Campo eléctrico ---
        E = pulse_fn(t, E0=E0, f=f)

        # --- Reordenamiento (modelo Hill mejorado) ---
        xi = material.update_xi(xi, E, dt, tau_r, E_c, n_ord)

        # --- Difusividad efectiva ---
        alpha = material.alpha_effective(xi, alpha0, gamma)

        # --- Solver PDE de calor ---
        T = heat_solver.solve_heat(T, alpha, dt, L, Nz, T_hot, T_cold)

        T_history[s]     = T
        xi_history[s]    = xi
        E_history[s]     = E
        alpha_history[s] = alpha / alpha0  # normalizada

    return {
        "z":             z,
        "time":          time,
        "T_history":     T_history,
        "xi_history":    xi_history,
        "E_history":     E_history,
        "alpha_history": alpha_history,
    }


def compute_metrics(results: dict) -> dict:
    T   = results["T_history"]
    xi  = results["xi_history"]
    alp = results["alpha_history"]
    T_cold = T[-1, -1]
    T_hot  = T[-1, 0]
    T_mid  = T[:, len(results["z"]) // 2]
    T_ss   = (T_hot + T_cold) / 2.0
    conv   = 100.0 * abs(T_mid[-1] - T_cold) / (abs(T_ss - T_cold) + 1e-9)
    conv   = min(100.0, conv)
    return {
        "T_max":    float(T.max()),
        "T_mid_f":  float(T_mid[-1]),
        "xi_final": float(xi[-1]),
        "alpha_f":  float(alp[-1]),
        "conv_ss":  float(conv),
    }
