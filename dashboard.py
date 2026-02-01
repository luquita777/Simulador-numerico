import numpy as np
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec


def show_dashboard(z, time, T_history, xi_history, pulse_type, pulse_params, E_history):
    """
    Dashboard científico para el simulador TIM activo
    """

    fig = plt.figure(figsize=(13, 6))
    gs = GridSpec(2, 2, width_ratios=[3, 2])

    # ===============================
    # SUBPLOT 1: Temperatura del chip
    # ===============================
    ax_T = fig.add_subplot(gs[0, 0])
    ax_T.plot(time, T_history[:, 0], linewidth=2)
    ax_T.set_ylabel("Temperatura del chip [K]")
    ax_T.set_title("Respuesta térmica del TIM activo")
    ax_T.grid(True)

    # ===============================
    # SUBPLOT 2: Reordenamiento
    # ===============================
    ax_xi = fig.add_subplot(gs[1, 0])
    ax_xi.plot(time, xi_history, color="darkred", linewidth=2)
    ax_xi.set_xlabel("Tiempo [s]")
    ax_xi.set_ylabel("Reordenamiento ⟨ξ⟩")
    ax_xi.grid(True)

    # ===============================
    # PANEL DERECHO: INFORMACIÓN
    # ===============================
    ax_info = fig.add_subplot(gs[:, 1])
    ax_info.axis("off")

    pulse_text = {
        "sin": (
            "Pulso senoidal\n\n"
            "E(t) = E₀ sin(2π f t)\n\n"
            "Excitación suave\n"
            "Favorece estabilidad\n"
            "Reordenamiento gradual"
        ),
        "square": (
            "Pulso cuadrado\n\n"
            "E(t) = E₀ sign(sin(2π f t))\n\n"
            "Excitación agresiva\n"
            "Alto reordenamiento\n"
            "Mayor estrés estructural"
        ),
        "dc": (
            "Pulso DC\n\n"
            "E(t) = E₀\n\n"
            "Campo constante\n"
            "Máximo alineamiento\n"
            "Posible saturación"
        ),
    }

    ax_info.text(
        0.05,
        0.9,
        f"Tipo de pulso:\n{pulse_type.upper()}",
        fontsize=13,
        fontweight="bold",
        verticalalignment="top"
    )

    ax_info.text(
        0.05,
        0.75,
        pulse_text[pulse_type],
        fontsize=11,
        verticalalignment="top"
    )

    ax_info.text(
        0.05,
        0.35,
        "Parámetros:\n"
        f"E₀ = {pulse_params['E0']} V/m\n"
        f"f  = {pulse_params.get('f', '—')} Hz",
        fontsize=11,
        verticalalignment="top"
    )

    # ===============================
    # GRÁFICA DEL PULSO E(t)
    # ===============================
    ax_pulse = fig.add_axes([0.62, 0.15, 0.32, 0.25])
    ax_pulse.plot(time, E_history, color="purple")
    ax_pulse.set_title("Pulso eléctrico E(t)")
    ax_pulse.set_xlabel("Tiempo [s]")
    ax_pulse.set_ylabel("E")
    ax_pulse.grid(True)

    plt.tight_layout()
    plt.show()
