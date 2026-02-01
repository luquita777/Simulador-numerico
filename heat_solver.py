import numpy as np
import config

dz = config.L / (config.Nz - 1)

def solve_heat(T, alpha):

    T_new = T.copy()

    # Criterio de estabilidad dinámico
    Fo = alpha * config.dt / dz**2
    if Fo > 0.4:
        Fo = 0.4  # límite seguro

    for i in range(1, config.Nz - 1):
        T_new[i] = T[i] + Fo * (
            T[i+1] - 2*T[i] + T[i-1]
        )

    T_new[0] = config.T_hot
    T_new[-1] = config.T_cold

    return T_new
