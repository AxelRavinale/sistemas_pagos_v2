"""
============================================================================
UI - EMISIÓN DE CHEQUES (VERSIÓN COMPLETA CON REFERENCIA OBLIGATORIA)
============================================================================
Mejoras incluidas:
- ✅ Búsqueda de contactos en tiempo real
- ✅ Fecha de pago para Diferidos
- ✅ Selector de referencia (OBLIGATORIO)
- ✅ Auto-detección de banco por CBU (si es necesario)
============================================================================
"""

import customtkinter as ctk
from tkinter import messagebox
from tkcalendar import DateEntry
from models.cheque import Cheque
from models.agenda import ContactoCheque
from models.referencia import Referencia
from datetime import date, timedelta
from utils.formatos import parsear_importe, formatear_importe
from utils.validaciones_rango import validar_disponibilidad_tipo, obtener_disponibilidad_rango
from config.limites import validar_importe


class TabEmisionCheques(ctk.CTkFrame):
    """Pestaña de emisión de cheques con referencia obligatoria"""
    
    def __init__(self, parent):
        super().__init__(parent)
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        self.contacto_seleccionado = None
        self.contactos_dict = {}
        self.referencias_dict = {}
        
        self.crear_interfaz()
        self.cargar_cheques()
    
    def crear_interfaz(self):
        """Construye la interfaz completa"""
        
        # ============================================================
        # FORMULARIO NUEVO CHEQUE
        # ============================================================
        
        frame_nuevo = ctk.CTkFrame(self)
        frame_nuevo.grid(row=0, column=0, padx=20, pady=(10, 5), sticky="ew")
        
        ctk.CTkLabel(
            frame_nuevo,
            text="💵 Nuevo Cheque",
            font=("Arial", 18, "bold")
        ).pack(pady=10)
        
        form = ctk.CTkFrame(frame_nuevo)
        form.pack(fill="x", padx=20, pady=10)
        
        # --- FILA 0: Tipo, Importe, Fecha de Pago (si Diferido) ---
        
        ctk.CTkLabel(form, text="Tipo:", font=("Arial", 12)).grid(
            row=0, column=0, padx=10, pady=10, sticky="w"
        )
        
        self.combo_tipo = ctk.CTkComboBox(
            form,
            values=["Común", "Diferido"],
            width=150,
            state="readonly",
            command=self.tipo_cambiado
        )
        self.combo_tipo.set("Común")
        self.combo_tipo.grid(row=0, column=1, padx=10, pady=10, sticky="w")
        
        ctk.CTkLabel(form, text="Importe:", font=("Arial", 12)).grid(
            row=0, column=2, padx=10, pady=10, sticky="w"
        )
        
        self.entry_importe = ctk.CTkEntry(form, width=150, placeholder_text="50000.00")
        self.entry_importe.grid(row=0, column=3, padx=10, pady=10, sticky="w")
        
        # Fecha de Pago (solo para Diferidos)
        self.label_fecha_pago = ctk.CTkLabel(form, text="Fecha de Pago:", font=("Arial", 12))
        self.label_fecha_pago.grid(row=0, column=4, padx=10, pady=10, sticky="w")
        self.label_fecha_pago.grid_remove()
        
        self.fecha_pago_picker = DateEntry(
            form,
            width=15,
            background='darkblue',
            foreground='white',
            borderwidth=2,
            date_pattern='dd/mm/yyyy',
            mindate=date.today() + timedelta(days=1)
        )
        self.fecha_pago_picker.grid(row=0, column=5, padx=10, pady=10, sticky="w")
        self.fecha_pago_picker.grid_remove()
        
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
        self.combo_referencia.grid(row=1, column=1, columnspan=5, padx=10, pady=10, sticky="w")
        
        # Cargar referencias disponibles
        self.cargar_referencias()
        
        # --- FILA 2: Beneficiario (búsqueda) ---
        
        ctk.CTkLabel(form, text="Beneficiario: *", font=("Arial", 12, "bold")).grid(
            row=2, column=0, padx=10, pady=10, sticky="w"
        )
        
        frame_beneficiario = ctk.CTkFrame(form)
        frame_beneficiario.grid(row=2, column=1, columnspan=5, padx=10, pady=10, sticky="w")
        
        self.entry_busqueda = ctk.CTkEntry(
            frame_beneficiario,
            width=250,
            placeholder_text="Escribí para buscar..."
        )
        self.entry_busqueda.pack(side="left", padx=(0, 10))
        self.entry_busqueda.bind('<KeyRelease>', self.filtrar_contactos)
        
        self.combo_contactos = ctk.CTkComboBox(
            frame_beneficiario,
            values=["(Cargar contactos...)"],
            width=350,
            command=self.seleccionar_contacto
        )
        self.combo_contactos.pack(side="left")
        
        # Cargar contactos
        self.cargar_contactos_combo()
        
        # Label de contacto seleccionado
        self.label_contacto_nombre = ctk.CTkLabel(form, text="", text_color="gray")
        self.label_contacto_nombre.grid(row=3, column=1, columnspan=5, padx=10, sticky="w")
        
        # --- FILA 4: Concepto ---
        
        ctk.CTkLabel(form, text="Concepto:", font=("Arial", 12)).grid(
            row=4, column=0, padx=10, pady=10, sticky="w"
        )
        
        self.entry_concepto = ctk.CTkEntry(form, width=600, placeholder_text="Pago de servicios")
        self.entry_concepto.grid(row=4, column=1, columnspan=5, padx=10, pady=10, sticky="w")
        
        # Botón emitir
        self.btn_emitir = ctk.CTkButton(
            frame_nuevo,
            text="✅ Emitir Cheque",
            font=("Arial", 14, "bold"),
            height=40,
            command=self.emitir_cheque
        )
        self.btn_emitir.pack(pady=15)
        
        # ============================================================
        # LISTA DE CHEQUES
        # ============================================================
        
        frame_lista = ctk.CTkFrame(self)
        frame_lista.grid(row=1, column=0, padx=20, pady=(0,10), sticky="nsew")
        frame_lista.grid_columnconfigure(0, weight=1)
        frame_lista.grid_rowconfigure(1, weight=1)
        
        ctk.CTkLabel(
            frame_lista,
            text="📋 Cheques Emitidos",
            font=("Arial", 18, "bold")
        ).grid(row=0, column=0, pady=10, sticky="w", padx=20)
        
        # Filtros
        frame_filtros = ctk.CTkFrame(frame_lista)
        frame_filtros.grid(row=0, column=0, sticky="e", padx=20, pady=10)
        
        # Campo de búsqueda
        self.entry_busqueda = ctk.CTkEntry(
            frame_filtros,
            width=200,
            placeholder_text="🔍 Buscar cheque..."
        )
        self.entry_busqueda.pack(side="left", padx=5)
        self.entry_busqueda.bind('<KeyRelease>', lambda e: self.cargar_cheques())
        
        self.combo_filtro_tipo = ctk.CTkComboBox(
            frame_filtros,
            values=["Todos", "Común", "Diferido"],
            width=120,
            command=lambda e: self.cargar_cheques()
        )
        self.combo_filtro_tipo.set("Todos")
        self.combo_filtro_tipo.pack(side="left", padx=5)
        
        self.combo_filtro_estado = ctk.CTkComboBox(
            frame_filtros,
            values=["Todos", "emitido", "entregado", "cobrado", "anulado"],
            width=120,
            command=lambda e: self.cargar_cheques()
        )
        self.combo_filtro_estado.set("Todos")
        self.combo_filtro_estado.pack(side="left", padx=5)
        
        # Combo ordenar
        self.combo_ordenar = ctk.CTkComboBox(
            frame_filtros,
            values=["Más recientes", "Más antiguos", "Mayor importe", "Menor importe"],
            width=140,
            command=lambda e: self.cargar_cheques()
        )
        self.combo_ordenar.set("Más recientes")
        self.combo_ordenar.pack(side="left", padx=5)
        
        # ScrollableFrame
        frame_scroll = ctk.CTkScrollableFrame(frame_lista, label_text="")
        frame_scroll.grid(row=1, column=0, sticky="nsew", padx=20, pady=10)
        frame_scroll.grid_columnconfigure(0, weight=1)
        
        self.frame_items = frame_scroll
    
    def tipo_cambiado(self, tipo):
        """Al cambiar tipo, mostrar/ocultar fecha de pago y validar disponibilidad"""
        if tipo == "Diferido":
            self.label_fecha_pago.grid()
            self.fecha_pago_picker.grid()
        else:
            self.label_fecha_pago.grid_remove()
            self.fecha_pago_picker.grid_remove()
        
        # Validar disponibilidad del tipo seleccionado
        validacion = validar_disponibilidad_tipo(tipo)
        
        if validacion['nivel'] == 'error':
            messagebox.showerror("Sin Rangos Disponibles", validacion['mensaje'])
        elif validacion['nivel'] == 'advertencia':
            messagebox.showwarning("Pocos Cheques Disponibles", validacion['mensaje'])
    
    def cargar_referencias(self):
        """Carga referencias activas en el combo"""
        try:
            referencias = Referencia.obtener_todas(solo_activas=True)
            
            if not referencias:
                self.combo_referencia.configure(
                    values=["(No hay referencias - Crear en pestaña Referencias)"]
                )
                self.combo_referencia.set("(No hay referencias - Crear en pestaña Referencias)")
                messagebox.showwarning(
                    "Referencias Requeridas",
                    "Necesitás crear al menos una referencia antes de emitir cheques.\n\n"
                    "Andá a la pestaña 'Referencias' y creá una."
                )
                return
            
            # Crear lista de opciones
            opciones = [f"{r.codigo} - {r.descripcion or 'Sin descripción'}" for r in referencias]
            
            # Guardar diccionario para búsqueda rápida
            self.referencias_dict = {r.codigo: r.id for r in referencias}
            
            # Configurar combo
            self.combo_referencia.configure(values=opciones)
            self.combo_referencia.set(opciones[0])  # Seleccionar primera
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar referencias: {e}")
            self.combo_referencia.configure(values=["(Error al cargar referencias)"])
    
    def cargar_contactos_combo(self):
        """Carga contactos en memoria para búsqueda rápida"""
        try:
            contactos = ContactoCheque.obtener_todos(solo_activos=True)
            
            if not contactos:
                self.combo_contactos.configure(values=["(No hay contactos - Ir a Agenda)"])
                return
            
            # Guardar en diccionario CUIT → Contacto
            self.contactos_dict = {c.cuit: c for c in contactos}
            
            # Crear lista de opciones
            self.contactos_list = [f"{c.nombre} - {c.cuit}" for c in contactos]
            
            # Configurar combo
            self.combo_contactos.configure(values=self.contactos_list)
            self.combo_contactos.set("(Seleccionar contacto)")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar contactos: {e}")
    
    def filtrar_contactos(self, event):
        """Filtra contactos mientras el usuario escribe"""
        termino = self.entry_busqueda.get().lower().strip()
        
        if not termino:
            self.combo_contactos.configure(values=self.contactos_list)
            return
        
        filtrados = [
            contacto for contacto in self.contactos_list
            if termino in contacto.lower()
        ]
        
        if not filtrados:
            self.combo_contactos.configure(values=["(No se encontraron coincidencias)"])
        else:
            self.combo_contactos.configure(values=filtrados)
            if len(filtrados) == 1:
                self.combo_contactos.set(filtrados[0])
                self.seleccionar_contacto(filtrados[0])
    
    def seleccionar_contacto(self, seleccion):
        """Al seleccionar contacto del combo"""
        if "(Seleccionar" in seleccion or "(No " in seleccion:
            self.contacto_seleccionado = None
            self.label_contacto_nombre.configure(text="")
            return
        
        try:
            cuit = seleccion.split(" - ")[-1]
            contacto = self.contactos_dict.get(cuit)
            
            if contacto:
                self.contacto_seleccionado = contacto
                self.label_contacto_nombre.configure(
                    text=f"✓ {contacto.nombre} | CUIT: {contacto.cuit}",
                    text_color="green"
                )
        except Exception as e:
            messagebox.showerror("Error", f"Error al seleccionar: {e}")
    
    def emitir_cheque(self):
        """Emite un nuevo cheque con todas las validaciones"""
        tipo = self.combo_tipo.get()
        importe_str = self.entry_importe.get().strip()
        concepto = self.entry_concepto.get().strip()
        
        # ============================================================
        # VALIDACIÓN 1: REFERENCIA (OBLIGATORIA)
        # ============================================================
        
        ref_seleccion = self.combo_referencia.get()
        
        if not ref_seleccion or ref_seleccion.startswith("("):
            messagebox.showerror(
                "Referencia Requerida",
                "La referencia es obligatoria.\n\n"
                "Seleccioná una referencia de la lista.\n"
                "Si no hay referencias, creá una en la pestaña 'Referencias'."
            )
            self.combo_referencia.focus()
            return
        
        # Extraer código y obtener ID
        try:
            codigo = ref_seleccion.split(" - ")[0]
            referencia_id = self.referencias_dict.get(codigo)
            
            if not referencia_id:
                messagebox.showerror("Error", "Referencia inválida. Recargá la página.")
                return
        except:
            messagebox.showerror("Error", "Error al procesar la referencia.")
            return
        
        # ============================================================
        # VALIDACIÓN 2: CONTACTO
        # ============================================================
        
        if not self.contacto_seleccionado:
            messagebox.showwarning(
                "Contacto Requerido",
                "Por favor selecciona un beneficiario"
            )
            self.entry_busqueda.focus()
            return
        
        # ============================================================
        # VALIDACIÓN 3: IMPORTE
        # ============================================================
        
        if not importe_str:
            messagebox.showwarning("Campo Requerido", "Ingresa el importe")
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
            self.entry_importe.focus()
            return
        
        # Validar límites de importe
        validacion_importe = validar_importe(importe, "cheque")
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
        
        # ============================================================
        # VALIDACIÓN 4: FECHA DE PAGO (si es Diferido)
        # ============================================================
        
        fecha_pago = None
        if tipo == "Diferido":
            fecha_pago = self.fecha_pago_picker.get_date()
            hoy = date.today()
            
            # Validar que sea futura
            if fecha_pago <= hoy:
                messagebox.showerror(
                    "Fecha Inválida",
                    "La fecha de pago debe ser posterior a hoy.\n\n"
                    f"Hoy: {hoy.strftime('%d/%m/%Y')}\n"
                    f"Seleccionaste: {fecha_pago.strftime('%d/%m/%Y')}"
                )
                return
            
            # Validar plazo mínimo (1 día)
            dias_diferencia = (fecha_pago - hoy).days
            if dias_diferencia < 1:
                messagebox.showerror(
                    "Plazo Muy Corto",
                    "El cheque diferido debe tener al menos 1 día de diferimiento."
                )
                return
            
            # Advertencia si el plazo es muy largo (más de 1 año)
            if dias_diferencia > 365:
                respuesta = messagebox.askyesno(
                    "Plazo Muy Largo",
                    f"La fecha de pago es en {dias_diferencia} días ({dias_diferencia//365} años).\n\n"
                    f"Fecha: {fecha_pago.strftime('%d/%m/%Y')}\n\n"
                    "¿Estás seguro de que es correcta?",
                    icon='warning'
                )
                if not respuesta:
                    return
        
        # ============================================================
        # EMITIR CHEQUE
        # ============================================================
        
        try:
            cheque = Cheque.crear(
                tipo=tipo,
                importe=importe,
                fecha_emision=date.today(),
                beneficiario_nombre=self.contacto_seleccionado.nombre,
                beneficiario_cuit=self.contacto_seleccionado.cuit,
                concepto=concepto,
                fecha_pago=fecha_pago,
                referencia_id=referencia_id  # ← REFERENCIA INCLUIDA
            )
            
            # Mensaje de éxito
            mensaje = (
                f"Cheque {tipo} #{cheque.numero_cheque}\n"
                f"Importe: ${formatear_importe(importe)}\n"
                f"Beneficiario: {cheque.beneficiario_nombre}\n"
                f"Referencia: {ref_seleccion}"
            )
            
            if tipo == "Diferido":
                mensaje += f"\nFecha de pago: {fecha_pago.strftime('%d/%m/%Y')}"
            
            messagebox.showinfo("✅ Cheque Emitido", mensaje)
            
            self.limpiar_formulario()
            self.cargar_cheques()
        
        except ValueError as e:
            messagebox.showerror("Error de Validación", str(e))
        except Exception as e:
            messagebox.showerror("Error", f"Error al emitir: {e}")
    
    def limpiar_formulario(self):
        """Limpia el formulario"""
        self.combo_tipo.set("Común")
        self.tipo_cambiado("Común")
        self.entry_importe.delete(0, "end")
        self.entry_concepto.delete(0, "end")
        self.entry_busqueda.delete(0, "end")
        self.combo_contactos.set("(Seleccionar contacto)")
        self.combo_contactos.configure(values=self.contactos_list)
        # Mantener referencia seleccionada (no limpiar)
        self.contacto_seleccionado = None
        self.label_contacto_nombre.configure(text="")
        self.entry_importe.focus()
    
    def cargar_cheques(self):
        """Carga y muestra cheques con filtros, búsqueda y ordenamiento"""
        for widget in self.frame_items.winfo_children():
            widget.destroy()
        
        try:
            filtro_tipo = self.combo_filtro_tipo.get()
            filtro_estado = self.combo_filtro_estado.get()
            
            tipo = None if filtro_tipo == "Todos" else filtro_tipo
            estado = None if filtro_estado == "Todos" else filtro_estado
            
            cheques = Cheque.obtener_todos(tipo=tipo, estado=estado)
            
            # Aplicar búsqueda
            if hasattr(self, 'entry_busqueda'):
                busqueda = self.entry_busqueda.get().strip().lower()
                if busqueda:
                    cheques = [
                        c for c in cheques
                        if busqueda in str(c.numero_cheque).lower()
                        or busqueda in c.beneficiario_nombre.lower()
                        or busqueda in str(c.importe)
                        or busqueda in (c.concepto or "").lower()
                    ]
            
            # Aplicar ordenamiento
            if hasattr(self, 'combo_ordenar'):
                orden = self.combo_ordenar.get()
                if orden == "Más recientes":
                    cheques.sort(key=lambda c: c.fecha_emision, reverse=True)
                elif orden == "Más antiguos":
                    cheques.sort(key=lambda c: c.fecha_emision)
                elif orden == "Mayor importe":
                    cheques.sort(key=lambda c: c.importe, reverse=True)
                elif orden == "Menor importe":
                    cheques.sort(key=lambda c: c.importe)
            
            if not cheques:
                mensaje = "No hay cheques" if not hasattr(self, 'entry_busqueda') or not self.entry_busqueda.get().strip() else "No se encontraron cheques con ese criterio"
                ctk.CTkLabel(
                    self.frame_items,
                    text=mensaje,
                    text_color="gray"
                ).pack(pady=50)
                return
            
            for idx, cheque in enumerate(cheques):
                self.crear_item_cheque(cheque, idx)
        
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar: {e}")
    
    def crear_item_cheque(self, cheque, index):
        """Crea widget de cheque con referencia"""
        color = ("gray90", "gray20") if index % 2 == 0 else ("gray95", "gray25")
        
        item = ctk.CTkFrame(self.frame_items, fg_color=color)
        item.pack(fill="x", pady=2, padx=5)
        item.grid_columnconfigure(1, weight=1)
        
        # Estado visual y color de fondo
        estados_emoji = {
            'emitido_pendiente': '⏳',
            'emitido': '📄',
            'emitido_correcto': '✅',
            'entregado': '✉️',
            'cargado_sistema': '🏦',
            'cobrado': '🏦',
            'sin_usar': '🚫',
            'anulado': '❌'
        }
        estados_color = {
            'emitido_pendiente': "#1E3A5F",
            'emitido_correcto': "#1A3A2A",
            'cargado_sistema': "#1A2A1A",
            'sin_usar': "#3A1A1A",
            'anulado': "#3A1A1A",
        }
        bg_color = estados_color.get(cheque.estado, color)
        item.configure(fg_color=bg_color)
        
        ctk.CTkLabel(
            item,
            text=estados_emoji.get(cheque.estado, '📄'),
            font=("Arial", 20)
        ).grid(row=0, column=0, padx=10, pady=10, rowspan=3)
        
        # Número y tipo — si no tiene número, mostrar "(pendiente)"
        num_texto = f"#{cheque.numero_cheque}" if cheque.numero_cheque else "(sin número — asigna al descargar)"
        ctk.CTkLabel(
            item,
            text=f"Echeq {cheque.tipo} {num_texto}",
            font=("Arial", 16, "bold"),
            anchor="w"
        ).grid(row=0, column=1, sticky="w", padx=10, pady=(10,0))
        
        # Beneficiario e importe
        ctk.CTkLabel(
            item,
            text=f"{cheque.beneficiario_nombre} | ${formatear_importe(cheque.importe)}",
            font=("Arial", 11),
            text_color="gray",
            anchor="w"
        ).grid(row=1, column=1, sticky="w", padx=10)
        
        # Estado, concepto y fecha de pago
        info_adicional = f"{cheque.estado}"
        if cheque.concepto:
            info_adicional += f" | {cheque.concepto}"
        if cheque.fecha_pago:
            from datetime import datetime
            fecha_obj = datetime.strptime(cheque.fecha_pago, "%Y-%m-%d").date()
            info_adicional += f" | Pago: {fecha_obj.strftime('%d/%m/%Y')}"
        
        # Mostrar referencia si existe
        if hasattr(cheque, 'referencia_id') and cheque.referencia_id:
            try:
                ref = Referencia.obtener_por_id(cheque.referencia_id)
                if ref:
                    info_adicional += f" | Ref: {ref.codigo}"
            except:
                pass
        
        ctk.CTkLabel(
            item,
            text=info_adicional,
            font=("Arial", 10),
            text_color="gray60",
            anchor="w"
        ).grid(row=2, column=1, sticky="w", padx=10, pady=(0,10))
        
        # Botones según estado
        btn_frame = ctk.CTkFrame(item, fg_color="transparent")
        btn_frame.grid(row=0, column=2, rowspan=3, padx=10)

        # Editar siempre disponible (excepto si ya está sin_usar o anulado)
        if cheque.estado not in ['anulado', 'sin_usar']:
            ctk.CTkButton(
                btn_frame,
                text="✏️ Editar",
                width=90,
                fg_color="#F39C12", hover_color="#E67E22",
                command=lambda c=cheque: self.editar_cheque(c)
            ).pack(side="left", padx=2)

        # Marcar Correcto (para emitido_correcto)
        if cheque.estado == 'emitido_correcto':
            ctk.CTkButton(
                btn_frame,
                text="🏦 Cargado",
                width=100,
                fg_color="#10B981", hover_color="#059669",
                command=lambda c=cheque: self.cambiar_estado(c, 'cargado')
            ).pack(side="left", padx=2)

        # Sin Usar: para cheques pendientes que fallaron
        # Solo disponible si tiene número (fue descargado) o está pendiente
        if cheque.estado in ['emitido_pendiente', 'emitido_correcto', 'emitido']:
            ctk.CTkButton(
                btn_frame,
                text="🚫 Sin Usar",
                width=100,
                fg_color="#6B7280", hover_color="#4B5563",
                command=lambda c=cheque: self.marcar_sin_usar(c)
            ).pack(side="left", padx=2)

        if cheque.estado not in ['anulado', 'sin_usar']:
            ctk.CTkButton(
                btn_frame,
                text="❌ Anular",
                width=90,
                fg_color="#EF4444", hover_color="#DC2626",
                command=lambda c=cheque: self.cambiar_estado(c, 'anular')
            ).pack(side="left", padx=2)

    def marcar_sin_usar(self, cheque):
        """
        Marca un cheque como sin usar.

        Si el cheque ya tenía número asignado (fue descargado), pregunta
        si quiere registrar ese número manualmente para control.
        Si no tenía número, simplemente lo marca como sin_usar.

        IMPORTANTE: Esto NO devuelve el número al rango ni cambia la
        correlatividad. Solo saca el cheque del flujo normal.
        """
        if cheque.numero_cheque:
            # El cheque ya tenía número asignado
            ventana = ctk.CTkToplevel(self)
            ventana.title("Marcar Sin Usar")
            ventana.geometry("420x230")
            ventana.transient(self)
            ventana.grab_set()
            ventana.update_idletasks()
            x = (ventana.winfo_screenwidth() // 2) - 210
            y = (ventana.winfo_screenheight() // 2) - 115
            ventana.geometry(f"+{x}+{y}")

            frame = ctk.CTkFrame(ventana)
            frame.pack(fill="both", expand=True, padx=20, pady=20)

            ctk.CTkLabel(
                frame,
                text=f"🚫 Marcar Echeq #{cheque.numero_cheque} como Sin Usar",
                font=("Segoe UI", 13, "bold")
            ).pack(pady=(10, 5))

            ctk.CTkLabel(
                frame,
                text="Este cheque ya tiene número asignado. Podés confirmar el\n"
                     "número o ingresar uno diferente (solo a fines informativos).",
                font=("Segoe UI", 11), text_color="gray", justify="center"
            ).pack(pady=5)

            entry_num = ctk.CTkEntry(frame, width=200, placeholder_text="Número del cheque")
            entry_num.insert(0, str(cheque.numero_cheque))
            entry_num.pack(pady=10)

            def confirmar():
                try:
                    num = int(entry_num.get().strip()) if entry_num.get().strip() else cheque.numero_cheque
                    from models.cheque import Cheque as ChequeModel
                    ChequeModel.marcar_sin_usar(cheque.id, num)
                    messagebox.showinfo("✅", f"Echeq marcado como sin usar (número {num} registrado)")
                    ventana.destroy()
                    self.cargar_cheques()
                except Exception as e:
                    messagebox.showerror("Error", str(e))

            btn_f = ctk.CTkFrame(frame, fg_color="transparent")
            btn_f.pack(pady=5)
            ctk.CTkButton(btn_f, text="✅ Confirmar", width=130, fg_color="#EF4444",
                          command=confirmar).pack(side="left", padx=5)
            ctk.CTkButton(btn_f, text="Cancelar", width=100, fg_color="#6B7280",
                          command=ventana.destroy).pack(side="left", padx=5)
        else:
            # Sin número aún — simplemente marcar
            resp = messagebox.askyesno(
                "Marcar Sin Usar",
                f"¿Marcar este echeq de {cheque.beneficiario_nombre} como sin usar?\n\n"
                "Como no tiene número asignado, no afectará ningún rango.\n"
                "No aparecerá en futuras planillas."
            )
            if resp:
                from models.cheque import Cheque as ChequeModel
                ChequeModel.marcar_sin_usar(cheque.id)
                self.cargar_cheques()

    def cambiar_estado(self, cheque, accion):
        """Cambia estado del cheque"""
        try:
            if accion == 'cargado':
                cheque.marcar_cargado_sistema()
                mensaje = "Cheque marcado como cargado en sistema bancario"
            elif accion == 'anular':
                respuesta = messagebox.askyesno(
                    "Confirmar Anulación",
                    f"¿Anular este echeq de {cheque.beneficiario_nombre}?\n"
                    "Esta acción no se puede deshacer."
                )
                if not respuesta:
                    return
                cheque.anular()
                mensaje = "Cheque anulado"
            else:
                mensaje = "Acción no reconocida"

            messagebox.showinfo("✅ Estado Actualizado", mensaje)
            self.cargar_cheques()

        except ValueError as e:
            messagebox.showerror("Error", str(e))
        except Exception as e:
            messagebox.showerror("Error", f"Error al cambiar estado: {e}")

    
    def editar_cheque(self, cheque):
        """Abre ventana para editar beneficiario y concepto del cheque"""
        # Crear ventana modal
        ventana = ctk.CTkToplevel(self)
        ventana.title(f"Editar Cheque #{cheque.numero_cheque}")
        ventana.geometry("500x300")
        ventana.transient(self)
        ventana.grab_set()
        
        # Centrar ventana
        ventana.update_idletasks()
        x = (ventana.winfo_screenwidth() // 2) - (500 // 2)
        y = (ventana.winfo_screenheight() // 2) - (300 // 2)
        ventana.geometry(f"+{x}+{y}")
        
        # Frame principal
        frame = ctk.CTkFrame(ventana)
        frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Título
        ctk.CTkLabel(
            frame,
            text=f"✏️ Editar Cheque #{cheque.numero_cheque}",
            font=("Arial", 16, "bold")
        ).pack(pady=10)
        
        # Info no editable
        info_frame = ctk.CTkFrame(frame)
        info_frame.pack(fill="x", pady=10)
        
        from utils.formatos import formatear_importe
        ctk.CTkLabel(
            info_frame,
            text=f"Tipo: {cheque.tipo} | Importe: ${formatear_importe(cheque.importe)} | Estado: {cheque.estado}",
            text_color="gray"
        ).pack(pady=5)
        
        # Beneficiario
        ctk.CTkLabel(frame, text="Beneficiario:", font=("Arial", 12, "bold")).pack(anchor="w", pady=(10,5))
        entry_beneficiario = ctk.CTkEntry(frame, width=400)
        entry_beneficiario.insert(0, cheque.beneficiario_nombre)
        entry_beneficiario.pack(pady=5)
        
        # Concepto
        ctk.CTkLabel(frame, text="Concepto:", font=("Arial", 12, "bold")).pack(anchor="w", pady=(10,5))
        entry_concepto = ctk.CTkEntry(frame, width=400)
        if cheque.concepto:
            entry_concepto.insert(0, cheque.concepto)
        entry_concepto.pack(pady=5)
        
        # Botones
        btn_frame = ctk.CTkFrame(frame, fg_color="transparent")
        btn_frame.pack(pady=20)
        
        def guardar_cambios():
            nuevo_beneficiario = entry_beneficiario.get().strip()
            nuevo_concepto = entry_concepto.get().strip()
            
            if not nuevo_beneficiario:
                messagebox.showerror("Error", "El beneficiario no puede estar vacío")
                return
            
            try:
                cheque.beneficiario_nombre = nuevo_beneficiario
                cheque.concepto = nuevo_concepto if nuevo_concepto else None
                cheque.actualizar()
                
                messagebox.showinfo("✅ Guardado", "Cheque actualizado correctamente")
                ventana.destroy()
                self.cargar_cheques()
            
            except Exception as e:
                messagebox.showerror("Error", f"Error al guardar: {e}")
        
        ctk.CTkButton(
            btn_frame,
            text="💾 Guardar",
            width=120,
            fg_color="#2ECC71",
            command=guardar_cambios
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            btn_frame,
            text="❌ Cancelar",
            width=120,
            fg_color="#95A5A6",
            command=ventana.destroy
        ).pack(side="left", padx=5)