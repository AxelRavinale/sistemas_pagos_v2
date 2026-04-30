"""
============================================================================
MAIN - SISTEMA DE GESTIÓN DE PAGOS BANCARIOS
============================================================================
Punto de entrada de la aplicación. Verifica dependencias, inicializa
la base de datos y lanza la ventana principal con todas las pestañas.
============================================================================
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def verificar_dependencias():
    """Verifica que todas las dependencias estén instaladas"""
    dependencias = {
        'customtkinter': 'CustomTkinter',
        'openpyxl': 'OpenPyXL',
        'pandas': 'Pandas',
        'PIL': 'Pillow'
    }
    
    faltantes = []
    for modulo, nombre in dependencias.items():
        try:
            __import__(modulo)
        except ImportError:
            faltantes.append(nombre)
    
    if faltantes:
        print("❌ ERROR: Faltan dependencias:")
        for dep in faltantes:
            print(f"   • {dep}")
        print("\n💡 Ejecuta: pip install -r requirements.txt")
        return False
    
    return True


def inicializar_sistema():
    """Inicializa la base de datos y ejecuta migraciones pendientes"""
    try:
        from config.database import DatabaseConfig

        # Ejecutar migración si la BD ya existe con el esquema viejo
        # (solo hace algo si la tabla necesita actualizarse)
        try:
            from migrar_db import migrar
            migrar()
        except Exception as me:
            print(f"⚠️ Nota migración: {me}")

        print("✅ Base de datos lista")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def crear_ventana_principal():
    """Crea la ventana principal con todas las pestañas en orden"""
    import customtkinter as ctk
    from ui.tab_carga import TabCarga                                  # Pestaña 1
    from ui.tab_rangos_cheques import TabRangosCheques                 # Pestaña 2
    from ui.tab_referencias import TabReferencias                      # Pestaña 3
    from ui.tab_agenda_cheques import TabAgendaCheques                 # Pestaña 4
    from ui.tab_agenda_transferencias import TabAgendaTransferencias   # Pestaña 5
    from ui.tab_emision_cheques import TabEmisionCheques               # Pestaña 6
    from ui.tab_transferencias import TabTransferencias                # Pestaña 7
    from ui.tab_planillas_v2 import TabPlanillasV2                     # Pestaña 8
    from ui.tab_reportes import TabReportes                            # Pestaña 9

    class VentanaPrincipal(ctk.CTk):
        def __init__(self):
            super().__init__()
            self.title("Sistema de Gestión de Pagos Bancarios v1.0")
            self.geometry("1400x800")
            ctk.set_appearance_mode("dark")
            ctk.set_default_color_theme("blue")
            self.crear_interfaz()

        def crear_interfaz(self):
            """Crea la interfaz con las 9 pestañas en el orden correcto"""

            main_frame = ctk.CTkFrame(self)
            main_frame.pack(fill="both", expand=True, padx=10, pady=10)

            ctk.CTkLabel(
                main_frame,
                text="💼 Sistema de Gestión de Pagos Bancarios",
                font=("Arial", 28, "bold")
            ).pack(pady=15)

            self.tabview = ctk.CTkTabview(main_frame)
            self.tabview.pack(fill="both", expand=True, padx=10, pady=10)

            # -----------------------------------------------------------
            # 1) Configuración: sucursal y cuenta de débito que se
            #    repiten en todas las planillas
            # -----------------------------------------------------------
            self.tab_carga = self.tabview.add("⚙️ Configuración")
            TabCarga(self.tab_carga).pack(fill="both", expand=True)

            # -----------------------------------------------------------
            # 2) Rangos: 4 rangos de echeqs diferidos + 4 comunes
            # -----------------------------------------------------------
            self.tab_rangos = self.tabview.add("🔢 Rangos")
            TabRangosCheques(self.tab_rangos).pack(fill="both", expand=True)

            # -----------------------------------------------------------
            # 3) Referencias: crear/gestionar referencias (5 letras + 7 núms)
            # -----------------------------------------------------------
            self.tab_referencias = self.tabview.add("📋 Referencias")
            TabReferencias(self.tab_referencias).pack(fill="both", expand=True)

            # -----------------------------------------------------------
            # 4) Agenda Cheques: contactos con nombre + CUIT
            # -----------------------------------------------------------
            self.tab_agenda_ch = self.tabview.add("👥 Agenda Cheques")
            TabAgendaCheques(self.tab_agenda_ch).pack(fill="both", expand=True)

            # -----------------------------------------------------------
            # 5) Agenda Transferencias: contactos con nombre + CUIT + CBU
            # -----------------------------------------------------------
            self.tab_agenda_tr = self.tabview.add("💳 Agenda Transfer.")
            TabAgendaTransferencias(self.tab_agenda_tr).pack(fill="both", expand=True)

            # -----------------------------------------------------------
            # 6) Echeqs: emitir cheques electrónicos con estados
            # -----------------------------------------------------------
            self.tab_cheques = self.tabview.add("💵 Echeqs")
            TabEmisionCheques(self.tab_cheques).pack(fill="both", expand=True)

            # -----------------------------------------------------------
            # 7) Transferencias: registrar transferencias bancarias
            # -----------------------------------------------------------
            self.tab_trans = self.tabview.add("💸 Transferencias")
            TabTransferencias(self.tab_trans).pack(fill="both", expand=True)

            # -----------------------------------------------------------
            # 8) Planillas: generar y descargar los Excel bancarios
            # -----------------------------------------------------------
            self.tab_planillas_v2 = self.tabview.add("📄 Planillas")
            TabPlanillasV2(self.tab_planillas_v2).pack(fill="both", expand=True)

            # -----------------------------------------------------------
            # 9) Reportes: estadísticas y control
            # -----------------------------------------------------------
            self.tab_reportes = self.tabview.add("📊 Reportes")
            TabReportes(self.tab_reportes).pack(fill="both", expand=True)

            self.status_bar = ctk.CTkLabel(
                self,
                text="✅ Sistema listo",
                fg_color=("gray80", "gray20")
            )
            self.status_bar.pack(side="bottom", fill="x", pady=2)

    app = VentanaPrincipal()
    app.mainloop()


def main():
    """Función principal"""
    print("=" * 70)
    print("  SISTEMA DE GESTIÓN DE PAGOS BANCARIOS v1.0")
    print("=" * 70)
    print()

    if not verificar_dependencias():
        input("\nPresiona Enter para salir...")
        return

    print("✅ Dependencias OK")

    if not inicializar_sistema():
        input("\nPresiona Enter para salir...")
        return

    print()
    print("🎨 Lanzando interfaz gráfica...")
    print()
    crear_ventana_principal()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Programa interrumpido")
    except Exception as e:
        print(f"\n❌ Error fatal: {e}")
        import traceback
        traceback.print_exc()
        input("\nPresiona Enter para salir...")
