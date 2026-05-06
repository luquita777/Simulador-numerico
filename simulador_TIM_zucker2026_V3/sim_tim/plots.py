"""
plots.py — Publication-quality figures for the Zucker 2026 contest
Intelligent TIM Simulator (Corrected Version)
All figures carry analytical reference curves and correction annotations.
"""

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.patches import FancyArrowPatch
import os, sys

sys.path.insert(0, os.path.dirname(__file__))
import config as C
import material as M
import heat_solver as HS
from pulses import sinusoidal, square, dc, no_pulse

# ── Global style ───────────────────────────────────────────────────────────
plt.rcParams.update({
    "font.family":      "serif",
    "font.serif":       ["DejaVu Serif"],
    "font.size":        10,
    "axes.titlesize":   11,
    "axes.labelsize":   10,
    "legend.fontsize":  9,
    "xtick.direction":  "in",
    "ytick.direction":  "in",
    "axes.grid":        True,
    "grid.alpha":       0.3,
    "lines.linewidth":  1.8,
    "figure.dpi":       150,
})

COLORS = {
    "E":      "#1f77b4",   # blue
    "T":      "#d62728",   # red
    "xi":     "#9467bd",   # purple
    "ref":    "#2ca02c",   # green  (analytical reference)
    "no_p":   "#7f7f7f",   # grey   (no-pulse baseline)
    "delta":  "#ff7f0e",   # orange
}

OUT = "/mnt/user-data/outputs/figures_TIM"
os.makedirs(OUT, exist_ok=True)


# ══════════════════════════════════════════════════════════════════════════
# FIG 1 — Sinusoidal pulse: temporal response + analytical overlay
# ══════════════════════════════════════════════════════════════════════════
def fig1_sinusoidal_temporal():
    t, E, xi, T   = HS.simulate(sinusoidal)
    T_ref          = HS.analytical_no_pulse(t)   # correction §5
    t0, E0n, xi0, T0_sim = HS.simulate(no_pulse)

    fig, axes = plt.subplots(3, 1, figsize=(8, 7), sharex=True)
    fig.suptitle(
        "Fig. 1 — Temporal Response to Sinusoidal Pulse\n"
        r"$f=5\,\mathrm{Hz}$, $E_0=1.5\,\mathrm{V/m}$  "
        "(Corrected model: separated $\\alpha_{\\rm reord}$, $\\beta_{\\rm Joule}$)",
        fontsize=10, y=0.99)

    # E(t)
    axes[0].plot(t, E, color=COLORS["E"], label=r"$E(t)$ – sinusoidal pulse")
    axes[0].axhline(0, color="k", lw=0.6, ls="--")
    axes[0].set_ylabel(r"$E(t)$  [V/m]")
    axes[0].legend(loc="upper right")

    # ξ(t)
    axes[1].plot(t, xi,   color=COLORS["xi"],  label=r"$\xi(t)$ – reordering (simulation)")
    axes[1].axhline(1.0,  color=COLORS["ref"], lw=1, ls="--",
                    label=r"$\xi=1$ (fully reordered)")
    axes[1].axhline(C.XI_0, color=COLORS["no_p"], lw=1, ls=":",
                    label=r"$\xi_0$ (initial, degraded)")
    axes[1].set_ylabel(r"$\xi(t)$  [–]")
    axes[1].set_ylim(-0.05, 1.1)
    axes[1].legend(loc="center right")

    # T(t) with analytical reference
    axes[2].plot(t, T,     color=COLORS["T"],   label=r"$T(t)$ – simulation (with pulse)")
    axes[2].plot(t, T0_sim, color=COLORS["no_p"], ls="--",
                 label=r"$T(t)$ – simulation (no pulse)")
    axes[2].plot(t, T_ref,  color=COLORS["ref"], ls=":",  lw=2.2,
                 label=r"$T_{\rm analytical}$ ($E=0$, $\xi=\xi_0$)  [correction §5]")
    # annotate steady-state
    T_ss = M.T_steady_state(C.E0)
    axes[2].axhline(T_ss, color=COLORS["delta"], ls="-.", lw=1,
                    label=fr"$T_{{ss}}={T_ss:.1f}$ K (analytical, $E=E_0$)")
    axes[2].set_ylabel(r"$T(t)$  [K]")
    axes[2].set_xlabel(r"Time  [s]")
    axes[2].legend(loc="lower right", fontsize=8)

    # Annotation note
    axes[2].text(0.01, 0.03,
        "Analytical curve validates model consistency (correction §5).",
        transform=axes[2].transAxes, fontsize=7.5, color="dimgray",
        style="italic")

    fig.tight_layout()
    path = f"{OUT}/fig1_sinusoidal_temporal.pdf"
    fig.savefig(path, bbox_inches="tight")
    fig.savefig(path.replace(".pdf", ".png"), bbox_inches="tight")
    plt.close(fig)
    print(f"  ✓  Saved {path}")
    return path


