"""
main.py — Entry point for the corrected Intelligent TIM Simulator
Myron Zucker Undergraduate Student Design Contest 2026
Universidad Distrital Francisco José de Caldas, Bogotá, Colombia

Applies all corrections from peer-review response document:
  §2  Separate α_reord and β_Joule; k_eff(ξ) mixing rule
  §5  Analytical reference curves (steady-state verification)
  §6  Parametric sensitivity study (table + figure)

Usage:
  python main.py
"""

import os, sys, time
sys.path.insert(0, os.path.dirname(__file__))

import numpy as np
import heat_solver as HS
import plots as P

BANNER = """
╔══════════════════════════════════════════════════════════════════╗
║   Intelligent Self-Healing TIM — Corrected Numerical Simulator  ║
║   Myron Zucker Undergraduate Design Contest 2026                 ║
║   IEEE Industry Applications Society                             ║
║   Universidad Distrital Francisco José de Caldas                 ║
╠══════════════════════════════════════════════════════════════════╣
║  Corrections applied (peer-review response):                     ║
║  • §2  Separated α_reord / β_Joule coefficients                  ║
║  • §2  k_eff(ξ) linear mixing rule                               ║
║  • §5  Analytical steady-state overlay on every T(t) plot        ║
║  • §6  Parametric sweep table (α_reord vs ξ_sat vs ΔT_max)      ║
╚══════════════════════════════════════════════════════════════════╝
"""

def print_parametric_table(rows):
    print("\n  ┌─────────────────────────────────────────────────────┐")
    print(  "  │  Table: Parametric Sensitivity (Correction §6)      │")
    print(  "  ├───────────────┬──────────────┬──────────────────────┤")
    print(  "  │  α_reord      │  ξ_sat       │  ΔT_max [%]          │")
    print(  "  ├───────────────┼──────────────┼──────────────────────┤")
    for r in rows:
        print(f"  │  {r['alpha_reord']:<13.2f}│  {r['xi_sat']:<12.3f}│  {r['dT_max_pct']:<20.2f}│")
    print(  "  └───────────────┴──────────────┴──────────────────────┘\n")


def main():
    print(BANNER)
    t0 = time.time()

    print("► Running simulations and generating figures...\n")

    funcs = [
        ("Fig. 1 — Sinusoidal temporal + analytical",     P.fig1_sinusoidal_temporal),
        ("Fig. 2 — Square temporal + analytical",         P.fig2_square_temporal),
        ("Fig. 3 — 2-D spatial maps: sinusoidal",         P.fig3_spatial_maps_sin),
        ("Fig. 4 — 2-D spatial maps: square",             P.fig4_spatial_maps_sq),
        ("Fig. 5 — 3-D surface: sinusoidal",              P.fig5_3d_sinusoidal),
        ("Fig. 6 — 3-D surface: square",                  P.fig6_3d_square),
        ("Fig. 7 — Parametric sensitivity study",         P.fig7_parametric_study),
        ("Fig. 8 — Steady-state verification",            P.fig8_steady_state_verification),
        ("Fig. 9 — k_eff constitutive relationship",      P.fig9_keff_constitutive),
        ("Fig. 10 — Integrated dashboard",                P.fig10_dashboard),
    ]

    paths = []
    for label, fn in funcs:
        print(f"  → {label}")
        try:
            p = fn()
            paths.append(p)
        except Exception as e:
            print(f"     ✗ ERROR: {e}")

    # Parametric table (text)
    rows = HS.parametric_sweep()
    print_parametric_table(rows)

    elapsed = time.time() - t0
    print(f"\n✓ All figures saved to: /mnt/user-data/outputs/figures_TIM/")
    print(f"  Total time: {elapsed:.1f} s")
    print(f"  Files generated: {len(paths)} PDF + {len(paths)} PNG\n")

    return paths


if __name__ == "__main__":
    main()
