# ============================================================
#  config.py  —  Parámetros físicos y de simulación
#  Simulador TIM Activo — ECTC 2026
# ============================================================

# --- Geometría ---
L   = 1e-3   # Espesor del TIM [m]
Nz  = 50     # Nodos espaciales

# --- Tiempo ---
dt    = 1e-3  # Paso de tiempo [s]
t_max = 2.0   # Tiempo total [s]

# --- Condiciones de contorno (Dirichlet) ---
T_hot  = 350.0   # Temperatura chip [K]
T_cold = 300.0   # Temperatura disipador [K]

# --- Parámetros del material (PVDF / grafeno / NiTi) ---
alpha_0 = 1.0e-6   # Difusividad térmica base [m²/s]
gamma   = 1.5      # Coef. de acoplamiento electro-térmico
tau_r   = 0.2      # Tiempo de reordenamiento [s]
E_c     = 1.0      # Campo crítico [V/m]
n_order = 2        # Exponente Hill (cooperatividad)

# --- Condición inicial ---
xi0 = 0.1    # Reordenamiento inicial