# ══════════════════════════════════════════════════════════════════════════
# FIG 2 — Square pulse: temporal response
# ══════════════════════════════════════════════════════════════════════════
def fig2_square_temporal():
    t, E, xi, T   = HS.simulate(square)
    T_ref          = HS.analytical_no_pulse(t)
    t0, _, xi0, T0 = HS.simulate(no_pulse)

    fig, axes = plt.subplots(3, 1, figsize=(8, 7), sharex=True)
    fig.suptitle(
        "Fig. 2 — Temporal Response to Square Pulse\n"
        r"$f=5\,\mathrm{Hz}$, $E_0=1.5\,\mathrm{V/m}$",
        fontsize=10, y=0.99)

    axes[0].plot(t, E,  color=COLORS["E"],  label=r"$E(t)$ – square pulse")
    axes[0].axhline(0, color="k", lw=0.6, ls="--")
    axes[0].set_ylabel(r"$E(t)$  [V/m]")
    axes[0].legend(loc="upper right")

    axes[1].plot(t, xi,  color=COLORS["xi"],  label=r"$\xi(t)$ – reordering")
    axes[1].axhline(1.0, color=COLORS["ref"], lw=1, ls="--", label=r"$\xi=1$")
    axes[1].set_ylabel(r"$\xi(t)$  [–]")
    axes[1].set_ylim(-0.05, 1.1)
    axes[1].legend(loc="center right")

    axes[2].plot(t, T,    color=COLORS["T"],    label=r"$T(t)$ – with square pulse")
    axes[2].plot(t, T0,   color=COLORS["no_p"], ls="--", label=r"$T(t)$ – no pulse")
    axes[2].plot(t, T_ref, color=COLORS["ref"], ls=":",  lw=2.2,
                 label=r"$T_{\rm analytical}$ ($E=0$, correction §5)")
    axes[2].set_ylabel(r"$T(t)$  [K]")
    axes[2].set_xlabel(r"Time  [s]")
    axes[2].legend(loc="lower right", fontsize=8)

    fig.tight_layout()
    path = f"{OUT}/fig2_square_temporal.pdf"
    fig.savefig(path, bbox_inches="tight")
    fig.savefig(path.replace(".pdf", ".png"), bbox_inches="tight")
    plt.close(fig)
    print(f"  ✓  Saved {path}")
    return path


# ══════════════════════════════════════════════════════════════════════════
# FIG 3 — 2-D spatio-temporal maps: sinusoidal
# ══════════════════════════════════════════════════════════════════════════
def fig3_spatial_maps_sin():
    t, z, T_pulse = HS.simulate_spatial(sinusoidal)
    _, _,  T_base  = HS.simulate_spatial(no_pulse)
    dT = T_pulse - T_base

    fig, axes = plt.subplots(1, 3, figsize=(12, 4.5))
    fig.suptitle(
        "Fig. 3 — Spatio-temporal Temperature Maps  (Sinusoidal Pulse)\n"
        r"$T(z,t)$: without pulse | with pulse | $\Delta T = T_{\rm pulse} - T_{\rm base}$",
        fontsize=10)

    zm = z * 1e3   # mm

    # no pulse
    im0 = axes[0].pcolormesh(t, zm, T_base,  cmap="hot",    shading="auto")
    axes[0].set_title("Without Pulse")
    axes[0].set_xlabel("Time [s]"); axes[0].set_ylabel("z [mm]")
    fig.colorbar(im0, ax=axes[0], label="T [K]")

    # with pulse
    im1 = axes[1].pcolormesh(t, zm, T_pulse, cmap="hot",    shading="auto")
    axes[1].set_title("With Sinusoidal Pulse")
    axes[1].set_xlabel("Time [s]")
    fig.colorbar(im1, ax=axes[1], label="T [K]")

    # ΔT
    vmax = np.percentile(np.abs(dT), 99)
    im2 = axes[2].pcolormesh(t, zm, dT,      cmap="RdBu_r", shading="auto",
                              vmin=-vmax, vmax=vmax)
    axes[2].set_title(r"$\Delta T = T_{\rm pulse} - T_{\rm base}$")
    axes[2].set_xlabel("Time [s]")
    fig.colorbar(im2, ax=axes[2], label="ΔT [K]")

    fig.tight_layout()
    path = f"{OUT}/fig3_spatial_sinusoidal.pdf"
    fig.savefig(path, bbox_inches="tight")
    fig.savefig(path.replace(".pdf", ".png"), bbox_inches="tight")
    plt.close(fig)
    print(f"  ✓  Saved {path}")
    return path


