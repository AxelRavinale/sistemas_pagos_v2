"""
============================================================================
UI - TRANSFERENCIAS (VERSIÓN COMPLETA)
============================================================================
Interfaz para registrar transferencias bancarias.

TIPOS:
- Corriente: Fecha de HOY (obligatoria)
- Diferida: Fecha FUTURA (obligatoria)

CARACTERÍSTICAS:
- Referencia obligatoria
- Búsqueda de contactos con CBU
- Validación de fechas según tipo
============================================================================
"""

import customtkinter as ctk
from tkinter import messagebox
from tkcalendar import DateEntry
from models.transferencia import Transferencia
from models.agenda import ContactoTransferencia
from models.referencia import Referencia
from datetime import date, timedelta
from utils.formatos import parsear_importe, formatear_importe
from config.limites import validar_importe


class TabTransferencias(ctk.CTkFrame):
    """Pestaña de registro de transferencias"""
    
    def __init__(self, parent):
        super().__init__(parent)
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        self.contacto_seleccionado = None
        self.contactos_dict = {}
        self.referencias_dict = {}
        
        self.crear_interfaz()
        self.cargar_transferencias()
    
    def crear_interfaz(self):
        """Construye la interfaz"""
        
        # ============================================================
        # FORMULARIO NUEVA TRANSFERENCIA
        # ============================================================
        
        frame_nuevo = ctk.CTkFrame(self)
        frame_nuevo.grid(row=0, column=0, padx=20, pady=(10, 5), sticky="ew")
        
        ctk.CTkLabel(
            frame_nuevo,
            text="💸 Nueva Transferencia",
            font=("Arial", 18, "bold")
        ).pack(pady=10)
        
        form = ctk.CTkFrame(frame_nuevo)
        form.pack(fill="x", padx=20, pady=10)
        
        # --- FILA 0: Tipo, Importe, Fecha ---
        
        ctk.CTkLabel(form, text="Tipo:", font=("Arial", 12)).grid(
            row=0, column=0, padx=10, pady=10, sticky="w"
        )
        
        self.combo_tipo = ctk.CTkComboBox(
            form,
            values=["Corriente", "Diferida"],
            width=150,
            state="readonly",
            command=self.tipo_cambiado
        )
        self.combo_tipo.set("Corriente")
        self.combo_tipo.grid(row=0, column=1, padx=10, pady=10, sticky="w")
        
        ctk.CTkLabel(form, text="Importe:", font=("Arial", 12)).grid(
            row=0, column=2, padx=10, pady=10, sticky="w"
        )
        
        self.entry_importe = ctk.CTkEntry(form, width=150, placeholder_text="50000.00")
        self.entry_importe.grid(row=0, column=3, padx=10, pady=10, sticky="w")
        
        # Fecha de transferencia
        ctk.CTkLabel(form, text="Fecha:", font=("Arial", 12, "bold")).grid(
            row=0, column=4, padx=10, pady=10, sticky="w"
        )
        
        self.fecha_picker = DateEntry(
            form,
            width=15,
            background='darkblue',
            foreground='white',
            borderwidth=2,
            date_pattern='dd/mm/yyyy'
        )
        self.fecha_picker.set_date(date.today())  # Por defecto HOY
        self.fecha_picker.grid(row=0, column=5, padx=10, pady=10, sticky="w")
        
        # Label informativo de fecha
        self.label_fecha_info = ctk.CTkLabel(
            form,
            text="Corriente = HOY",
            font=("Arial", 10),
            text_color="gray"
        )
        self.label_fecha_info.grid(row=0, column=6, padx=10, pady=10, sticky="w")
        
        # --- FILA 1: Referencia (OBLIGATORIA) ---
        
        ctk.CTkLabel(
            form,
            text="Referencia: *",
            font=("Arial", 12, "bold"),
            text_color="red"
        ).grid(row=1, column=0, padx=10, pady=10, sticky="w")
        
        self.combo_referencia = ctk.CTkComboBox(
            form,
            values=["(Cargando...)"],
            width=600,
            state="readonly"
        )
        self.combo_referencia.grid(row=1, column=1, columnspan=6, padx=10, pady=10, sticky="w")
        
        self.cargar_referencias()
        
        # --- FILA 2: Beneficiario (búsqueda) ---
        
        ctk.CTkLabel(form, text="Beneficiario: *", font=("Arial", 12, "bold")).grid(
            row=2, column=0, padx=10, pady=10, sticky="w"
        )
        
        frame_beneficiario = ctk.CTkFrame(form)
        frame_beneficiario.grid(row=2, column=1, columnspan=6, padx=10, pady=10, sticky="w")
        
        self.entry_busqueda = ctk.CTkEntry(
            frame_beneficiario,
            width=250,
            placeholder_text="Buscar por nombre..."
        )
        self.entry_busqueda.pack(side="left", padx=(0, 10))
        self.entry_busqueda.bind('<KeyRelease>', self.filtrar_contactos)
        
        self.combo_contactos = ctk.CTkComboBox(
            frame_beneficiario,
            values=["(Cargar contactos...)"],
            width=450,
            command=self.seleccionar_contacto
        )
        self.combo_contactos.pack(side="left")
        
        self.cargar_contactos_combo()
        
        # Info del contacto seleccionado
        self.label_contacto_info = ctk.CTkLabel(form, text="", text_color="gray")
        self.label_contacto_info.grid(row=3, column=1, columnspan=6, padx=10, sticky="w")
        
        # --- FILA 4: Concepto ---
        
        ctk.CTkLabel(form, text="Concepto:", font=("Arial", 12)).grid(
            row=4, column=0, padx=10, pady=10, sticky="w"
        )
        
        self.entry_concepto = ctk.CTkEntry(form, width=600, placeholder_text="Pago de servicios")
        self.entry_concepto.grid(row=4, column=1, columnspan=6, padx=10, pady=10, sticky="w")
        
        # Botón registrar
        self.btn_registrar = ctk.CTkButton(
            frame_nuevo,
            text="✅ Registrar Transferencia",
            font=("Arial", 14, "bold"),
            height=40,
            command=self.registrar_transferencia
        )
        self.btn_registrar.pack(pady=15)
        
        # ============================================================
        # LISTA DE TRANSFERENCIAS
        # ============================================================
        
        frame_lista = ctk.CTkFrame(self)
        frame_lista.grid(row=1, column=0, padx=20, pady=(0,20), sticky="nsew")
        frame_lista.grid_columnconfigure(0, weight=1)
        frame_lista.grid_rowconfigure(1, weight=1)
        
        ctk.CTkLabel(
            frame_lista,
            text="📋 Transferencias Registradas",
            font=("Arial", 18, "bold")
        ).grid(row=0, column=0, pady=10, sticky="w", padx=20)
        
        # Filtros
        frame_filtros = ctk.CTkFrame(frame_lista)
        frame_filtros.grid(row=0, column=0, sticky="e", padx=20, pady=10)
        
        self.combo_filtro_tipo = ctk.CTkComboBox(
            frame_filtros,
            values=["Todas", "Corriente", "Diferida"],
            width=120,
            command=lambda e: self.cargar_transferencias()
        )
        self.combo_filtro_tipo.set("Todas")
        self.combo_filtro_tipo.pack(side="left", padx=5)
        
        # ScrollableFrame
        frame_scroll = ctk.CTkScrollableFrame(frame_lista, label_text="")
        frame_scroll.grid(row=1, column=0, sticky="nsew", padx=20, pady=10)
        frame_scroll.grid_columnconfigure(0, weight=1)
        
        self.frame_items = frame_scroll
    
    def tipo_cambiado(self, tipo):
        """Al cambiar tipo, actualizar fecha y mensaje"""
        if tipo == "Corriente":
            # Setear fecha a HOY
            self.fecha_picker.set_date(date.today())
            self.label_fecha_info.configure(
                text="Corriente = HOY",
                text_color="green"
            )
        else:  # Diferida
            # Setear fecha a mañana
            self.fecha_picker.set_date(date.today() + timedelta(days=1))
            self.label_fecha_info.configure(
                text="Diferida = FUTURA",
                text_color="orange"
            )
    
    def cargar_referencias(self):
        """Carga referencias activas"""
        try:
            referencias = Referencia.obtener_todas(solo_activas=True)
            
            if not referencias:
                self.combo_referencia.configure(
                    values=["(No hay referencias - Crear en pestaña Referencias)"]
                )
                self.combo_referencia.set("(No hay referencias - Crear en pestaña Referencias)")
                return
            
            opciones = [f"{r.codigo} - {r.descripcion or 'Sin descripción'}" for r in referencias]
            self.referencias_dict = {r.codigo: r.id for r in referencias}
            
            self.combo_referencia.configure(values=opciones)
            self.combo_referencia.set(opciones[0])
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar referencias: {e}")
    
    def cargar_contactos_combo(self):
        """Carga contactos de transferencias"""
        try:
            contactos = ContactoTransferencia.obtener_todos(solo_activos=True)
            
            if not contactos:
                self.combo_contactos.configure(
                    values=["(No hay contactos - Ir a Agenda Transferencias)"]
                )
                return
            
            self.contactos_dict = {c.cbu: c for c in contactos}
            self.contactos_list = [f"{c.nombre} - {c.banco or 'Sin banco'} - {c.cbu[:8]}..." for c in contactos]
            
            self.combo_contactos.configure(values=self.contactos_list)
            self.combo_contactos.set("(Seleccionar contacto)")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar contactos: {e}")
    
    def filtrar_contactos(self, event):
        """Filtra contactos en tiempo real"""
        termino = self.entry_busqueda.get().lower().strip()
        
        if not termino:
            self.combo_contactos.configure(values=self.contactos_list)
            return
        
        filtrados = [c for c in self.contactos_list if termino in c.lower()]
        
        if not filtrados:
            self.combo_contactos.configure(values=["(No se encontraron coincidencias)"])
        else:
            self.combo_contactos.configure(values=filtrados)
            if len(filtrados) == 1:
                self.combo_contactos.set(filtrados[0])
                self.seleccionar_contacto(filtrados[0])
    
    def seleccionar_contacto(self, seleccion):
        """Al seleccionar contacto"""
        if "(Seleccionar" in seleccion or "(No " in seleccion:
            self.contacto_seleccionado = None
            self.label_contacto_info.configure(text="")
            return
        
        try:
            # Extraer CBU parcial y buscar
            cbu_parcial = seleccion.split(" - ")[-1].replace("...", "")
            
            # Buscar contacto que coincida
            for cbu, contacto in self.contactos_dict.items():
                if cbu.startswith(cbu_parcial):
                    self.contacto_seleccionado = contacto
                    self.label_contacto_info.configure(
                        text=f"✓ {contacto.nombre} | CUIT: {contacto.cuit} | CBU: {contacto.cbu} | {contacto.banco or 'Sin banco'}",
                        text_color="green"
                    )
                    break
        except Exception as e:
            messagebox.showerror("Error", f"Error al seleccionar: {e}")
    
    def registrar_transferencia(self):
        """Registra una nueva transferencia"""
        tipo = self.combo_tipo.get()
        importe_str = self.entry_importe.get().strip()
        fecha_transferencia = self.fecha_picker.get_date()
        concepto = self.entry_concepto.get().strip()
        
        # === VALIDAR REFERENCIA ===
        
        ref_seleccion = self.combo_referencia.get()
        
        if not ref_seleccion or ref_seleccion.startswith("("):
            messagebox.showerror(
                "Referencia Requerida",
                "La referencia es obligatoria.\n"
                "Creá una en la pestaña 'Referencias'."
            )
            return
        
        try:
            codigo = ref_seleccion.split(" - ")[0]
            referencia_id = self.referencias_dict.get(codigo)
        except:
            messagebox.showerror("Error", "Error al procesar referencia")
            return
        
        # === VALIDAR CONTACTO ===
        
        if not self.contacto_seleccionado:
            messagebox.showwarning(
                "Contacto Requerido",
                "Seleccioná un beneficiario"
            )
            return
        
        # === VALIDAR IMPORTE ===
        
        if not importe_str:
            messagebox.showwarning("Campo Requerido", "Ingresá el importe")
            self.entry_importe.focus()
            return
        
        try:
            importe = parsear_importe(importe_str)
            if importe <= 0:
                raise ValueError()
        except ValueError:
            messagebox.showerror(
                "Error",
                "El importe debe ser un número mayor a 0.\n\n"
                "Formatos aceptados:\n"
                "  • 50000\n"
                "  • 50000.00\n"
                "  • 50.000,00"
            )
            return
        
        # Validar límites de importe
        validacion_importe = validar_importe(importe, "transferencia")
        if not validacion_importe['valido']:
            messagebox.showerror("Importe Inválido", validacion_importe['mensaje'])
            self.entry_importe.focus()
            return
        
        # Advertencia si el importe es muy alto
        if validacion_importe['nivel'] == 'advertencia':
            respuesta = messagebox.askyesno(
                "Importe Alto",
                validacion_importe['mensaje'],
                icon='warning'
            )
            if not respuesta:
                self.entry_importe.focus()
                return
        
        # === VALIDAR FECHA SEGÚN TIPO ===
        
        hoy = date.today()
        
        if tipo == "Corriente":
            if fecha_transferencia != hoy:
                messagebox.showerror(
                    "Fecha Incorrecta",
                    f"Las transferencias CORRIENTES deben ser de HOY.\n\n"
                    f"Hoy: {hoy.strftime('%d/%m/%Y')}\n"
                    f"Seleccionaste: {fecha_transferencia.strftime('%d/%m/%Y')}\n\n"
                    "La fecha se ajustó automáticamente."
                )
                self.fecha_picker.set_date(hoy)
                return
        else:  # Diferida
            if fecha_transferencia <= hoy:
                messagebox.showerror(
                    "Fecha Incorrecta",
                    f"Las transferencias DIFERIDAS deben ser FUTURAS.\n\n"
                    f"Hoy: {hoy.strftime('%d/%m/%Y')}\n"
                    f"Seleccionaste: {fecha_transferencia.strftime('%d/%m/%Y')}\n\n"
                    "Por favor elegí una fecha futura."
                )
                return
        
        # === REGISTRAR ===
        
        try:
            transferencia = Transferencia.crear(
                tipo=tipo,
                importe=importe,
                fecha_transferencia=fecha_transferencia,
                beneficiario_nombre=self.contacto_seleccionado.nombre,
                beneficiario_cuit=self.contacto_seleccionado.cuit,
                beneficiario_cbu=self.contacto_seleccionado.cbu,
                banco=self.contacto_seleccionado.banco or "Sin especificar",
                concepto=concepto,
                referencia_id=referencia_id
            )
            
            mensaje = (
                f"Transferencia {tipo} registrada\n\n"
                f"Importe: ${formatear_importe(importe)}\n"
                f"Beneficiario: {transferencia.beneficiario_nombre}\n"
                f"Banco: {transferencia.banco}\n"
                f"Fecha: {fecha_transferencia.strftime('%d/%m/%Y')}\n"
                f"Referencia: {ref_seleccion}"
            )
            
            messagebox.showinfo("✅ Transferencia Registrada", mensaje)
            
            self.limpiar_formulario()
            self.cargar_transferencias()
        
        except ValueError as e:
            messagebox.showerror("Error de Validación", str(e))
        except Exception as e:
            messagebox.showerror("Error", f"Error al registrar: {e}")
    
    def limpiar_formulario(self):
        """Limpia el formulario"""
        self.combo_tipo.set("Corriente")
        self.tipo_cambiado("Corriente")
        self.entry_importe.delete(0, "end")
        self.entry_concepto.delete(0, "end")
        self.entry_busqueda.delete(0, "end")
        self.combo_contactos.set("(Seleccionar contacto)")
        self.combo_contactos.configure(values=self.contactos_list)
        self.contacto_seleccionado = None
        self.label_contacto_info.configure(text="")
    
    def cargar_transferencias(self):
        """Carga y muestra transferencias"""
        for widget in self.frame_items.winfo_children():
            widget.destroy()
        
        try:
            filtro_tipo = self.combo_filtro_tipo.get()
            tipo = None if filtro_tipo == "Todas" else filtro_tipo
            
            transferencias = Transferencia.obtener_todas(tipo=tipo)
            
            if not transferencias:
                ctk.CTkLabel(
                    self.frame_items,
                    text="No hay transferencias registradas",
                    text_color="gray"
                ).pack(pady=50)
                return
            
            for idx, trans in enumerate(transferencias):
                self.crear_item_transferencia(trans, idx)
        
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar: {e}")
    
    def crear_item_transferencia(self, trans, index):
        """Crea widget de transferencia"""
        color = ("gray90", "gray20") if index % 2 == 0 else ("gray95", "gray25")
        
        item = ctk.CTkFrame(self.frame_items, fg_color=color)
        item.pack(fill="x", pady=2, padx=5)
        item.grid_columnconfigure(1, weight=1)
        
        # Emoji según tipo
        emoji = "💵" if trans.tipo == "Corriente" else "📅"
        
        ctk.CTkLabel(
            item,
            text=emoji,
            font=("Arial", 20)
        ).grid(row=0, column=0, padx=10, pady=10, rowspan=3)
        
        # Tipo
        ctk.CTkLabel(
            item,
            text=f"Transferencia {trans.tipo}",
            font=("Arial", 16, "bold"),
            anchor="w"
        ).grid(row=0, column=1, sticky="w", padx=10, pady=(10,0))
        
        # Beneficiario e importe
        ctk.CTkLabel(
            item,
            text=f"{trans.beneficiario_nombre} | ${formatear_importe(trans.importe)}",
            font=("Arial", 11),
            text_color="gray",
            anchor="w"
        ).grid(row=1, column=1, sticky="w", padx=10)
        
        # Info adicional
        from datetime import datetime
        fecha_obj = datetime.strptime(trans.fecha_transferencia, "%Y-%m-%d").date()
        info = f"Fecha: {fecha_obj.strftime('%d/%m/%Y')} | {trans.banco}"
        
        if trans.concepto:
            info += f" | {trans.concepto}"
        
        # Referencia
        if trans.referencia_id:
            try:
                ref = Referencia.obtener_por_id(trans.referencia_id)
                if ref:
                    info += f" | Ref: {ref.codigo}"
            except:
                pass
        
        ctk.CTkLabel(
            item,
            text=info,
            font=("Arial", 10),
            text_color="gray60",
            anchor="w"
        ).grid(row=2, column=1, sticky="w", padx=10, pady=(0,10))
        
        # Botón eliminar (solo si no está en planilla)
        if not trans.planilla_id:
            btn_eliminar = ctk.CTkButton(
                item,
                text="Eliminar",
                width=90,
                fg_color="red",
                command=lambda t=trans: self.eliminar_transferencia(t)
            )
            btn_eliminar.grid(row=0, column=2, rowspan=3, padx=10)
        else:
            ctk.CTkLabel(
                item,
                text="En planilla",
                text_color="green"
            ).grid(row=0, column=2, rowspan=3, padx=10)
    
    def eliminar_transferencia(self, trans):
        """Elimina una transferencia"""
        respuesta = messagebox.askyesno(
            "Confirmar Eliminación",
            f"¿Eliminar transferencia de ${formatear_importe(trans.importe)}?\n"
            f"Beneficiario: {trans.beneficiario_nombre}\n\n"
            "Esta acción no se puede deshacer."
        )
        
        if respuesta:
            try:
                trans.eliminar()
                messagebox.showinfo("✅ Eliminada", "Transferencia eliminada")
                self.cargar_transferencias()
            except ValueError as e:
                messagebox.showerror("Error", str(e))
            except Exception as e:
                messagebox.showerror("Error", f"Error al eliminar: {e}")