# ============================================================
#  material.py  —  Modelo constitutivo del material activo
#  Mejora: dinámica de equilibrio Hill (más física que β|E|(1-ξ))
# ============================================================
import numpy as np


def xi_equilibrium(E, E_c, n_order):
    """
    Función de Hill: estado de equilibrio del reordenamiento
    en función del campo eléctrico aplicado.
        ξ_eq(E) = |E|^n / (E_c^n + |E|^n)
    Modela la cooperatividad del material (grafeno/NiTi).
    """
    Eabs = np.abs(E)
    En   = Eabs ** n_order
    Ecn  = E_c  ** n_order
    return En / (Ecn + En + 1e-30)


def update_xi(xi, E, dt, tau_r, E_c, n_order):
    """
    Evolución temporal de ξ hacia el equilibrio:
        dξ/dt = (ξ_eq − ξ) / τᵣ
    """
    xi_eq = xi_equilibrium(E, E_c, n_order)
    xi_new = xi + dt * (xi_eq - xi) / tau_r
    return float(np.clip(xi_new, 0.0, 1.0))


def alpha_effective(xi, alpha_0, gamma):
    """
    Difusividad térmica efectiva:
        α_eff(ξ) = α₀ · (1 + γ · ξ)
    El reordenamiento de las láminas de grafeno aumenta la
    conductividad en la dirección z perpendicular a la interfaz.
    """
    return alpha_0 * (1.0 + gamma * xi)
