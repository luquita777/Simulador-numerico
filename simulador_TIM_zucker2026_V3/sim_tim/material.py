"""
material.py — Constitutive material model (corrected)
Correction §2: separate α_reord vs β_Joule; k_eff(ξ) linear mixing rule.

Equations:
  dξ/dt  = α_reord · |E(t)| · (1 - ξ)               [reordering ODE]
  k_eff  = k0 + (k_max - k0) · ξ                      [mixing rule]
  dT/dt  = (k_eff · ΔT_bc / (ρ Cp L²))               [conductive term]
           + β_Joule · E² / (ρ Cp)                    [Joule term]
           - γ · (T - T_amb)                           [Newton cooling]

Analytical steady-state (E = const, ξ → 1):
  T_ss = T_amb + β_Joule · E² / (γ · ρ · Cp)  [verified in §5]
"""

import numpy as np
import config as C


def k_eff(xi: float) -> float:
    """Effective thermal conductivity from linear mixing rule."""
    return C.K0 + (C.K_MAX - C.K0) * xi


def dxi_dt(xi: float, E: float, alpha_reord: float = C.ALPHA_REORD) -> float:
    """Rate of reordering — correction: uses α_reord, NOT shared β."""
    return alpha_reord * abs(E) * (1.0 - xi)


def dT_dt(T: float, xi: float, E: float,
          beta_joule: float = C.BETA_JOULE,
          gamma: float     = C.GAMMA) -> float:
    """
    Lumped thermal ODE with three physically distinct terms:
      1. Conduction driven by hot/cold boundary (k_eff dependent on ξ)
      2. Joule heating (β_Joule · E²)
      3. Newton cooling towards T_amb
    """
    k  = k_eff(xi)
    dT_bc  = k * (C.T_HOT - C.T_COLD) / (C.RHO * C.CP * C.L**2)
    dT_J   = beta_joule * E**2 / (C.RHO * C.CP)
    dT_cool = gamma * (T - C.T_AMB)
    return dT_bc + dT_J - dT_cool


def T_steady_state(E: float,
                   beta_joule: float = C.BETA_JOULE,
                   gamma: float      = C.GAMMA) -> float:
    """
    Analytical steady-state temperature (ξ=1, constant E).
    Correction §5: verify model consistency.
    T_ss = T_amb + [k_max·ΔT_bc/(ρ Cp L²) + β_J E²/(ρ Cp)] / γ
    """
    dT_bc = k_eff(1.0) * (C.T_HOT - C.T_COLD) / (C.RHO * C.CP * C.L**2)
    dT_J  = beta_joule * E**2 / (C.RHO * C.CP)
    return C.T_AMB + (dT_bc + dT_J) / gamma
