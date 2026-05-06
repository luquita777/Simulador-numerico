"""
config.py — Physical and simulation parameters
Intelligent TIM Simulator (Corrected Version)
Myron Zucker Undergraduate Student Design Contest 2026
Universidad Distrital Francisco José de Caldas
"""

import numpy as np

# ── Physical parameters (base conductivity model) ─────────────────────────
K0      = 1.0        # W/(m·K)  – baseline thermal conductivity (unfilled TIM)
K_MAX   = 5.0        # W/(m·K)  – maximum achievable conductivity (fully reordered)
RHO     = 1500.0     # kg/m³    – composite density
CP      = 1200.0     # J/(kg·K) – specific heat capacity
SIGMA_J = 0.01       # S/m      – effective electrical conductivity (Joule heating)

# ── Coupling coefficients (now separated per correction §2) ───────────────
ALPHA_REORD = 0.8    # 1/(V/m·s) – reordering rate coefficient
BETA_JOULE  = 0.05   # effective Joule heating scale in lumped model

# ── Thermal dissipation ───────────────────────────────────────────────────
GAMMA   = 1.5        # 1/s – Newton cooling coefficient in lumped model
T_AMB   = 300.0      # K   – ambient temperature
T_HOT   = 380.0      # K   – hot-side temperature (chip)
T_COLD  = 310.0      # K   – cold-side temperature (heatsink)

# ── Initial conditions ────────────────────────────────────────────────────
XI_0    = 0.10       # dimensionless reordering variable (0 = degraded, 1 = pristine)
T0      = T_AMB      # initial lumped temperature

# ── Spatial domain (1-D through TIM thickness) ───────────────────────────
L       = 1e-3       # m  – TIM thickness
NZ      = 50         # number of spatial nodes
Z       = np.linspace(0, L, NZ)

# ── Temporal domain ───────────────────────────────────────────────────────
T_MAX   = 2.0        # s
DT      = 1e-3       # s
N_STEPS = int(T_MAX / DT)
TIME    = np.linspace(0, T_MAX, N_STEPS)

# ── Parametric study values (correction §6 – sensitivity table) ───────────
ALPHA_SWEEP = [0.1, 0.3, 0.5, 0.8, 1.2]   # values of α_reord to sweep

# ── Pulse amplitudes ──────────────────────────────────────────────────────
E0 = 1.5   # V/m
F0 = 5.0   # Hz
