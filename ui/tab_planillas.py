"""
============================================================================
UI - PLANILLAS (VERSIÓN COMPLETA COMPACTA)
============================================================================
Interfaz para crear y gestionar planillas de pago.

FUNCIONALIDADES:
- Crear planilla por referencia
- Ver resumen de items
- Generar Excel
- Descargar planilla
============================================================================
"""

import customtkinter as ctk
from tkinter import messagebox, filedialog
from models.planilla import Planilla
from models.referencia import Referencia
from services.excel_service import ExcelService
from datetime import datetime
from config.theme import Colors, ButtonStyles, Icons, get_estado_color
import os


class TabPlanillas(ctk.CTkFrame):
    """Pestaña de gestión de planillas"""
    
    def __init__(self, parent):
        super().__init__(parent)
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        self.crear_interfaz()
        self.cargar_planillas()
    
    def crear_interfaz(self):
        """Construye la interfaz"""
        
        # ============================================================
        # SECCIÓN: NUEVA PLANILLA
        # ============================================================
        
        frame_nuevo = ctk.CTkFrame(self)
        frame_nuevo.grid(row=0, column=0, padx=20, pady=20, sticky="ew")
        
        ctk.CTkLabel(
            frame_nuevo,
            text="📄 Nueva Planilla",
            font=("Arial", 18, "bold")
        ).pack(pady=10)
        
        form = ctk.CTkFrame(frame_nuevo)
        form.pack(fill="x", padx=20, pady=10)
        
        # Referencia
        ctk.CTkLabel(form, text="Referencia:", font=("Arial", 12, "bold")).grid(
            row=0, column=0, padx=10, pady=10, sticky="w"
        )
        
        self.combo_referencia = ctk.CTkComboBox(
            form,
            values=["(Cargando...)"],
            width=400,
            state="readonly"
        )
        self.combo_referencia.grid(row=0, column=1, padx=10, pady=10, sticky="w")
        self.combo_referencia.bind('<<ComboboxSelected>>', lambda e: self.referencia_seleccionada())
        
        self.cargar_referencias()
        
        # Label info de items
        self.label_info_items = ctk.CTkLabel(form, text="", text_color="gray")
        self.label_info_items.grid(row=1, column=1, padx=10, sticky="w")
        
        # Sucursal y Cuenta (opcionales)
        ctk.CTkLabel(form, text="Sucursal:", font=("Arial", 10)).grid(
            row=2, column=0, padx=10, pady=10, sticky="w"
        )
        
        self.entry_sucursal = ctk.CTkEntry(form, width=150, placeholder_text="001")
        self.entry_sucursal.grid(row=2, column=1, padx=10, pady=10, sticky="w")
        
        ctk.CTkLabel(form, text="Cuenta:", font=("Arial", 10)).grid(
            row=3, column=0, padx=10, pady=10, sticky="w"
        )
        
        self.entry_cuenta = ctk.CTkEntry(form, width=300, placeholder_text="123456789")
        self.entry_cuenta.grid(row=3, column=1, padx=10, pady=10, sticky="w")
        
        # Botón crear
        self.btn_crear = ctk.CTkButton(
            frame_nuevo,
            text=f"{Icons.ADD} Crear Planilla",
            **ButtonStyles.SUCCESS,
            height=40,
            command=self.crear_planilla
        )
        self.btn_crear.pack(pady=15)
        
        # ============================================================
        # SECCIÓN: LISTA DE PLANILLAS
        # ============================================================
        
        frame_lista = ctk.CTkFrame(self)
        frame_lista.grid(row=1, column=0, padx=20, pady=(0,20), sticky="nsew")
        frame_lista.grid_columnconfigure(0, weight=1)
        frame_lista.grid_rowconfigure(1, weight=1)
        
        ctk.CTkLabel(
            frame_lista,
            text="📋 Planillas Existentes",
            font=("Arial", 18, "bold")
        ).grid(row=0, column=0, pady=10, sticky="w", padx=20)
        
        # Filtro
        frame_filtro = ctk.CTkFrame(frame_lista)
        frame_filtro.grid(row=0, column=0, sticky="e", padx=20, pady=10)
        
        self.combo_filtro_estado = ctk.CTkComboBox(
            frame_filtro,
            values=["Todas", "borrador", "generada", "descargada"],
            width=120,
            command=lambda e: self.cargar_planillas()
        )
        self.combo_filtro_estado.set("Todas")
        self.combo_filtro_estado.pack(side="left", padx=5)
        
        # ScrollableFrame
        frame_scroll = ctk.CTkScrollableFrame(frame_lista, label_text="")
        frame_scroll.grid(row=1, column=0, sticky="nsew", padx=20, pady=10)
        frame_scroll.grid_columnconfigure(0, weight=1)
        
        self.frame_items = frame_scroll
    
    def cargar_referencias(self):
        """Carga referencias activas"""
        try:
            referencias = Referencia.obtener_todas(solo_activas=True)
            
            if not referencias:
                self.combo_referencia.configure(
                    values=["(No hay referencias activas)"]
                )
                self.combo_referencia.set("(No hay referencias activas)")
                return
            
            opciones = [f"{r.codigo} - {r.descripcion or 'Sin descripción'}" for r in referencias]
            self.referencias_dict = {r.codigo: r for r in referencias}
            
            self.combo_referencia.configure(values=opciones)
            self.combo_referencia.set(opciones[0])
            
            # Cargar info de la primera
            self.referencia_seleccionada()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar referencias: {e}")
    
    def referencia_seleccionada(self):
        """Al seleccionar referencia, mostrar info de items"""
        # Verificar que el widget existe (por si hay problemas de caché)
        if not hasattr(self, 'label_info_items'):
            return
        
        seleccion = self.combo_referencia.get()
        
        if not seleccion or seleccion.startswith("("):
            self.label_info_items.configure(text="")
            return
        
        try:
            codigo = seleccion.split(" - ")[0]
            ref = self.referencias_dict.get(codigo)
            
            if not ref:
                return
            
            # Contar cheques y transferencias de esta referencia
            from models.cheque import Cheque
            from models.transferencia import Transferencia
            
            cheques = Cheque.obtener_todos()
            cheques_ref = [c for c in cheques if hasattr(c, 'referencia_id') and c.referencia_id == ref.id]
            
            trans = Transferencia.obtener_todas()
            trans_ref = [t for t in trans if t.referencia_id == ref.id]
            
            total_items = len(cheques_ref) + len(trans_ref)
            
            if total_items == 0:
                self.label_info_items.configure(
                    text="⚠️ Esta referencia no tiene cheques ni transferencias asociados",
                    text_color="orange"
                )
            else:
                self.label_info_items.configure(
                    text=f"✓ {len(cheques_ref)} cheques + {len(trans_ref)} transferencias = {total_items} items",
                    text_color="green"
                )
        
        except Exception as e:
            # Silenciar errores para evitar crashes al inicio
            pass
    
    def crear_planilla(self):
        """Crea una nueva planilla"""
        seleccion = self.combo_referencia.get()
        sucursal = self.entry_sucursal.get().strip()
        cuenta = self.entry_cuenta.get().strip()
        
        # Validar referencia
        if not seleccion or seleccion.startswith("("):
            messagebox.showerror(
                "Referencia Requerida",
                "Seleccioná una referencia para la planilla"
            )
            return
        
        try:
            codigo = seleccion.split(" - ")[0]
            ref = self.referencias_dict.get(codigo)
            
            if not ref:
                messagebox.showerror("Error", "Referencia inválida")
                return
            
            # Crear planilla
            planilla = Planilla.crear(
                referencia_id=ref.id,
                sucursal=sucursal,
                cuenta_debito=cuenta
            )
            
            # Vincular items
            planilla.vincular_items()
            
            # Obtener info
            items = planilla.contar_items()
            totales = planilla.calcular_totales()
            
            messagebox.showinfo(
                "✅ Planilla Creada",
                f"Planilla N° {planilla.numero_planilla}\n"
                f"Referencia: {ref.codigo}\n\n"
                f"Items: {items['total']}\n"
                f"  - Cheques: {items['cheques']}\n"
                f"  - Transferencias: {items['transferencias']}\n\n"
                f"Total: ${totales['total_general']:,.2f}"
            )
            
            self.limpiar_formulario()
            self.cargar_planillas()
        
        except ValueError as e:
            messagebox.showerror("Error", str(e))
        except Exception as e:
            messagebox.showerror("Error", f"Error al crear: {e}")
    
    def limpiar_formulario(self):
        """Limpia el formulario"""
        self.entry_sucursal.delete(0, "end")
        self.entry_cuenta.delete(0, "end")
        if self.combo_referencia.get() and not self.combo_referencia.get().startswith("("):
            # Mantener referencia seleccionada
            pass
    
    def cargar_planillas(self):
        """Carga y muestra planillas"""
        for widget in self.frame_items.winfo_children():
            widget.destroy()
        
        try:
            filtro_estado = self.combo_filtro_estado.get()
            estado = None if filtro_estado == "Todas" else filtro_estado
            
            planillas = Planilla.obtener_todas(estado=estado)
            
            if not planillas:
                ctk.CTkLabel(
                    self.frame_items,
                    text="No hay planillas creadas",
                    text_color="gray"
                ).pack(pady=50)
                return
            
            for idx, planilla in enumerate(planillas):
                self.crear_item_planilla(planilla, idx)
        
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar: {e}")
    
    def crear_item_planilla(self, planilla, index):
        """Crea widget de planilla"""
        color = ("gray90", "gray20") if index % 2 == 0 else ("gray95", "gray25")
        
        item = ctk.CTkFrame(self.frame_items, fg_color=color)
        item.pack(fill="x", pady=2, padx=5)
        item.grid_columnconfigure(1, weight=1)
        
        # Emoji según estado
        estados_emoji = {
            'borrador': '📝',
            'generada': Icons.SUCCESS,
            'descargada': Icons.DOWNLOAD
        }
        
        ctk.CTkLabel(
            item,
            text=estados_emoji.get(planilla.estado, '📄'),
            font=("Arial", 20)
        ).grid(row=0, column=0, padx=10, pady=10, rowspan=3)
        
        # Número y estado
        ref = Referencia.obtener_por_id(planilla.referencia_id)
        ref_codigo = ref.codigo if ref else "???"
        
        ctk.CTkLabel(
            item,
            text=f"Planilla #{planilla.numero_planilla} - {planilla.estado.upper()}",
            font=("Arial", 16, "bold"),
            anchor="w"
        ).grid(row=0, column=1, sticky="w", padx=10, pady=(10,0))
        
        # Referencia
        ctk.CTkLabel(
            item,
            text=f"Referencia: {ref_codigo}",
            font=("Arial", 11),
            text_color="gray",
            anchor="w"
        ).grid(row=1, column=1, sticky="w", padx=10)
        
        # Info de items
        items = planilla.contar_items()
        totales = planilla.calcular_totales()
        
        info = f"{items['total']} items ({items['cheques']} cheques + {items['transferencias']} trans.) | Total: ${totales['total_general']:,.2f}"
        
        ctk.CTkLabel(
            item,
            text=info,
            font=("Arial", 10),
            text_color="gray60",
            anchor="w"
        ).grid(row=2, column=1, sticky="w", padx=10, pady=(0,10))
        
        # Botones según estado
        btn_frame = ctk.CTkFrame(item, fg_color="transparent")
        btn_frame.grid(row=0, column=2, rowspan=3, padx=10)
        
        if planilla.estado == 'borrador':
            ctk.CTkButton(
                btn_frame,
                text=f"{Icons.GRAPH} Generar Excel",
                width=140,
                **ButtonStyles.SUCCESS,
                command=lambda p=planilla: self.generar_excel(p)
            ).pack(side="left", padx=2)
        
        if planilla.estado in ['generada', 'descargada']:
            ctk.CTkButton(
                btn_frame,
                text=f"{Icons.VIEW} Ver",
                width=90,
                **ButtonStyles.WARNING,
                command=lambda p=planilla: self.ver_excel(p)
            ).pack(side="left", padx=2)
            
            ctk.CTkButton(
                btn_frame,
                text=f"{Icons.DOWNLOAD} Descargar",
                width=130,
                **ButtonStyles.PRIMARY,
                command=lambda p=planilla: self.descargar_planilla(p)
            ).pack(side="left", padx=2)
    
    def generar_excel(self, planilla):
        """Genera archivo Excel de la planilla"""
        try:
            # Obtener datos
            ref = Referencia.obtener_por_id(planilla.referencia_id)
            cheques = planilla.obtener_cheques()
            transferencias = planilla.obtener_transferencias()
            
            if len(cheques) == 0 and len(transferencias) == 0:
                messagebox.showwarning(
                    "Sin Items",
                    "Esta planilla no tiene cheques ni transferencias.\n"
                    "Agregá items antes de generar el Excel."
                )
                return
            
            # Generar nombre de archivo
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            nombre_archivo = f"{ref.codigo}_Planilla_{planilla.numero_planilla}_{timestamp}.xlsx"
            ruta_archivo = os.path.join("planillas_generadas", nombre_archivo)
            
            # Generar Excel
            ExcelService.generar_planilla(
                planilla,
                ref,
                cheques,
                transferencias,
                ruta_archivo
            )
            
            # Marcar como generada
            planilla.marcar_como_generada(ruta_archivo)
            
            messagebox.showinfo(
                "✅ Excel Generado",
                f"Archivo generado exitosamente:\n\n"
                f"{nombre_archivo}\n\n"
                f"Items: {len(cheques) + len(transferencias)}\n"
                f"Total: ${sum(c.importe for c in cheques) + sum(t.importe for t in transferencias):,.2f}"
            )
            
            self.cargar_planillas()
        
        except Exception as e:
            messagebox.showerror("Error", f"Error al generar Excel: {e}")
            import traceback
            traceback.print_exc()
    
    def ver_excel(self, planilla):
        """Abre el archivo Excel en el programa predeterminado"""
        if not planilla.archivo_excel or not os.path.exists(planilla.archivo_excel):
            messagebox.showerror(
                "Archivo No Encontrado",
                "El archivo Excel no existe.\n"
                "Generá nuevamente la planilla."
            )
            return
        
        try:
            # Abrir archivo con el programa predeterminado
            import platform
            import subprocess
            
            sistema = platform.system()
            
            if sistema == 'Windows':
                os.startfile(planilla.archivo_excel)
            elif sistema == 'Darwin':  # macOS
                subprocess.call(['open', planilla.archivo_excel])
            else:  # Linux
                subprocess.call(['xdg-open', planilla.archivo_excel])
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al abrir Excel: {e}")
    
    def descargar_planilla(self, planilla):
        """Permite descargar la planilla"""
        if not planilla.archivo_excel or not os.path.exists(planilla.archivo_excel):
            messagebox.showerror(
                "Archivo No Encontrado",
                "El archivo Excel no existe.\n"
                "Generá nuevamente la planilla."
            )
            return
        
        try:
            # Pedir dónde guardar
            nombre_sugerido = os.path.basename(planilla.archivo_excel)
            
            ruta_destino = filedialog.asksaveasfilename(
                title="Guardar Planilla",
                initialfile=nombre_sugerido,
                defaultextension=".xlsx",
                filetypes=[("Excel", "*.xlsx"), ("Todos", "*.*")]
            )
            
            if ruta_destino:
                # Copiar archivo
                import shutil
                shutil.copy2(planilla.archivo_excel, ruta_destino)
                
                # Marcar como descargada
                if planilla.estado != 'descargada':
                    planilla.marcar_como_descargada()
                    self.cargar_planillas()
                
                messagebox.showinfo(
                    "✅ Descargado",
                    f"Planilla guardada en:\n{ruta_destino}"
                )
        
        except Exception as e:
            messagebox.showerror("Error", f"Error al descargar: {e}")