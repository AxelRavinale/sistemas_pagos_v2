"""
============================================================================
UI - TAB CARGA (PESTAÑA 1) - Configuración General
============================================================================
"""

import customtkinter as ctk
from tkinter import messagebox
from config.config_planilla import ConfigPlanilla
from config.database import DatabaseConfig


class TabCarga(ctk.CTkFrame):
    """Pestaña de configuración general del sistema."""

    def __init__(self, parent):
        super().__init__(parent)
        # La pestaña tiene UNA sola fila que se expande: el scroll
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.var_sucursal = ctk.StringVar()
        self.var_cuenta = ctk.StringVar()
        self.var_a_la_orden = ctk.StringVar()

        self._cargar_config()
        self._crear_interfaz()
        self._actualizar_resumen()

    def _cargar_config(self):
        config = ConfigPlanilla.cargar()
        self.var_sucursal.set(config.get('sucursal_pago', ''))
        self.var_cuenta.set(config.get('cuenta_debito', ''))
        self.var_a_la_orden.set(config.get('a_la_orden', '2'))

    def _crear_interfaz(self):
        """
        Toda la pestaña vive dentro de un CTkScrollableFrame.

        ¿Por qué CTkScrollableFrame?
        Porque si la ventana es chica o hay mucho contenido, el usuario
        puede hacer scroll y ver todo sin que nada quede cortado.
        Es como un div con overflow:scroll en HTML/CSS.
        """
        # ScrollableFrame que ocupa TODA la pestaña
        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        scroll.grid(row=0, column=0, sticky="nsew", padx=0, pady=0)
        scroll.grid_columnconfigure(0, weight=1)

        # A partir de acá, todo se agrega al 'scroll', no a 'self'

        # ====================================================================
        # SECCIÓN 1: TÍTULO
        # ====================================================================
        frame_titulo = ctk.CTkFrame(scroll)
        frame_titulo.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="ew")

        ctk.CTkLabel(
            frame_titulo,
            text="🏦 Configuración General del Sistema",
            font=("Segoe UI", 22, "bold")
        ).pack(pady=15, padx=20, anchor="w")

        ctk.CTkLabel(
            frame_titulo,
            text="Estos datos se usan automáticamente en todas las planillas que generes.",
            font=("Segoe UI", 12),
            text_color="gray"
        ).pack(pady=(0, 15), padx=20, anchor="w")

        # ====================================================================
        # SECCIÓN 2: DATOS DE LA EMPRESA
        # ====================================================================
        frame_empresa = ctk.CTkFrame(scroll, border_width=1, border_color="#374151")
        frame_empresa.grid(row=1, column=0, padx=20, pady=10, sticky="ew")
        frame_empresa.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            frame_empresa,
            text="📋 Datos para las Planillas",
            font=("Segoe UI", 16, "bold")
        ).grid(row=0, column=0, columnspan=4, pady=(15, 10), padx=20, sticky="w")

        # Sucursal
        ctk.CTkLabel(frame_empresa, text="Sucursal bancaria:",
                     font=("Segoe UI", 12)).grid(
            row=1, column=0, padx=(20, 10), pady=10, sticky="w")

        self.entry_sucursal = ctk.CTkEntry(
            frame_empresa, textvariable=self.var_sucursal,
            width=150, placeholder_text="Ej: 821", font=("Segoe UI", 13))
        self.entry_sucursal.grid(row=1, column=1, padx=10, pady=10, sticky="w")

        ctk.CTkLabel(frame_empresa,
                     text="Número de sucursal del banco donde opera tu empresa.",
                     font=("Segoe UI", 10), text_color="gray").grid(
            row=2, column=1, padx=10, pady=(0, 5), sticky="w")

        # Cuenta débito
        ctk.CTkLabel(frame_empresa, text="Cuenta de débito:",
                     font=("Segoe UI", 12)).grid(
            row=3, column=0, padx=(20, 10), pady=10, sticky="w")

        self.entry_cuenta = ctk.CTkEntry(
            frame_empresa, textvariable=self.var_cuenta,
            width=300, placeholder_text="Ej: 331500000017602",
            font=("Segoe UI", 13))
        self.entry_cuenta.grid(row=3, column=1, padx=10, pady=10, sticky="w")

        ctk.CTkLabel(frame_empresa,
                     text="Número de cuenta bancaria desde donde se debitarán los pagos.",
                     font=("Segoe UI", 10), text_color="gray").grid(
            row=4, column=1, padx=10, pady=(0, 5), sticky="w")

        # A la orden
        ctk.CTkLabel(frame_empresa, text="A la orden (cheques):",
                     font=("Segoe UI", 12)).grid(
            row=5, column=0, padx=(20, 10), pady=10, sticky="w")

        self.entry_a_la_orden = ctk.CTkEntry(
            frame_empresa, textvariable=self.var_a_la_orden,
            width=100, placeholder_text="Ej: 2", font=("Segoe UI", 13))
        self.entry_a_la_orden.grid(row=5, column=1, padx=10, pady=10, sticky="w")

        ctk.CTkLabel(frame_empresa,
                     text="Valor del campo 'A la Orden' en la planilla de cheques (generalmente 2).",
                     font=("Segoe UI", 10), text_color="gray").grid(
            row=6, column=1, padx=10, pady=(0, 5), sticky="w")

        # Botones
        frame_btns = ctk.CTkFrame(frame_empresa, fg_color="transparent")
        frame_btns.grid(row=7, column=0, columnspan=4, pady=15, padx=20, sticky="w")

        ctk.CTkButton(
            frame_btns, text="💾  Guardar Configuración",
            width=220, height=40, font=("Segoe UI", 13, "bold"),
            fg_color="#3B82F6", hover_color="#2563EB", corner_radius=10,
            command=self._guardar_config
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            frame_btns, text="↩  Restaurar Valores",
            width=180, height=40, font=("Segoe UI", 13),
            fg_color="#4B5563", hover_color="#374151", corner_radius=10,
            command=self._restaurar_defaults
        ).pack(side="left")

        # ====================================================================
        # SECCIÓN 3: RESUMEN DEL SISTEMA
        # ====================================================================
        frame_resumen = ctk.CTkFrame(scroll, border_width=1, border_color="#374151")
        frame_resumen.grid(row=2, column=0, padx=20, pady=10, sticky="ew")
        frame_resumen.grid_columnconfigure((0, 1, 2, 3), weight=1)

        ctk.CTkLabel(
            frame_resumen, text="📊 Estado Actual del Sistema",
            font=("Segoe UI", 16, "bold")
        ).grid(row=0, column=0, columnspan=4, pady=(15, 10), padx=20, sticky="w")

        self.card_referencias = self._crear_tarjeta_stat(
            frame_resumen, col=0, titulo="Referencias", icono="📋", color="#3B82F6")
        self.card_rangos = self._crear_tarjeta_stat(
            frame_resumen, col=1, titulo="Rangos Activos", icono="🔢", color="#10B981")
        self.card_cheques = self._crear_tarjeta_stat(
            frame_resumen, col=2, titulo="Cheques Emitidos", icono="💵", color="#F59E0B")
        self.card_planillas = self._crear_tarjeta_stat(
            frame_resumen, col=3, titulo="Planillas", icono="📄", color="#A855F7")

        ctk.CTkButton(
            frame_resumen, text="🔄  Actualizar", width=130, height=35,
            font=("Segoe UI", 12), fg_color="#4B5563", hover_color="#374151",
            corner_radius=8, command=self._actualizar_resumen
        ).grid(row=2, column=0, columnspan=4, pady=(5, 15))

        # ====================================================================
        # SECCIÓN 4: GUÍA RÁPIDA
        # ====================================================================
        frame_ayuda = ctk.CTkFrame(scroll, border_width=1, border_color="#374151")
        frame_ayuda.grid(row=3, column=0, padx=20, pady=(10, 20), sticky="ew")

        ctk.CTkLabel(
            frame_ayuda, text="ℹ️  Guía Rápida de las Pestañas",
            font=("Segoe UI", 14, "bold")
        ).pack(pady=(15, 8), padx=20, anchor="w")

        guia = (
            "📋 Rangos  →  Cargá los rangos de echeqs comunes y diferidos (4 rangos cada uno)\n"
            "🔢 Referencias  →  Creá las referencias (ej: LABSEM0001) que identifican cada planilla\n"
            "👥 Agenda Cheques  →  Guardá los contactos con nombre y CUIT para emitir echeqs\n"
            "💳 Agenda Transf.  →  Guardá los contactos con nombre, CUIT y CBU para transferencias\n"
            "💵 Echeqs  →  Emitís nuevos echeqs, el número se asigna al descargar la planilla\n"
            "💸 Transferencias  →  Registrás transferencias para incluir en planillas\n"
            "📄 Planillas  →  Generás y descargás los Excel listos para cargar en el banco"
        )

        ctk.CTkLabel(
            frame_ayuda, text=guia, font=("Segoe UI", 11),
            justify="left", text_color="#9CA3AF"
        ).pack(pady=(0, 15), padx=25, anchor="w")

    def _crear_tarjeta_stat(self, parent, col, titulo, icono, color):
        frame = ctk.CTkFrame(
            parent, border_width=2, border_color=color,
            corner_radius=12, fg_color="#1E293B")
        frame.grid(row=1, column=col, padx=10, pady=10, sticky="ew")

        ctk.CTkLabel(frame, text=icono, font=("Segoe UI", 28)).pack(pady=(12, 4))

        lbl_numero = ctk.CTkLabel(
            frame, text="...", font=("Segoe UI", 28, "bold"), text_color=color)
        lbl_numero.pack()

        ctk.CTkLabel(
            frame, text=titulo, font=("Segoe UI", 11), text_color="gray"
        ).pack(pady=(4, 12))

        return lbl_numero

    def _guardar_config(self):
        sucursal = self.var_sucursal.get().strip()
        cuenta = self.var_cuenta.get().strip()
        a_la_orden = self.var_a_la_orden.get().strip()

        if not sucursal:
            messagebox.showwarning("Campo vacío",
                "El número de sucursal no puede estar vacío.\nEjemplo: 821")
            self.entry_sucursal.focus()
            return

        if not cuenta:
            messagebox.showwarning("Campo vacío",
                "La cuenta de débito no puede estar vacía.\nEjemplo: 331500000017602")
            self.entry_cuenta.focus()
            return

        ConfigPlanilla.guardar({
            'sucursal_pago': sucursal,
            'cuenta_debito': cuenta,
            'a_la_orden': a_la_orden or '2'
        })

        messagebox.showinfo("✅ Guardado",
            f"Configuración guardada correctamente:\n\n"
            f"Sucursal: {sucursal}\n"
            f"Cuenta: {cuenta}\n"
            f"A la Orden: {a_la_orden or '2'}\n\n"
            "Estos datos se usarán en todas las planillas que generes.")

    def _restaurar_defaults(self):
        confirmar = messagebox.askyesno("Restaurar valores",
            "¿Querés restaurar los valores por defecto?\n\n"
            "Sucursal: 821\n"
            "Cuenta: 331500000017602\n"
            "A la Orden: 2\n\n"
            "⚠️ Los valores actuales se perderán.")

        if confirmar:
            ConfigPlanilla.resetear()
            self._cargar_config()
            messagebox.showinfo("✅ Restaurado", "Valores restaurados a los defaults.")

    def _actualizar_resumen(self):
        try:
            res = DatabaseConfig.ejecutar_query(
                "SELECT COUNT(*) as total FROM referencias WHERE activa = 1",
                fetch_one=True)
            self.card_referencias.configure(text=str(res['total']))

            res = DatabaseConfig.ejecutar_query(
                "SELECT COUNT(*) as total FROM rangos_cheques WHERE activo = 1",
                fetch_one=True)
            self.card_rangos.configure(text=str(res['total']))

            res = DatabaseConfig.ejecutar_query(
                "SELECT COUNT(*) as total FROM cheques_emitidos",
                fetch_one=True)
            self.card_cheques.configure(text=str(res['total']))

            res = DatabaseConfig.ejecutar_query(
                "SELECT COUNT(*) as total FROM planillas",
                fetch_one=True)
            self.card_planillas.configure(text=str(res['total']))

        except Exception:
            for card in [self.card_referencias, self.card_rangos,
                         self.card_cheques, self.card_planillas]:
                card.configure(text="?")