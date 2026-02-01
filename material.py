import numpy as np
from config import alpha_0, gamma, tau_r, E_c, n_order

def xi_equilibrium(E):
    return (abs(E)**n_order) / (E_c**n_order + abs(E)**n_order)

def update_xi(xi, E, dt):
    xi_eq = xi_equilibrium(E)
    return xi + dt * (xi_eq - xi) / tau_r

def alpha_effective(xi):
    return alpha_0 * (1 + gamma * xi)