# ══════════════════════════════════════════════════════════════════════════
# FIG 4 — 2-D spatio-temporal maps: square
# ══════════════════════════════════════════════════════════════════════════
def fig4_spatial_maps_sq():
    t, z, T_pulse = HS.simulate_spatial(square)
    _, _,  T_base  = HS.simulate_spatial(no_pulse)
    dT = T_pulse - T_base

    fig, axes = plt.subplots(1, 3, figsize=(12, 4.5))
    fig.suptitle(
        "Fig. 4 — Spatio-temporal Temperature Maps  (Square Pulse)",
        fontsize=10)
    zm = z * 1e3

    im0 = axes[0].pcolormesh(t, zm, T_base,  cmap="hot",    shading="auto")
    axes[0].set_title("Without Pulse"); axes[0].set_xlabel("Time [s]"); axes[0].set_ylabel("z [mm]")
    fig.colorbar(im0, ax=axes[0], label="T [K]")

    im1 = axes[1].pcolormesh(t, zm, T_pulse, cmap="hot",    shading="auto")
    axes[1].set_title("With Square Pulse"); axes[1].set_xlabel("Time [s]")
    fig.colorbar(im1, ax=axes[1], label="T [K]")

    vmax = np.percentile(np.abs(dT), 99)
    im2 = axes[2].pcolormesh(t, zm, dT,      cmap="RdBu_r", shading="auto",
                              vmin=-vmax, vmax=vmax)
    axes[2].set_title(r"$\Delta T$"); axes[2].set_xlabel("Time [s]")
    fig.colorbar(im2, ax=axes[2], label="ΔT [K]")

    fig.tight_layout()
    path = f"{OUT}/fig4_spatial_square.pdf"
    fig.savefig(path, bbox_inches="tight")
    fig.savefig(path.replace(".pdf", ".png"), bbox_inches="tight")
    plt.close(fig)
    print(f"  ✓  Saved {path}")
    return path


