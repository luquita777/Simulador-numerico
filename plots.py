import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import numpy as np



def plot_results(z, time, T_history, xi_history):

    # Crear figura con subplots
    fig, axes = plt.subplots(
        nrows=2,
        ncols=1,
        figsize=(9, 6),
        sharex=True
    )

    # -------------------------------
    # SUBPLOT 1: Temperatura del chip
    # -------------------------------
    axes[0].plot(time, T_history[:, 0], linewidth=2)
    axes[0].set_ylabel("Temperatura del chip [K]")
    axes[0].set_title("Evolución térmica del TIM activo")
    axes[0].grid(True)

    # ----------------------------------
    # SUBPLOT 2: Reordenamiento estructural
    # ----------------------------------
    axes[1].plot(time, xi_history, color="darkred", linewidth=2)
    axes[1].set_xlabel("Tiempo [s]")
    axes[1].set_ylabel("Reordenamiento ⟨ξ⟩")
    axes[1].grid(True)

    # Ajuste de espacios
    plt.tight_layout()

    # Mostrar TODO junto (no bloqueante por subplot)
    plt.show()

import matplotlib.pyplot as plt

# =========================================================
# COMPARACIÓN POR COLUMNAS DE PULSOS
# =========================================================
def plot_pulse_comparison(results):
    """
    results: diccionario con estructura:
    {
        "sin":    {"time": t, "T": T, "xi": xi, "E": E},
        "square": {...},
        "dc":     {...}
    }
    """

    pulse_names = list(results.keys())
    n_pulses = len(pulse_names)

    fig, axs = plt.subplots(
        nrows=3,
        ncols=n_pulses,
        figsize=(5 * n_pulses, 9),
        sharex=True
    )

    for j, pulse in enumerate(pulse_names):
        data = results[pulse]
        t = data["time"]

        # Temperatura
        axs[0, j].plot(t, data["T"], color="red")
        axs[0, j].set_title(f"Pulso: {pulse.upper()}")
        axs[0, j].set_ylabel("T [K]")
        axs[0, j].grid(True)

        # Reordenamiento
        axs[1, j].plot(t, data["xi"], color="purple")
        axs[1, j].set_ylabel("ξ")
        axs[1, j].grid(True)

        # Campo eléctrico
        axs[2, j].plot(t, data["E"], color="black")
        axs[2, j].set_ylabel("E")
        axs[2, j].set_xlabel("Tiempo [s]")
        axs[2, j].grid(True)

    plt.tight_layout()
    plt.show()

# =========================================================
# MAPA 2D: TEMPERATURA T(z,t)
# =========================================================
def plot_map_2d(z, time, T_history, pulse_name=""):

    # T_history: (Nt, Nz) → queremos (Nz, Nt)
    T_map = T_history.T

    plt.figure(figsize=(8, 5))

    plt.imshow(
        T_map,
        aspect="auto",
        origin="lower",
        extent=[time[0], time[-1], z[0], z[-1]],
        cmap="inferno"
    )

    plt.colorbar(label="Temperatura [K]")
    plt.xlabel("Tiempo [s]")
    plt.ylabel("Posición z [m]")
    plt.title(f"Mapa térmico 2D T(z,t) – Pulso {pulse_name}")

    plt.tight_layout()
    plt.show()





