import dashboard
import plots


def run_menu(
    z,
    time,
    T_history,
    xi_history,
    E_history,
    run_simulation,
):

    pulse_type = "sin"

    while True:

        print("\n==============================")
        print(" SIMULADOR TIM ACTIVO         ")
        print("==============================")
        print(f" Pulso actual: {pulse_type}")
        print("------------------------------")
        print("1 - Gráficas")
        print("2 - Métricas")
        print("3 - Cambiar pulso")
        print("0 - Salir")

        option = input("Seleccione una opción: ")

        # ===============================
        # SUBMENÚ DE GRÁFICAS
        # ===============================
        if option == "1":

            print("\n--- GRÁFICAS ---")
            print("1 - Gráficas 1D")
            print("2 - Mapas 2D (comparativo)")
            print("3 - Mapas 3D")
            print("0 - Volver")

            g = input("Seleccione tipo de gráfica: ")

            # -------- 1D --------
            if g == "1":

                pulse_params = {"E0": 1.5, "f": 5}

                dashboard.show_dashboard(
                    z=z,
                    time=time,
                    T_history=T_history,
                    xi_history=xi_history,
                    pulse_type=pulse_type,
                    pulse_params=pulse_params,
                    E_history=E_history,
                )

            # -------- 2D --------
            elif g == "2":

                print("\nGenerando mapas 2D comparativos...")

                # Referencia sin pulso
                _, _, T_no, _, _ = run_simulation("dc")

                # Con pulso seleccionado
                z, time, T_pulse, _, _ = run_simulation(pulse_type)

                plots.plot_double_map_with_delta(
                    z=z,
                    time=time,
                    T_no_pulse=T_no,
                    T_with_pulse=T_pulse,
                    pulse_name=pulse_type.upper(),
                )

            # -------- 3D --------
            elif g == "3":

                print("\nGenerando comparación 3D...")

                # Simulación sin pulso (referencia)
                _, _, T_no, _, _ = run_simulation("dc")

                # Simulación con pulso seleccionado
                z, time, T_pulse, _, _ = run_simulation(pulse_type)

                plots.plot_3d_comparison(
                z=z,
                time=time,
                T_no_pulse=T_no,
                T_with_pulse=T_pulse,
                pulse_name=pulse_type.upper(),
                )


            elif g == "0":
                continue

            else:
                print("Opción inválida.")

        # ===============================
        # MÉTRICAS
        # ===============================
        elif option == "2":

            print("\n--- MÉTRICAS ---")
            print(f"Tmax = {T_history.max():.2f} K")
            print(f"<xi> = {xi_history[-1]:.3f}")

        # ===============================
        # CAMBIAR PULSO
        # ===============================
        elif option == "3":

            print("\nSeleccione el pulso:")
            print("1 - Senoidal")
            print("2 - Cuadrado")
            print("3 - DC")

            p = input("Opción: ")

            if p == "1":
                pulse_type = "sin"
            elif p == "2":
                pulse_type = "square"
            elif p == "3":
                pulse_type = "dc"
            else:
                print("Opción inválida")
                continue

            print("Recalculando simulación...")

            (
                z,
                time,
                T_history,
                xi_history,
                E_history,
            ) = run_simulation(pulse_type)

            print("Simulación actualizada.")

        # ===============================
        # SALIR
        # ===============================
        elif option == "0":
            print("Saliendo del simulador.")
            break

        else:
            print("Opción inválida.")
