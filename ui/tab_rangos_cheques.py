"""
============================================================================
UI - PESTAÑA RANGOS DE CHEQUES (VERSIÓN EDUCATIVA)
============================================================================
Interfaz para gestionar rangos de cheques (chequeras).

FUNCIONALIDADES:
- Crear nuevo rango
- Ver lista de rangos
- Ver estadísticas (usados, disponibles, %)
- Activar/desactivar rangos

CONCEPTOS NUEVOS:
- Progress bar (barra de progreso)
- Formateo de porcentajes
- Colores condicionales (verde/amarillo/rojo según uso)
============================================================================
"""

import customtkinter as ctk
from tkinter import messagebox
from models.rango_cheque import RangoCheque


class TabRangosCheques(ctk.CTkFrame):
    """Pestaña de gestión de rangos de cheques"""
    
    def __init__(self, parent):
        super().__init__(parent)
        
        # Configurar grid responsive
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        self.crear_interfaz()
        self.cargar_rangos()
    
    def crear_interfaz(self):
        """Construye todos los widgets de la interfaz"""
        
        # ====================================================================
        # SECCIÓN 1: NUEVO RANGO
        # ====================================================================
        
        frame_nuevo = ctk.CTkFrame(self)
        frame_nuevo.grid(row=0, column=0, padx=20, pady=(10, 5), sticky="ew")
        
        # Título
        label_titulo = ctk.CTkLabel(
            frame_nuevo,
            text="📋 Nuevo Rango de Cheques",
            font=("Arial", 18, "bold")
        )
        label_titulo.pack(pady=10)
        
        # Formulario
        form_frame = ctk.CTkFrame(frame_nuevo)
        form_frame.pack(fill="x", padx=20, pady=10)
        
        # --- Tipo ---
        ctk.CTkLabel(
            form_frame,
            text="Tipo:",
            font=("Arial", 12)
        ).grid(row=0, column=0, padx=10, pady=10, sticky="w")
        
        self.combo_tipo = ctk.CTkComboBox(
            form_frame,
            values=["Común", "Diferido"],
            width=200,
            state="readonly"
        )
        self.combo_tipo.set("Común")  # Valor por defecto
        self.combo_tipo.grid(row=0, column=1, padx=10, pady=10, sticky="w")
        
        # --- Número de Orden ---
        ctk.CTkLabel(
            form_frame,
            text="Número de Orden:",
            font=("Arial", 12)
        ).grid(row=0, column=2, padx=10, pady=10, sticky="w")
        
        self.entry_orden = ctk.CTkEntry(
            form_frame,
            width=100,
            placeholder_text="1"
        )
        self.entry_orden.grid(row=0, column=3, padx=10, pady=10, sticky="w")
        
        # --- Número Inicial ---
        ctk.CTkLabel(
            form_frame,
            text="Del número:",
            font=("Arial", 12)
        ).grid(row=1, column=0, padx=10, pady=10, sticky="w")
        
        self.entry_inicial = ctk.CTkEntry(
            form_frame,
            width=150,
            placeholder_text="10000"
        )
        self.entry_inicial.grid(row=1, column=1, padx=10, pady=10, sticky="w")
        
        # --- Número Final ---
        ctk.CTkLabel(
            form_frame,
            text="Al número:",
            font=("Arial", 12)
        ).grid(row=1, column=2, padx=10, pady=10, sticky="w")
        
        self.entry_final = ctk.CTkEntry(
            form_frame,
            width=150,
            placeholder_text="10024"
        )
        self.entry_final.grid(row=1, column=3, padx=10, pady=10, sticky="w")
        
        # Label de cálculo automático
        self.label_cantidad = ctk.CTkLabel(
            form_frame,
            text="",
            font=("Arial", 12),
            text_color="gray"
        )
        self.label_cantidad.grid(row=1, column=4, padx=10, pady=10, sticky="w")
        
        # Bind para calcular automáticamente
        self.entry_inicial.bind('<KeyRelease>', lambda e: self.calcular_cantidad())
        self.entry_final.bind('<KeyRelease>', lambda e: self.calcular_cantidad())
        
        # Botón crear
        self.btn_crear = ctk.CTkButton(
            frame_nuevo,
            text="✅ Crear Rango",
            font=("Arial", 14, "bold"),
            height=40,
            command=self.crear_rango
        )
        self.btn_crear.pack(pady=15)
        
        # ====================================================================
        # SECCIÓN 2: LISTA DE RANGOS
        # ====================================================================
        
        frame_lista = ctk.CTkFrame(self)
        frame_lista.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="nsew")
        frame_lista.grid_columnconfigure(0, weight=1)
        frame_lista.grid_rowconfigure(1, weight=1)
        
        # Título
        label_titulo_lista = ctk.CTkLabel(
            frame_lista,
            text="📚 Rangos Existentes",
            font=("Arial", 18, "bold")
        )
        label_titulo_lista.grid(row=0, column=0, pady=10, sticky="w", padx=20)
        
        # Filtros
        frame_filtros = ctk.CTkFrame(frame_lista)
        frame_filtros.grid(row=0, column=0, sticky="e", padx=20, pady=10)
        
        ctk.CTkLabel(
            frame_filtros,
            text="Filtrar:",
            font=("Arial", 12)
        ).pack(side="left", padx=5)
        
        self.combo_filtro_tipo = ctk.CTkComboBox(
            frame_filtros,
            values=["Todos", "Común", "Diferido"],
            width=120,
            command=lambda e: self.cargar_rangos()
        )
        self.combo_filtro_tipo.set("Todos")
        self.combo_filtro_tipo.pack(side="left", padx=5)
        
        # ScrollableFrame para items
        frame_scroll = ctk.CTkScrollableFrame(
            frame_lista,
            label_text=""
        )
        frame_scroll.grid(row=1, column=0, sticky="nsew", padx=20, pady=10)
        frame_scroll.grid_columnconfigure(0, weight=1)
        
        self.frame_items = frame_scroll
    
    def calcular_cantidad(self):
        """
        Calcula automáticamente la cantidad de cheques al escribir.
        
        CONCEPTO - Validación en Tiempo Real:
            Al escribir en los campos, se calcula y muestra la cantidad.
            Mejora UX al dar feedback inmediato.
        """
        try:
            inicial = self.entry_inicial.get().strip()
            final = self.entry_final.get().strip()
            
            if inicial and final:
                inicial_num = int(inicial)
                final_num = int(final)
                
                if final_num > inicial_num:
                    cantidad = final_num - inicial_num + 1
                    self.label_cantidad.configure(
                        text=f"= {cantidad} cheques",
                        text_color="green"
                    )
                else:
                    self.label_cantidad.configure(
                        text="⚠️ El final debe ser mayor",
                        text_color="orange"
                    )
            else:
                self.label_cantidad.configure(text="")
        
        except ValueError:
            self.label_cantidad.configure(
                text="⚠️ Ingresá números válidos",
                text_color="orange"
            )
    
    def crear_rango(self):
        """Crea un nuevo rango de cheques"""
        # Obtener valores
        tipo = self.combo_tipo.get()
        orden = self.entry_orden.get().strip()
        inicial = self.entry_inicial.get().strip()
        final = self.entry_final.get().strip()
        
        # Validar campos
        if not orden:
            messagebox.showwarning(
                "Campo Requerido",
                "Por favor ingresa el número de orden"
            )
            self.entry_orden.focus()
            return
        
        if not inicial:
            messagebox.showwarning(
                "Campo Requerido",
                "Por favor ingresa el número inicial"
            )
            self.entry_inicial.focus()
            return
        
        if not final:
            messagebox.showwarning(
                "Campo Requerido",
                "Por favor ingresa el número final"
            )
            self.entry_final.focus()
            return
        
        # Convertir a números
        try:
            orden_num = int(orden)
            inicial_num = int(inicial)
            final_num = int(final)
        except ValueError:
            messagebox.showerror(
                "Error de Formato",
                "Los valores deben ser números enteros"
            )
            return
        
        # Crear rango
        try:
            rango = RangoCheque.crear(tipo, orden_num, inicial_num, final_num)
            
            messagebox.showinfo(
                "✅ Rango Creado",
                f"Rango {tipo} #{orden_num} creado exitosamente!\n\n"
                f"Del {inicial_num} al {final_num}\n"
                f"Total: {rango.cantidad_total} cheques"
            )
            
            self.limpiar_formulario()
            self.cargar_rangos()
        
        except ValueError as e:
            messagebox.showerror(
                "Error de Validación",
                str(e)
            )
        except Exception as e:
            messagebox.showerror(
                "Error",
                f"Error al crear rango: {e}"
            )
    
    def limpiar_formulario(self):
        """Limpia los campos del formulario"""
        self.combo_tipo.set("Común")
        self.entry_orden.delete(0, "end")
        self.entry_inicial.delete(0, "end")
        self.entry_final.delete(0, "end")
        self.label_cantidad.configure(text="")
        self.entry_orden.focus()
    
    def cargar_rangos(self):
        """Carga y muestra todos los rangos"""
        # Limpiar lista
        for widget in self.frame_items.winfo_children():
            widget.destroy()
        
        try:
            # Obtener filtro
            filtro_tipo = self.combo_filtro_tipo.get()
            tipo = None if filtro_tipo == "Todos" else filtro_tipo
            
            # Obtener rangos
            rangos = RangoCheque.obtener_todos(tipo=tipo, solo_activos=False)
            
            if not rangos:
                label_vacio = ctk.CTkLabel(
                    self.frame_items,
                    text="No hay rangos creados aún.\nCrea tu primer rango arriba. 👆",
                    font=("Arial", 14),
                    text_color="gray"
                )
                label_vacio.pack(pady=50)
                return
            
            # Crear item por cada rango
            for idx, rango in enumerate(rangos):
                self.crear_item_rango(rango, idx)
        
        except Exception as e:
            messagebox.showerror(
                "Error",
                f"Error al cargar rangos: {e}"
            )
    
    def crear_item_rango(self, rango, index):
        """
        Crea widget visual para un rango.
        
        LAYOUT:
        ┌─────────────────────────────────────────────────────────────┐
        │ [✅] Común #1                                  [Desactivar] │
        │      Del 10000 al 10024 (25 cheques)                       │
        │      Usados: 5 | Disponibles: 20 | Próximo: 10005         │
        │      [████████░░░░░░░░░░] 20%                             │
        └─────────────────────────────────────────────────────────────┘
        """
        # Color alternado
        color = ("gray90", "gray20") if index % 2 == 0 else ("gray95", "gray25")
        
        item_frame = ctk.CTkFrame(
            self.frame_items,
            fg_color=color
        )
        item_frame.pack(fill="x", pady=2, padx=5)
        item_frame.grid_columnconfigure(1, weight=1)
        
        # Icono de estado
        estado_symbol = "✅" if rango.activo else "❌"
        label_estado = ctk.CTkLabel(
            item_frame,
            text=estado_symbol,
            font=("Arial", 20)
        )
        label_estado.grid(row=0, column=0, padx=10, pady=10, rowspan=4)
        
        # Título (tipo y orden)
        label_titulo = ctk.CTkLabel(
            item_frame,
            text=f"{rango.tipo} #{rango.numero_orden}",
            font=("Arial", 16, "bold"),
            anchor="w"
        )
        label_titulo.grid(row=0, column=1, sticky="w", padx=10, pady=(10, 0))
        
        # Rango de números
        label_rango = ctk.CTkLabel(
            item_frame,
            text=f"Del {rango.numero_inicial} al {rango.numero_final} ({rango.cantidad_total} cheques)",
            font=("Arial", 11),
            text_color="gray",
            anchor="w"
        )
        label_rango.grid(row=1, column=1, sticky="w", padx=10, pady=(0, 5))
        
        # Estadísticas
        usados = rango.numeros_usados()
        disponibles = rango.numeros_disponibles()
        
        label_stats = ctk.CTkLabel(
            item_frame,
            text=f"Usados: {usados} | Disponibles: {disponibles} | Próximo: {rango.proximo_numero}",
            font=("Arial", 10),
            text_color="gray60",
            anchor="w"
        )
        label_stats.grid(row=2, column=1, sticky="w", padx=10, pady=(0, 5))
        
        # Barra de progreso
        porcentaje = rango.porcentaje_usado()
        
        # CONCEPTO - Color condicional según porcentaje:
        #   0-50%: verde (bien)
        #   50-80%: amarillo (advertencia)
        #   80-100%: rojo (crítico)
        
        if porcentaje < 50:
            color_progreso = "green"
        elif porcentaje < 80:
            color_progreso = "orange"
        else:
            color_progreso = "red"
        
        progress_bar = ctk.CTkProgressBar(
            item_frame,
            width=300,
            progress_color=color_progreso
        )
        progress_bar.set(porcentaje / 100)  # CTkProgressBar usa 0.0 a 1.0
        progress_bar.grid(row=3, column=1, sticky="w", padx=10, pady=(0, 10))
        
        # Label de porcentaje
        label_porcentaje = ctk.CTkLabel(
            item_frame,
            text=f"{porcentaje:.1f}%",
            font=("Arial", 10, "bold"),
            text_color=color_progreso
        )
        label_porcentaje.grid(row=3, column=1, sticky="w", padx=320, pady=(0, 10))
        
        # Botones de acción
        btn_frame = ctk.CTkFrame(item_frame, fg_color="transparent")
        btn_frame.grid(row=0, column=2, rowspan=4, padx=10)
        
        # Botón activar/desactivar
        if rango.activo:
            btn_toggle = ctk.CTkButton(
                btn_frame,
                text="Desactivar",
                width=100,
                fg_color="orange",
                hover_color="darkorange",
                command=lambda r=rango: self.desactivar_rango(r)
            )
        else:
            btn_toggle = ctk.CTkButton(
                btn_frame,
                text="Activar",
                width=100,
                fg_color="green",
                hover_color="darkgreen",
                command=lambda r=rango: self.activar_rango(r)
            )
        btn_toggle.pack(side="left", padx=5)
    
    def desactivar_rango(self, rango):
        """Desactiva un rango"""
        respuesta = messagebox.askyesno(
            "Confirmar Desactivación",
            f"¿Estás seguro de desactivar el rango {rango.tipo} #{rango.numero_orden}?\n\n"
            "Nota: No se podrán emitir más cheques de este rango."
        )
        
        if respuesta:
            try:
                rango.activo = False
                rango.actualizar()
                
                messagebox.showinfo(
                    "✅ Desactivado",
                    f"Rango {rango.tipo} #{rango.numero_orden} desactivado."
                )
                self.cargar_rangos()
            except Exception as e:
                messagebox.showerror(
                    "Error",
                    f"Error al desactivar: {e}"
                )
    
    def activar_rango(self, rango):
        """Activa un rango"""
        try:
            rango.activo = True
            rango.actualizar()
            
            messagebox.showinfo(
                "✅ Activado",
                f"Rango {rango.tipo} #{rango.numero_orden} activado."
            )
            self.cargar_rangos()
        except Exception as e:
            messagebox.showerror(
                "Error",
                f"Error al activar: {e}"
            )