def plot_double_map_with_delta(
    z,
    time,
    T_no_pulse,
    T_with_pulse,
    pulse_name="Pulso",
):
    """
    Muestra:
    1) Mapa T(z,t) sin pulso
    2) Mapa T(z,t) con pulso
    3) Mapa diferencial ΔT(z,t)
    """

    # Transponer para (z, t)
    T0 = T_no_pulse.T
    T1 = T_with_pulse.T

    # Diferencia térmica
    dT = T1 - T0

    # Escala común para temperatura
    Tmin = min(T0.min(), T1.min())
    Tmax = max(T0.max(), T1.max())

    fig, axes = plt.subplots(1, 3, figsize=(18, 5), constrained_layout=True)

    # ===============================
    # SIN PULSO
    # ===============================
    im0 = axes[0].imshow(
        T0,
        aspect="auto",
        origin="lower",
        extent=[time[0], time[-1], z[0], z[-1]],
        vmin=Tmin,
        vmax=Tmax,
        cmap="inferno",
    )
    axes[0].set_title("Sin pulso")
    axes[0].set_xlabel("Tiempo [s]")
    axes[0].set_ylabel("Espesor z [m]")
    axes[0].text(
        0.02,
        0.95,
        f"Tmax = {T0.max():.1f} K",
        transform=axes[0].transAxes,
        color="white",
        fontsize=10,
        va="top",
    )

    # ===============================
    # CON PULSO
    # ===============================
    im1 = axes[1].imshow(
        T1,
        aspect="auto",
        origin="lower",
        extent=[time[0], time[-1], z[0], z[-1]],
        vmin=Tmin,
        vmax=Tmax,
        cmap="inferno",
    )
    axes[1].set_title(f"Con pulso ({pulse_name})")
    axes[1].set_xlabel("Tiempo [s]")
    axes[1].text(
        0.02,
        0.95,
        f"Tmax = {T1.max():.1f} K",
        transform=axes[1].transAxes,
        color="white",
        fontsize=10,
        va="top",
    )

    # Barra de color común
    cbar = fig.colorbar(im1, ax=axes[:2], shrink=0.85)
    cbar.set_label("Temperatura [K]")

    # ===============================
    # MAPA DIFERENCIAL ΔT
    # ===============================
    vmax_dt = np.max(np.abs(dT))

    im2 = axes[2].imshow(
        dT,
        aspect="auto",
        origin="lower",
        extent=[time[0], time[-1], z[0], z[-1]],
        vmin=-vmax_dt,
        vmax=vmax_dt,
        cmap="seismic",
    )
    axes[2].set_title("ΔT = Con pulso − Sin pulso")
    axes[2].set_xlabel("Tiempo [s]")
    axes[2].text(
        0.02,
        0.95,
        f"ΔTmax = {dT.max():.2f} K",
        transform=axes[2].transAxes,
        color="black",
        fontsize=10,
        va="top",
    )

    cbar2 = fig.colorbar(im2, ax=axes[2], shrink=0.85)
    cbar2.set_label("ΔT [K]")

    plt.show()

# comparacion entre 3D

def plot_3d_comparison(
    z,
    time,
    T_no_pulse,
    T_with_pulse,
    pulse_name="Pulso",
):
    """
    Comparación 3D: sin pulso vs con pulso
    """

    Z, T = np.meshgrid(z, time)

    Tmin = min(T_no_pulse.min(), T_with_pulse.min())
    Tmax = max(T_no_pulse.max(), T_with_pulse.max())

    fig = plt.figure(figsize=(16, 6))

    # ===============================
    # SIN PULSO
    # ===============================
    ax1 = fig.add_subplot(121, projection="3d")
    surf1 = ax1.plot_surface(
        T,
        Z,
        T_no_pulse,
        cmap="inferno",
        vmin=Tmin,
        vmax=Tmax,
        linewidth=0,
        antialiased=True,
    )
    ax1.set_title("Sin pulso")
    ax1.set_xlabel("Tiempo [s]")
    ax1.set_ylabel("Espesor z [m]")
    ax1.set_zlabel("Temperatura [K]")

    # ===============================
    # CON PULSO
    # ===============================
    ax2 = fig.add_subplot(122, projection="3d")
    surf2 = ax2.plot_surface(
        T,
        Z,
        T_with_pulse,
        cmap="inferno",
        vmin=Tmin,
        vmax=Tmax,
        linewidth=0,
        antialiased=True,
    )
    ax2.set_title(f"Con pulso ({pulse_name})")
    ax2.set_xlabel("Tiempo [s]")
    ax2.set_ylabel("Espesor z [m]")
    ax2.set_zlabel("Temperatura [K]")

    # Barra de color común
    cbar = fig.colorbar(surf2, shrink=0.6)
    cbar.set_label("Temperatura [K]")

    plt.show()
    
    