# ============================================================
#  app.py  —  GUI principal: Simulador TIM Activo (ECTC 2026)
#  tkinter + matplotlib embebido
#  Ejecutar: python app.py
# ============================================================
import tkinter as tk
from tkinter import ttk, messagebox
import threading
import numpy as np
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.gridspec import GridSpec
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable

import config
import simulation


# ────────────────────────────────────────────────────────────
#  Paleta y estilo
# ────────────────────────────────────────────────────────────
BG      = "#f5f5f5"
PANEL   = "#ffffff"
ACCENT  = "#1a73e8"
TEXT    = "#202124"
MUTED   = "#5f6368"
SUCCESS = "#1e8e3e"
WARN    = "#e37400"

plt.rcParams.update({
    "axes.spines.top":    False,
    "axes.spines.right":  False,
    "axes.grid":          True,
    "grid.alpha":         0.25,
    "grid.linestyle":     "--",
    "font.size":          9,
    "axes.titlesize":     10,
    "axes.labelsize":     9,
})

INFERNO_STOPS = [
    (0.00, (0,   0,   4  )),
    (0.13, (40,  11,  84 )),
    (0.25, (101, 21,  110)),
    (0.38, (159, 42,  99 )),
    (0.50, (212, 72,  66 )),
    (0.63, (245, 125, 21 )),
    (0.75, (250, 193, 39 )),
    (1.00, (252, 255, 164)),
]


def inferno_rgb(t):
    t = max(0.0, min(1.0, t))
    for i in range(len(INFERNO_STOPS) - 1):
        t0, c0 = INFERNO_STOPS[i]
        t1, c1 = INFERNO_STOPS[i + 1]
        if t0 <= t <= t1:
            f = (t - t0) / (t1 - t0)
            return tuple(int(c0[j] + f * (c1[j] - c0[j])) / 255 for j in range(3))
    return (1, 1, 1)


def inferno_cmap():
    from matplotlib.colors import LinearSegmentedColormap
    stops = [s[0] for s in INFERNO_STOPS]
    colors = [tuple(c / 255 for c in s[1]) for s in INFERNO_STOPS]
    cmap_data = list(zip(stops, colors))
    return LinearSegmentedColormap.from_list("inferno_custom", cmap_data)

CMAP = inferno_cmap()


