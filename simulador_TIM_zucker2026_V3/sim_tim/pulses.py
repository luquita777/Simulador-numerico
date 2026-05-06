"""
pulses.py — Electrical pulse generators
Intelligent TIM Simulator (Corrected Version)
Myron Zucker Undergraduate Student Design Contest 2026
"""

import numpy as np

def sinusoidal(t, E0, f):
    """Sinusoidal pulse E(t) = E0 · sin(2πft)."""
    return E0 * np.sin(2 * np.pi * f * t)

def square(t, E0, f):
    """Square pulse (bipolar, ±E0)."""
    return E0 * np.sign(np.sin(2 * np.pi * f * t))

def dc(t, E0, f=None):
    """Constant DC field."""
    return np.full_like(t, E0, dtype=float)

def no_pulse(t, E0=0, f=None):
    """Reference: no electric field applied."""
    return np.zeros_like(t, dtype=float)

PULSE_REGISTRY = {
    "sinusoidal": sinusoidal,
    "square":     square,
    "dc":         dc,
    "none":       no_pulse,
}
