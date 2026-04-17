# Simulador TIM Activo — ECTC 2026

Simulador fenomenológico mejorado de un **Thermal Interface Material (TIM) activo**
basado en nanocompuestos PVDF/grafeno/NiTi con control termoeléctrico in-situ.

## Instalación

```bash
pip install numpy matplotlib
python app.py
```

> **Nota:** tkinter viene incluido con la instalación estándar de Python (≥ 3.8).
> En Linux puede requerirse: `sudo apt-get install python3-tk`

## Modelo físico (mejoras respecto al paper original)

| Componente | Paper (original) | Este simulador |
|---|---|---|
| Dinámica ξ | `β\|E\|(1-ξ)` (simple) | Equilibrio Hill `(ξ_eq−ξ)/τᵣ` |
| ξ_eq | — | `\|E\|ⁿ / (Eᶜⁿ + \|E\|ⁿ)` |
| Temperatura | ODE lumped | PDE calor 1D + solver DF |
| α_eff | no usado | `α₀(1 + γξ)` en cada paso |

## Archivos

```
app.py          ← GUI principal (ejecutar este)
config.py       ← Parámetros físicos
pulses.py       ← Generadores de pulso (sin, square, DC, triangular)
material.py     ← Modelo constitutivo del material
heat_solver.py  ← Solver PDE de calor (diferencias finitas)
simulation.py   ← Núcleo de simulación
requirements.txt
```

## Funciones de la GUI

- **4 tipos de pulso:** senoidal, cuadrado, DC, triangular
- **Sliders en tiempo real** para todos los parámetros físicos
- **6 gráficas:** T_medio(t), ξ(t), E(t), α_eff(t), mapa 2D T(z,t), superficie 3D
- **Exportar CSV** con los resultados de la simulación
- **Guardar figura** en PNG o PDF
- **Barra de estado** con métricas al finalizar

## Citar

> Jaramillo L., Arenas S., Hernández M. — *Conceptual Proposal for Intelligent TIM
> and Exploratory Simulation of Active Thermal Control for High-Density AI Processors*,
> ECTC 2026 Student Challenge, Universidad Distrital Francisco José de Caldas.