# ────────────────────────────────────────────────────────────
#  Ventana principal
# ────────────────────────────────────────────────────────────
class TIMApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Simulador TIM Activo — ECTC 2026")
        self.configure(bg=BG)
        self.resizable(True, True)
        self.geometry("1280x800")

        self._results = None
        self._busy    = False

        self._build_menu()
        self._build_ui()
        self._on_pulse_change()   # estado inicial de widgets

    # ── Menú ──────────────────────────────────────────────
    def _build_menu(self):
        menubar = tk.Menu(self)
        m_file  = tk.Menu(menubar, tearoff=0)
        m_file.add_command(label="Exportar resultados CSV…", command=self._export_csv)
        m_file.add_command(label="Guardar figura…",          command=self._save_figure)
        m_file.add_separator()
        m_file.add_command(label="Salir", command=self.destroy)
        menubar.add_cascade(label="Archivo", menu=m_file)

        m_help = tk.Menu(menubar, tearoff=0)
        m_help.add_command(label="Acerca de…", command=self._about)
        menubar.add_cascade(label="Ayuda", menu=m_help)
        self.config(menu=menubar)

    # ── Layout principal ──────────────────────────────────
    def _build_ui(self):
        # ── Frame izquierdo (controles) ──
        self._ctrl = ttk.Frame(self, width=260)
        self._ctrl.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)
        self._ctrl.pack_propagate(False)
        self._build_controls(self._ctrl)

        # ── Separador ──
        ttk.Separator(self, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, pady=8)

        # ── Frame derecho (gráficas) ──
        right = ttk.Frame(self)
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=8, pady=8)
        self._build_plots(right)

        # ── Barra de estado ──
        self._status = tk.StringVar(value="Listo — presione Simular para comenzar.")
        bar = tk.Label(self, textvariable=self._status, anchor="w",
                       bg="#e8eaed", fg=MUTED, font=("Helvetica", 8), padx=6)
        bar.pack(side=tk.BOTTOM, fill=tk.X)

    # ── Panel de controles ────────────────────────────────
    def _build_controls(self, parent):
        style = ttk.Style()
        style.configure("Section.TLabel", font=("Helvetica", 9, "bold"), foreground=ACCENT)
        style.configure("Muted.TLabel",   font=("Helvetica", 8),         foreground=MUTED)
        style.configure("Big.TButton",    font=("Helvetica", 10, "bold"))

        def section(text):
            ttk.Separator(parent).pack(fill=tk.X, pady=(10, 2))
            ttk.Label(parent, text=text, style="Section.TLabel").pack(anchor="w")

        def slider_row(parent, label, var, from_, to, resolution=0.1, fmt=".1f"):
            row = ttk.Frame(parent)
            row.pack(fill=tk.X, pady=2)
            ttk.Label(row, text=label, width=16, anchor="w").pack(side=tk.LEFT)
            val_lbl = ttk.Label(row, width=6, anchor="e")
            val_lbl.pack(side=tk.RIGHT)

            def update(_=None):
                val_lbl.config(text=f"{var.get():{fmt}}")
            var.trace_add("write", update)

            s = ttk.Scale(row, variable=var, from_=from_, to=to, orient=tk.HORIZONTAL)
            s.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=4)
            update()
            return s

        # ── Pulso ──
        section("Tipo de pulso")
        self._pulse_var = tk.StringVar(value="Senoidal")
        pulse_frame = ttk.Frame(parent)
        pulse_frame.pack(fill=tk.X, pady=4)
        for p in ["Senoidal", "Cuadrado", "DC", "Triangular"]:
            ttk.Radiobutton(pulse_frame, text=p, variable=self._pulse_var,
                            value=p, command=self._on_pulse_change).pack(side=tk.LEFT, padx=2)

        section("Parámetros del pulso")
        self._E0   = tk.DoubleVar(value=1.5)
        self._freq = tk.DoubleVar(value=5.0)
        slider_row(parent, "E₀ (V/m)", self._E0,   0.5, 3.0, 0.1)
        self._freq_row = ttk.Frame(parent)
        self._freq_row.pack(fill=tk.X, pady=2)
        ttk.Label(self._freq_row, text="f (Hz)", width=16, anchor="w").pack(side=tk.LEFT)
        self._freq_lbl = ttk.Label(self._freq_row, width=6, anchor="e")
        self._freq_lbl.pack(side=tk.RIGHT)
        self._freq.trace_add("write", lambda *_: self._freq_lbl.config(text=f"{self._freq.get():.0f}"))
        ttk.Scale(self._freq_row, variable=self._freq, from_=1, to=20,
                  orient=tk.HORIZONTAL).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=4)
        self._freq_lbl.config(text="5")

        section("Material (PVDF / grafeno / NiTi)")
        self._gamma  = tk.DoubleVar(value=config.gamma)
        self._tau_r  = tk.DoubleVar(value=config.tau_r)
        self._E_c    = tk.DoubleVar(value=config.E_c)
        self._n_ord  = tk.IntVar(value=config.n_order)
        slider_row(parent, "γ coupling",  self._gamma, 0.3, 4.0, 0.1)
        slider_row(parent, "τᵣ (s)",      self._tau_r, 0.05, 1.0, 0.05)
        slider_row(parent, "Eᶜ (V/m)",   self._E_c,   0.3, 3.0, 0.1)
        slider_row(parent, "n orden Hill",self._n_ord,  1,   5,   1, ".0f")

        section("Condiciones de contorno")
        self._T_hot  = tk.DoubleVar(value=config.T_hot)
        self._T_cold = tk.DoubleVar(value=config.T_cold)
        slider_row(parent, "T_chip (K)",  self._T_hot,  310, 420, 5, ".0f")
        slider_row(parent, "T_sink (K)",  self._T_cold, 280, 320, 5, ".0f")

        # ── Botón simular ──
        ttk.Separator(parent).pack(fill=tk.X, pady=10)
        self._run_btn = ttk.Button(parent, text="▶  Simular",
                                   style="Big.TButton", command=self._run)
        self._run_btn.pack(fill=tk.X, ipady=6)

        self._prog = ttk.Progressbar(parent, mode="indeterminate")
        self._prog.pack(fill=tk.X, pady=(4, 0))

        # ── Métricas ──
        section("Métricas (último resultado)")
        metrics_frame = ttk.Frame(parent)
        metrics_frame.pack(fill=tk.X, pady=4)

        self._m_vars = {}
        metrics = [
            ("T_medio (K)",    "T_mid_f"),
            ("ξ_final",        "xi_final"),
            ("α_eff / α₀",    "alpha_f"),
            ("Conv. SS (%)",   "conv_ss"),
        ]
        for i, (label, key) in enumerate(metrics):
            r, c = divmod(i, 2)
            frm = ttk.LabelFrame(metrics_frame, text=label, padding=4)
            frm.grid(row=r, column=c, padx=3, pady=3, sticky="nsew")
            var = tk.StringVar(value="—")
            self._m_vars[key] = var
            tk.Label(frm, textvariable=var, font=("Helvetica", 13, "bold"),
                     fg=ACCENT, bg=PANEL).pack()
        metrics_frame.columnconfigure(0, weight=1)
        metrics_frame.columnconfigure(1, weight=1)

        # ── Info modelo ──
        section("Modelo físico")
        info = (
            "dξ/dt = (ξ_eq − ξ) / τᵣ\n"
            "ξ_eq = |E|ⁿ / (Eᶜⁿ + |E|ⁿ)\n"
            "α_eff = α₀(1 + γξ)\n"
            "∂T/∂t = α_eff ∂²T/∂z²"
        )
        ttk.Label(parent, text=info, style="Muted.TLabel",
                  justify="left").pack(anchor="w", pady=(2, 0))

    # ── Panel de gráficas ─────────────────────────────────
    def _build_plots(self, parent):
        self._fig = plt.Figure(figsize=(11, 8), dpi=96, facecolor=BG)
        self._fig.subplots_adjust(left=0.07, right=0.97, top=0.95,
                                  bottom=0.07, hspace=0.45, wspace=0.35)

        gs = GridSpec(3, 3, figure=self._fig)
        self._ax_T     = self._fig.add_subplot(gs[0, 0])
        self._ax_xi    = self._fig.add_subplot(gs[0, 1])
        self._ax_E     = self._fig.add_subplot(gs[0, 2])
        self._ax_alpha = self._fig.add_subplot(gs[1, 0])
        self._ax_hmap  = self._fig.add_subplot(gs[1, 1:])
        self._ax_3d    = self._fig.add_subplot(gs[2, :], projection="3d")

        for ax, title in [
            (self._ax_T,     "T en z=L/2 (K)"),
            (self._ax_xi,    "Reordenamiento ξ(t)"),
            (self._ax_E,     "Campo eléctrico E(t)"),
            (self._ax_alpha, "α_eff / α₀"),
            (self._ax_hmap,  "Mapa T(z, t) [K]"),
            (self._ax_3d,    "Superficie T(z, t)"),
        ]:
            ax.set_title(title, fontsize=9)

        self._canvas = FigureCanvasTkAgg(self._fig, master=parent)
        self._canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        toolbar_frame = ttk.Frame(parent)
        toolbar_frame.pack(fill=tk.X)
        NavigationToolbar2Tk(self._canvas, toolbar_frame)

    # ── Lógica de simulación ──────────────────────────────
    def _on_pulse_change(self):
        is_dc = self._pulse_var.get() == "DC"
        state = tk.DISABLED if is_dc else tk.NORMAL
        for w in self._freq_row.winfo_children():
            try:
                w.config(state=state)
            except tk.TclError:
                pass

    def _collect_params(self) -> dict:
        return {
            "pulse_name": self._pulse_var.get(),
            "E0":         self._E0.get(),
            "f":          self._freq.get(),
            "gamma":      self._gamma.get(),
            "tau_r":      self._tau_r.get(),
            "E_c":        self._E_c.get(),
            "n_order":    int(self._n_ord.get()),
            "T_hot":      self._T_hot.get(),
            "T_cold":     self._T_cold.get(),
            "alpha_0":    config.alpha_0,
            "Nz":         config.Nz,
            "L":          config.L,
            "dt":         config.dt,
            "t_max":      config.t_max,
            "xi0":        config.xi0,
        }

    def _run(self):
        if self._busy:
            return
        self._busy = True
        self._run_btn.config(state=tk.DISABLED, text="⏳  Calculando…")
        self._prog.start(10)
        self._status.set("Simulando…")
        params = self._collect_params()
        threading.Thread(target=self._sim_thread, args=(params,), daemon=True).start()

    def _sim_thread(self, params):
        try:
            results = simulation.run_simulation(params)
            metrics = simulation.compute_metrics(results)
            self.after(0, self._on_done, results, metrics)
        except Exception as e:
            self.after(0, self._on_error, str(e))

    def _on_done(self, results, metrics):
        self._results = results
        self._busy    = False
        self._run_btn.config(state=tk.NORMAL, text="▶  Simular")
        self._prog.stop()
        self._status.set(
            f"Completado — T_mid = {metrics['T_mid_f']:.1f} K  |  "
            f"ξ = {metrics['xi_final']:.3f}  |  "
            f"α_eff/α₀ = {metrics['alpha_f']:.2f}×  |  "
            f"Conv. SS = {metrics['conv_ss']:.0f}%"
        )
        for key, var in self._m_vars.items():
            v = metrics[key]
            var.set(f"{v:.3f}" if key == "xi_final" else
                    f"{v:.1f}" if key in ("T_mid_f", "conv_ss") else
                    f"{v:.2f}×")
        self._update_plots(results)

    def _on_error(self, msg):
        self._busy = False
        self._run_btn.config(state=tk.NORMAL, text="▶  Simular")
        self._prog.stop()
        self._status.set(f"Error: {msg}")
        messagebox.showerror("Error en simulación", msg)

    # ── Actualizar gráficas ───────────────────────────────
    def _update_plots(self, r):
        time = r["time"]
        z    = r["z"]
        T_h  = r["T_history"]
        xi_h = r["xi_history"]
        E_h  = r["E_history"]
        alp  = r["alpha_history"]
        mid  = len(z) // 2

        # — Submuestreo para velocidad —
        sk = max(1, len(time) // 500)
        t_ds  = time[::sk]
        Tm_ds = T_h[::sk, mid]
        xi_ds = xi_h[::sk]
        E_ds  = E_h[::sk]
        al_ds = alp[::sk]

        def redraw(ax, x, y, color, xlabel="Tiempo [s]", ylabel=""):
            ax.cla()
            ax.plot(x, y, color=color, linewidth=1.5)
            ax.set_xlabel(xlabel, fontsize=8)
            ax.set_ylabel(ylabel, fontsize=8)
            ax.tick_params(labelsize=7)
            ax.set_title(ax.get_title(), fontsize=9)

        redraw(self._ax_T,     t_ds, Tm_ds, "#D85A30", ylabel="K")
        redraw(self._ax_xi,    t_ds, xi_ds, "#533AB7", ylabel="ξ")
        redraw(self._ax_E,     t_ds, E_ds,  "#1D9E75", ylabel="V/m")
        redraw(self._ax_alpha, t_ds, al_ds, "#185FA5", ylabel="α/α₀")

        # — Mapa 2D T(z,t) —
        self._ax_hmap.cla()
        im = self._ax_hmap.imshow(
            T_h.T,
            aspect="auto",
            origin="upper",
            extent=[time[0], time[-1], z[-1] * 1e3, z[0] * 1e3],
            cmap=CMAP,
        )
        self._ax_hmap.set_xlabel("Tiempo [s]", fontsize=8)
        self._ax_hmap.set_ylabel("z [mm]", fontsize=8)
        self._ax_hmap.tick_params(labelsize=7)
        self._ax_hmap.set_title("Mapa T(z, t) [K]", fontsize=9)
        try:
            self._cbar.remove()
        except Exception:
            pass
        self._cbar = self._fig.colorbar(im, ax=self._ax_hmap, pad=0.02, shrink=0.85)
        self._cbar.ax.tick_params(labelsize=7)
        self._cbar.set_label("T [K]", fontsize=8)

        # — Superficie 3D —
        self._ax_3d.cla()
        sk3 = max(1, len(time) // 80)
        T_sub  = T_h[::sk3, :]
        t_sub  = time[::sk3]
        Z_g, T_g = np.meshgrid(z * 1e3, t_sub)
        self._ax_3d.plot_surface(
            T_g, Z_g, T_sub,
            cmap=CMAP, linewidth=0, antialiased=True, alpha=0.92,
        )
        self._ax_3d.set_xlabel("Tiempo [s]", fontsize=7, labelpad=4)
        self._ax_3d.set_ylabel("z [mm]",    fontsize=7, labelpad=4)
        self._ax_3d.set_zlabel("T [K]",     fontsize=7, labelpad=4)
        self._ax_3d.tick_params(labelsize=6)
        self._ax_3d.set_title("Superficie T(z, t)", fontsize=9)

        self._fig.canvas.draw_idle()

    # ── Exportar ──────────────────────────────────────────
    def _export_csv(self):
        if self._results is None:
            messagebox.showinfo("Sin datos", "Ejecuta la simulación primero.")
            return
        from tkinter.filedialog import asksaveasfilename
        path = asksaveasfilename(defaultextension=".csv",
                                 filetypes=[("CSV", "*.csv")])
        if not path:
            return
        r = self._results
        mid = len(r["z"]) // 2
        data = np.column_stack([
            r["time"], r["T_history"][:, mid],
            r["xi_history"], r["E_history"], r["alpha_history"],
        ])
        header = "time_s,T_mid_K,xi,E_Vm,alpha_ratio"
        np.savetxt(path, data, delimiter=",", header=header, comments="")
        self._status.set(f"Exportado → {path}")

    def _save_figure(self):
        if self._results is None:
            messagebox.showinfo("Sin datos", "Ejecuta la simulación primero.")
            return
        from tkinter.filedialog import asksaveasfilename
        path = asksaveasfilename(defaultextension=".png",
                                 filetypes=[("PNG", "*.png"), ("PDF", "*.pdf")])
        if path:
            self._fig.savefig(path, dpi=150, bbox_inches="tight")
            self._status.set(f"Figura guardada → {path}")

    def _about(self):
        messagebox.showinfo(
            "Acerca de",
            "Simulador TIM Activo — ECTC 2026\n\n"
            "Modelo mejorado: PDE de calor 1D con\n"
            "difusividad variable α_eff(ξ) y dinámica\n"
            "de equilibrio Hill para ξ(t).\n\n"
            "Universidad Distrital Francisco José de Caldas\n"
            "L. Jaramillo · S. Arenas · M. Hernández\n\n"
            "Dependencias: numpy, matplotlib"
        )


# ────────────────────────────────────────────────────────────
#  Entrada
# ────────────────────────────────────────────────────────────
if __name__ == "__main__":
    app = TIMApp()
    app.mainloop()
