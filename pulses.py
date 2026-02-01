import numpy as np

# =====================================
# PULSO SENOIDAL
# =====================================
def pulse_sin(t, E0=1.5, f=5):
    return E0 * np.sin(2 * np.pi * f * t)


# =====================================
# PULSO CUADRADO
# =====================================
def pulse_square(t, E0=1.5, f=5):
    return E0 * np.sign(np.sin(2 * np.pi * f * t))


# =====================================
# PULSO DC
# =====================================
def pulse_dc(t, E0=1.5):
    return E0

