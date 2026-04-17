# ============================================================
#  heat_solver.py  —  Solver PDE de calor 1D
#  Diferencias finitas explícitas (Forward Euler)
#  con condiciones de contorno de Dirichlet.
# ============================================================
import numpy as np


def solve_heat(T, alpha, dt, L, Nz, T_hot, T_cold):
    """
    Resuelve un paso temporal de la ecuación de calor 1D:
        ∂T/∂t = α_eff · ∂²T/∂z²
    con condiciones de contorno:
        T[0]    = T_hot   (lado chip)
        T[Nz-1] = T_cold  (lado disipador)

    Parámetros
    ----------
    T      : array (Nz,) temperatura actual
    alpha  : difusividad efectiva [m²/s]
    dt     : paso de tiempo [s]
    L      : espesor del TIM [m]
    Nz     : número de nodos
    T_hot  : BC chip [K]
    T_cold : BC disipador [K]
    """
    dz  = L / (Nz - 1)
    Fo  = alpha * dt / dz**2
    # Límite de estabilidad CFL (criterio de Fourier)
    if Fo > 0.45:
        Fo = 0.45

    T_new = T.copy()
    for i in range(1, Nz - 1):
        T_new[i] = T[i] + Fo * (T[i + 1] - 2.0 * T[i] + T[i - 1])

    # Condiciones de contorno (Dirichlet)
    T_new[0]     = T_hot
    T_new[Nz - 1] = T_cold
    return T_new
