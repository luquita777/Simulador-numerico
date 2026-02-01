import numpy as np
import config
import pulses
import menu

# ===============================
# SIMULACIÓN PRINCIPAL
# ===============================
def run_simulation(pulse_type):

    z = np.linspace(0, config.L, config.Nz)
    time = np.arange(0, config.t_max, config.dt)

    T = np.ones(config.Nz) * config.T0
    xi = np.ones(config.Nz) * config.xi0

    T_history = []
    xi_history = []
    E_history = []

    for t in time:

        if pulse_type == "sin":
            E = pulses.pulse_sin(t, E0=1.5, f=5)

        elif pulse_type == "square":
            E = pulses.pulse_square(t, E0=1.5, f=5)

        elif pulse_type == "dc":
            E = 1.5  # pulso DC estable

        else:
            raise ValueError("Pulso no reconocido")

        # Dinámica de reordenamiento
        xi_dot = config.beta * abs(E) * (1 - xi)
        xi = xi + xi_dot * config.dt
        xi = np.clip(xi, 0, 1)

        # Dinámica térmica (modelo simplificado)
        T_dot = config.beta * (E**2) - config.gamma * (T - config.T_amb)
        T += T_dot * config.dt

        T_history.append(T.copy())
        xi_history.append(np.mean(xi))
        E_history.append(E)

    return (
        z,
        time,
        np.array(T_history),
        np.array(xi_history),
        np.array(E_history),
    )


# ===============================
# NUEVO: COMPARACIÓN DE PULSOS
# ===============================
def compare_pulses():
    """
    Ejecuta la simulación para varios pulsos
    y devuelve los resultados para comparación.
    """

    pulses_to_compare = ["sin", "square", "dc"]
    results = {}

    for p in pulses_to_compare:

        (
            z,
            time,
            T_hist,
            xi_hist,
            E_hist,
        ) = run_simulation(p)

        results[p] = {
            "z": z,
            "time": time,
            "T": T_hist,
            "xi": xi_hist,
            "E": E_hist,
        }

    return results


# ===============================
# EJECUCIÓN
# ===============================
if __name__ == "__main__":

    # Simulación inicial (pulso por defecto)
    z, time, T_hist, xi_hist, E_hist = run_simulation("sin")
    
    
    # Simulación SIN pulso (referencia)
    z, time, T_hist_no, xi_no, E_no = run_simulation("dc")

    # Simulación CON pulso
    _, _, T_hist_pulse, xi_pulse, E_pulse = run_simulation("sin")
    
    
  




    # Menú interactivo
    menu.run_menu(
        z=z,
        time=time,
        T_history=T_hist,
        xi_history=xi_hist,
        E_history=E_hist,
        run_simulation=run_simulation,
        # compare_pulses NO se pasa aquí porque
        # el menú ya lo construye usando run_simulation
    )
