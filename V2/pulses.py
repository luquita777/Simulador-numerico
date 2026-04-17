# ============================================================
#  pulses.py  —  Generadores de pulsos eléctricos
# ============================================================
import numpy as np


def pulse_sin(t, E0=1.5, f=5.0):
    return E0 * np.sin(2 * np.pi * f * t)


def pulse_square(t, E0=1.5, f=5.0):
    val = np.sin(2 * np.pi * f * t)
    return E0 * np.sign(val) if val != 0 else E0


def pulse_dc(t, E0=1.5, f=5.0):
    return E0


def pulse_triangle(t, E0=1.5, f=5.0):
    """Pulso triangular — extra respecto al paper."""
    period = 1.0 / f
    phase  = (t % period) / period
    return E0 * (1 - 4 * abs(phase - 0.5)) if phase < 0.5 else E0 * (4 * (phase - 0.5) - 1)


PULSE_FUNCTIONS = {
    "Senoidal":   pulse_sin,
    "Cuadrado":   pulse_square,
    "DC":         pulse_dc,
    "Triangular": pulse_triangle,
}
