# Parámetros físicos
alpha_0 = 1.0e-6
gamma = 1.5
tau_r = 0.2
E_c = 1.0
n_order = 2

# Geometría
L = 1e-3
Nz = 50

# Tiempo
dt = 1e-3
t_max = 2.0

# Condiciones térmicas
T_hot = 350.0
T_cold = 300.0

# =====================================
# CONDICIONES INICIALES
# =====================================

T0 = 300.0      # Temperatura inicial [K]
T_amb = 300.0   # Temperatura ambiente [K]
xi0 = 0.1       # Estado inicial de reordenamiento

# =====================================
# PARÁMETROS DE REORDENAMIENTO ELÉCTRICO
# =====================================

beta = 0.8     # sensibilidad del material al campo eléctrico