# ══════════════════════════════════════════════════════════════════════════
# FIG 5 — 3-D surface T(z,t): sinusoidal vs. no-pulse
# ══════════════════════════════════════════════════════════════════════════
def fig5_3d_sinusoidal():
    t, z, T_pulse = HS.simulate_spatial(sinusoidal)
    _, _,  T_base  = HS.simulate_spatial(no_pulse)

    # Downsample for 3-D plot clarity
    step_t = max(1, len(t) // 80)
    step_z = max(1, len(z) // 25)
    tt = t[::step_t]; zz = z[::step_z] * 1e3
    Tp = T_pulse[::step_z, :][:, ::step_t]
    Tb = T_base[::step_z,  :][:, ::step_t]
    TT, ZZ = np.meshgrid(tt, zz)

    fig = plt.figure(figsize=(12, 5))
    fig.suptitle("Fig. 5 — 3-D Surface $T(z,t)$: Passive vs. Active TIM (Sinusoidal Pulse)",
                 fontsize=10)

    ax1 = fig.add_subplot(121, projection="3d")
    ax1.plot_surface(TT, ZZ, Tb, cmap="viridis", alpha=0.85)
    ax1.set_title("Without pulse"); ax1.set_xlabel("t [s]")
    ax1.set_ylabel("z [mm]"); ax1.set_zlabel("T [K]")

    ax2 = fig.add_subplot(122, projection="3d")
    ax2.plot_surface(TT, ZZ, Tp, cmap="inferno", alpha=0.85)
    ax2.set_title("With sinusoidal pulse"); ax2.set_xlabel("t [s]")
    ax2.set_ylabel("z [mm]"); ax2.set_zlabel("T [K]")

    fig.tight_layout()
    path = f"{OUT}/fig5_3d_sinusoidal.pdf"
    fig.savefig(path, bbox_inches="tight")
    fig.savefig(path.replace(".pdf", ".png"), bbox_inches="tight")
    plt.close(fig)
    print(f"  ✓  Saved {path}")
    return path


# ══════════════════════════════════════════════════════════════════════════
# FIG 6 — 3-D surface: square pulse
# ══════════════════════════════════════════════════════════════════════════
def fig6_3d_square():
    t, z, T_pulse = HS.simulate_spatial(square)
    _, _,  T_base  = HS.simulate_spatial(no_pulse)

    step_t = max(1, len(t) // 80)
    step_z = max(1, len(z) // 25)
    tt = t[::step_t]; zz = z[::step_z] * 1e3
    Tp = T_pulse[::step_z, :][:, ::step_t]
    Tb = T_base[::step_z,  :][:, ::step_t]
    TT, ZZ = np.meshgrid(tt, zz)

    fig = plt.figure(figsize=(12, 5))
    fig.suptitle("Fig. 6 — 3-D Surface $T(z,t)$: Passive vs. Active TIM (Square Pulse)",
                 fontsize=10)

    ax1 = fig.add_subplot(121, projection="3d")
    ax1.plot_surface(TT, ZZ, Tb, cmap="viridis", alpha=0.85)
    ax1.set_title("Without pulse"); ax1.set_xlabel("t [s]")
    ax1.set_ylabel("z [mm]"); ax1.set_zlabel("T [K]")

    ax2 = fig.add_subplot(122, projection="3d")
    ax2.plot_surface(TT, ZZ, Tp, cmap="plasma", alpha=0.85)
    ax2.set_title("With square pulse"); ax2.set_xlabel("t [s]")
    ax2.set_ylabel("z [mm]"); ax2.set_zlabel("T [K]")

    fig.tight_layout()
    path = f"{OUT}/fig6_3d_square.pdf"
    fig.savefig(path, bbox_inches="tight")
    fig.savefig(path.replace(".pdf", ".png"), bbox_inches="tight")
    plt.close(fig)
    print(f"  ✓  Saved {path}")
    return path


# ══════════════════════════════════════════════════════════════════════════
# FIG 7 — Parametric sensitivity study (correction §6 table → figure)
# ══════════════════════════════════════════════════════════════════════════
def fig7_parametric_study():
    rows = HS.parametric_sweep()
    alphas  = [r["alpha_reord"] for r in rows]
    xi_sats = [r["xi_sat"]      for r in rows]
    dT_maxs = [r["dT_max_pct"]  for r in rows]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4.5))
    fig.suptitle(
        "Fig. 7 — Parametric Sensitivity Study: varying $\\alpha_{\\rm reord}$\n"
        "(Correction §6 — replaces table with systematic numerical exploration)",
        fontsize=10)

    # ξ_sat vs α
    ax1.plot(alphas, xi_sats, "o-", color=COLORS["xi"], markersize=8, lw=2)
    for a, x in zip(alphas, xi_sats):
        ax1.annotate(f"{x:.3f}", (a, x), textcoords="offset points",
                     xytext=(5, 6), fontsize=8)
    ax1.set_xlabel(r"$\alpha_{\rm reord}$  [1/(V/m·s)]")
    ax1.set_ylabel(r"$\xi_{\rm sat}$  (at $t=2\,\mathrm{s}$)  [–]")
    ax1.set_title(r"Saturation reordering $\xi_{\rm sat}$ vs $\alpha_{\rm reord}$")
    ax1.set_ylim(0, 1.05)

    # ΔT_max% vs α
    ax2.bar(alphas, dT_maxs, width=0.08, color=COLORS["delta"], edgecolor="k", alpha=0.8)
    for a, d in zip(alphas, dT_maxs):
        ax2.text(a, d + 0.05, f"{d:.1f}%", ha="center", fontsize=8)
    ax2.set_xlabel(r"$\alpha_{\rm reord}$  [1/(V/m·s)]")
    ax2.set_ylabel(r"$\Delta T_{\rm max}$ relative to no-pulse  [%]")
    ax2.set_title(r"Max. relative temperature change vs $\alpha_{\rm reord}$")

    # Annotation
    fig.text(0.5, 0.01,
        "These values are generated by the illustrative numerical model. "
        "They do not predict real material performance.",
        ha="center", fontsize=8, color="dimgray", style="italic")

    fig.tight_layout(rect=[0, 0.06, 1, 1])
    path = f"{OUT}/fig7_parametric_study.pdf"
    fig.savefig(path, bbox_inches="tight")
    fig.savefig(path.replace(".pdf", ".png"), bbox_inches="tight")
    plt.close(fig)
    print(f"  ✓  Saved {path}")
    return path


# ══════════════════════════════════════════════════════════════════════════
# FIG 8 — Steady-state verification (correction §5)
# ══════════════════════════════════════════════════════════════════════════
def fig8_steady_state_verification():
    """
    Verify: T(t→∞) matches analytical T_ss for DC pulse.
    Also shows T_ss for E=0 (passive reference).
    """
    t, E, xi, T_dc   = HS.simulate(dc)
    t0, _, xi0, T_np  = HS.simulate(no_pulse)
    T_ref_np           = HS.analytical_no_pulse(t)

    T_ss_dc = M.T_steady_state(C.E0)
    T_ss_np = M.T_steady_state(0.0)

    fig, axes = plt.subplots(2, 1, figsize=(8, 6), sharex=True)
    fig.suptitle(
        "Fig. 8 — Steady-State Verification (Correction §5)\n"
        r"DC pulse vs. no pulse: numerical $T(t)$ vs. analytical $T_{ss}$",
        fontsize=10)

    # T(t) comparison
    axes[0].plot(t, T_dc,   color=COLORS["T"],    label=r"$T(t)$ – DC pulse (simulation)")
    axes[0].plot(t, T_np,   color=COLORS["no_p"], ls="--",
                 label=r"$T(t)$ – no pulse (simulation)")
    axes[0].plot(t, T_ref_np, color=COLORS["ref"], ls=":", lw=2.2,
                 label=r"$T_{\rm analytical}(t)$ – no pulse, $E=0$")
    axes[0].axhline(T_ss_dc, color=COLORS["delta"], ls="-.", lw=1.4,
                    label=fr"$T_{{ss}}^{{DC}}={T_ss_dc:.2f}$ K (analytical)")
    axes[0].axhline(T_ss_np, color=COLORS["no_p"], ls="-.", lw=1.2,
                    label=fr"$T_{{ss}}^{{0}}={T_ss_np:.2f}$ K (analytical)")
    axes[0].set_ylabel("T  [K]")
    axes[0].legend(fontsize=8, loc="center right")

    # ξ(t) for DC
    axes[1].plot(t, xi,  color=COLORS["xi"], label=r"$\xi(t)$ – DC pulse")
    axes[1].plot(t, xi0, color=COLORS["no_p"], ls="--", label=r"$\xi(t)$ – no pulse")
    axes[1].set_ylabel(r"$\xi(t)$  [–]")
    axes[1].set_xlabel("Time  [s]")
    axes[1].legend(fontsize=8)
    axes[1].set_ylim(-0.05, 1.1)

    fig.text(0.5, 0.01,
        "Model consistency check: numerical solution converges to analytical steady-state.",
        ha="center", fontsize=8, color="dimgray", style="italic")

    fig.tight_layout(rect=[0, 0.05, 1, 1])
    path = f"{OUT}/fig8_steady_state_verification.pdf"
    fig.savefig(path, bbox_inches="tight")
    fig.savefig(path.replace(".pdf", ".png"), bbox_inches="tight")
    plt.close(fig)
    print(f"  ✓  Saved {path}")
    return path


# ══════════════════════════════════════════════════════════════════════════
# FIG 9 — k_eff(ξ) constitutive relationship
# ══════════════════════════════════════════════════════════════════════════
def fig9_keff_constitutive():
    xi_vals  = np.linspace(0, 1, 200)
    k_vals   = np.array([M.k_eff(x) for x in xi_vals])

    fig, ax = plt.subplots(figsize=(6, 4))
    ax.plot(xi_vals, k_vals, color=COLORS["T"], lw=2.5)
    ax.axvline(C.XI_0, color=COLORS["xi"], ls="--", lw=1.5,
               label=fr"$\xi_0={C.XI_0}$ (initial, degraded)")
    ax.axvline(1.0,    color=COLORS["ref"], ls="--", lw=1.5,
               label=r"$\xi=1$ (fully reordered)")
    ax.axhline(C.K0,   color="gray", ls=":", lw=1, label=fr"$k_0={C.K0}$ W/(m·K)")
    ax.axhline(C.K_MAX, color="gray", ls="-.", lw=1, label=fr"$k_{{max}}={C.K_MAX}$ W/(m·K)")
    ax.fill_between(xi_vals, C.K0, k_vals, alpha=0.15, color=COLORS["T"])
    ax.set_xlabel(r"Reordering variable $\xi$  [–]")
    ax.set_ylabel(r"$k_{\rm eff}(\xi)$  [W/(m·K)]")
    ax.set_title(
        r"Fig. 9 — Linear Mixing Rule: $k_{\rm eff}(\xi) = k_0 + (k_{\max}-k_0)\,\xi$"
        "\n(Correction §2 — constitutive relationship)",
        fontsize=10)
    ax.legend(fontsize=8)

    fig.tight_layout()
    path = f"{OUT}/fig9_keff_constitutive.pdf"
    fig.savefig(path, bbox_inches="tight")
    fig.savefig(path.replace(".pdf", ".png"), bbox_inches="tight")
    plt.close(fig)
    print(f"  ✓  Saved {path}")
    return path


# ══════════════════════════════════════════════════════════════════════════
# FIG 10 — Integrated dashboard (all pulse types overlay)
# ══════════════════════════════════════════════════════════════════════════
def fig10_dashboard():
    results = {}
    for name, fn in [("Sinusoidal", sinusoidal), ("Square", square),
                     ("DC", dc), ("No pulse", no_pulse)]:
        t, E, xi, T = HS.simulate(fn)
        results[name] = (t, E, xi, T)

    T_analytical = HS.analytical_no_pulse(t)

    palette = {"Sinusoidal": "#1f77b4", "Square": "#d62728",
               "DC": "#ff7f0e", "No pulse": "#7f7f7f"}

    fig = plt.figure(figsize=(12, 8))
    gs  = gridspec.GridSpec(2, 2, figure=fig, hspace=0.4, wspace=0.35)

    ax_xi = fig.add_subplot(gs[0, 0])
    ax_T  = fig.add_subplot(gs[0, 1])
    ax_E  = fig.add_subplot(gs[1, 0])
    ax_k  = fig.add_subplot(gs[1, 1])

    for name, (t, E, xi, T) in results.items():
        c = palette[name]
        ls = "--" if name == "No pulse" else "-"
        ax_xi.plot(t, xi, color=c, ls=ls, label=name)
        ax_T.plot( t, T,  color=c, ls=ls, label=name)

    # Analytical on T plot
    ax_T.plot(t, T_analytical, color=COLORS["ref"], ls=":", lw=2.5,
              label=r"Analytical ($E=0$, correction §5)")

    # E(t) for sin and square
    t_s, E_s, _, _ = results["Sinusoidal"]
    t_q, E_q, _, _ = results["Square"]
    ax_E.plot(t_s, E_s, color=palette["Sinusoidal"], label="Sinusoidal")
    ax_E.plot(t_q, E_q, color=palette["Square"],     label="Square", alpha=0.7)
    ax_E.axhline(C.E0,  color=palette["DC"],      ls="-.", lw=1.5, label="DC")
    ax_E.axhline(0,     color=palette["No pulse"], ls="--", lw=1,   label="No pulse")

    # k_eff(ξ)
    xi_v = np.linspace(0, 1, 200)
    k_v  = [M.k_eff(x) for x in xi_v]
    ax_k.plot(xi_v, k_v, color=COLORS["T"], lw=2.5)
    ax_k.set_xlabel(r"$\xi$  [–]"); ax_k.set_ylabel(r"$k_{\rm eff}$  [W/(m·K)]")
    ax_k.set_title(r"Constitutive: $k_{\rm eff}(\xi)$")

    ax_xi.set_xlabel("t [s]"); ax_xi.set_ylabel(r"$\xi(t)$");  ax_xi.set_title("Reordering")
    ax_T.set_xlabel("t [s]");  ax_T.set_ylabel("T [K]");       ax_T.set_title("Temperature")
    ax_E.set_xlabel("t [s]");  ax_E.set_ylabel("E [V/m]");     ax_E.set_title("Applied Field")
    ax_xi.legend(fontsize=8); ax_T.legend(fontsize=7.5); ax_E.legend(fontsize=8)

    fig.suptitle(
        "Fig. 10 — Integrated Dashboard: All Pulse Types Comparison\n"
        "Corrected model — Myron Zucker 2026 / ECTC Student Challenge",
        fontsize=11, fontweight="bold")

    path = f"{OUT}/fig10_dashboard.pdf"
    fig.savefig(path, bbox_inches="tight")
    fig.savefig(path.replace(".pdf", ".png"), bbox_inches="tight")
    plt.close(fig)
    print(f"  ✓  Saved {path}")
    return path
