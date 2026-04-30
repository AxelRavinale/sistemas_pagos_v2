"""
============================================================================
UI - REPORTES
============================================================================
Pestaña para ver y filtrar todos los cheques y transferencias.

FUNCIONALIDADES:
- Ver todos los cheques/transferencias
- Filtros: referencia, estado, fecha, beneficiario, monto
- Exportar a Excel
- Estadísticas en tiempo real
============================================================================
"""

import customtkinter as ctk
from tkinter import messagebox, filedialog
from tkcalendar import DateEntry
from datetime import date, timedelta
from models.cheque import Cheque
from models.transferencia import Transferencia
from models.referencia import Referencia
from utils.formatos import formatear_importe
from config.theme import Colors, ButtonStyles, Icons, get_tipo_emoji
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
import os


class TabReportes(ctk.CTkFrame):
    """Pestaña de reportes y consultas"""
    
    def __init__(self, parent):
        super().__init__(parent)
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        
        # Estado
        self.tipo_actual = "cheques"  # "cheques" o "transferencias"
        
        self.crear_interfaz()
        self.aplicar_filtros()
    
    def crear_interfaz(self):
        """Construye la interfaz"""
        
        # ============================================================
        # SECCIÓN: SELECTOR DE TIPO
        # ============================================================
        
        frame_tipo = ctk.CTkFrame(self)
        frame_tipo.grid(row=0, column=0, padx=20, pady=20, sticky="ew")
        
        ctk.CTkLabel(
            frame_tipo,
            text="📊 Reportes",
            font=("Arial", 20, "bold")
        ).pack(side="left", padx=20, pady=10)
        
        self.btn_cheques = ctk.CTkButton(
            frame_tipo,
            text=f"{Icons.CHEQUE_COMUN} Cheques",
            width=150,
            height=40,
            **ButtonStyles.SUCCESS,
            command=lambda: self.cambiar_tipo("cheques")
        )
        self.btn_cheques.pack(side="left", padx=5)
        
        self.btn_trans = ctk.CTkButton(
            frame_tipo,
            text=f"{Icons.TRANSFERENCIA} Transferencias",
            width=180,
            height=40,
            **ButtonStyles.SECONDARY,
            command=lambda: self.cambiar_tipo("transferencias")
        )
        self.btn_trans.pack(side="left", padx=5)
        
        # ============================================================
        # SECCIÓN: FILTROS
        # ============================================================
        
        frame_filtros = ctk.CTkFrame(self)
        frame_filtros.grid(row=1, column=0, padx=20, pady=(0,20), sticky="ew")
        
        ctk.CTkLabel(
            frame_filtros,
            text="🔍 Filtros",
            font=("Arial", 14, "bold")
        ).grid(row=0, column=0, columnspan=4, pady=10, sticky="w", padx=20)
        
        # Fila 1: Referencia y Estado
        ctk.CTkLabel(frame_filtros, text="Referencia:").grid(
            row=1, column=0, padx=(20,10), pady=10, sticky="w"
        )
        
        self.combo_referencia = ctk.CTkComboBox(
            frame_filtros,
            values=["Todas"],
            width=200,
            state="readonly"
        )
        self.combo_referencia.grid(row=1, column=1, padx=10, pady=10, sticky="w")
        self.cargar_referencias()
        
        ctk.CTkLabel(frame_filtros, text="Estado:").grid(
            row=1, column=2, padx=10, pady=10, sticky="w"
        )
        
        self.combo_estado = ctk.CTkComboBox(
            frame_filtros,
            values=["Todos", "emitido", "entregado", "cobrado", "anulado"],
            width=150,
            state="readonly"
        )
        self.combo_estado.set("Todos")
        self.combo_estado.grid(row=1, column=3, padx=(10,20), pady=10, sticky="w")
        
        # Fila 2: Fechas
        ctk.CTkLabel(frame_filtros, text="Desde:").grid(
            row=2, column=0, padx=(20,10), pady=10, sticky="w"
        )
        
        self.date_desde = DateEntry(
            frame_filtros,
            width=18,
            background='darkblue',
            foreground='white',
            borderwidth=2,
            date_pattern='dd/mm/yyyy'
        )
        self.date_desde.set_date(date.today() - timedelta(days=90))
        self.date_desde.grid(row=2, column=1, padx=10, pady=10, sticky="w")
        
        ctk.CTkLabel(frame_filtros, text="Hasta:").grid(
            row=2, column=2, padx=10, pady=10, sticky="w"
        )
        
        self.date_hasta = DateEntry(
            frame_filtros,
            width=18,
            background='darkblue',
            foreground='white',
            borderwidth=2,
            date_pattern='dd/mm/yyyy'
        )
        self.date_hasta.set_date(date.today() + timedelta(days=90))
        self.date_hasta.grid(row=2, column=3, padx=(10,20), pady=10, sticky="w")
        
        # Fila 3: Beneficiario y Montos
        ctk.CTkLabel(frame_filtros, text="Beneficiario:").grid(
            row=3, column=0, padx=(20,10), pady=10, sticky="w"
        )
        
        self.entry_beneficiario = ctk.CTkEntry(
            frame_filtros,
            width=200,
            placeholder_text="Buscar por nombre..."
        )
        self.entry_beneficiario.grid(row=3, column=1, padx=10, pady=10, sticky="w")
        
        ctk.CTkLabel(frame_filtros, text="Monto:").grid(
            row=3, column=2, padx=10, pady=10, sticky="w"
        )
        
        frame_montos = ctk.CTkFrame(frame_filtros, fg_color="transparent")
        frame_montos.grid(row=3, column=3, padx=(10,20), pady=10, sticky="w")
        
        self.entry_monto_min = ctk.CTkEntry(
            frame_montos,
            width=70,
            placeholder_text="Min"
        )
        self.entry_monto_min.pack(side="left", padx=2)
        
        ctk.CTkLabel(frame_montos, text="-").pack(side="left", padx=5)
        
        self.entry_monto_max = ctk.CTkEntry(
            frame_montos,
            width=70,
            placeholder_text="Max"
        )
        self.entry_monto_max.pack(side="left", padx=2)
        
        # Botones
        frame_btns_filtro = ctk.CTkFrame(frame_filtros, fg_color="transparent")
        frame_btns_filtro.grid(row=4, column=0, columnspan=4, pady=15)
        
        ctk.CTkButton(
            frame_btns_filtro,
            text=f"{Icons.SEARCH} Aplicar Filtros",
            width=150,
            **ButtonStyles.PRIMARY,
            command=self.aplicar_filtros
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            frame_btns_filtro,
            text=f"{Icons.REFRESH} Limpiar",
            width=120,
            **ButtonStyles.SECONDARY,
            command=self.limpiar_filtros
        ).pack(side="left", padx=5)
        
        # ============================================================
        # SECCIÓN: RESULTADOS
        # ============================================================
        
        frame_resultados = ctk.CTkFrame(self)
        frame_resultados.grid(row=2, column=0, padx=20, pady=(0,20), sticky="nsew")
        frame_resultados.grid_columnconfigure(0, weight=1)
        frame_resultados.grid_rowconfigure(1, weight=1)
        
        # Header con estadísticas
        self.label_stats = ctk.CTkLabel(
            frame_resultados,
            text="",
            font=("Arial", 14, "bold")
        )
        self.label_stats.grid(row=0, column=0, pady=10, padx=20, sticky="w")
        
        # Lista scrollable
        frame_scroll = ctk.CTkScrollableFrame(frame_resultados, label_text="")
        frame_scroll.grid(row=1, column=0, sticky="nsew", padx=20, pady=10)
        frame_scroll.grid_columnconfigure(0, weight=1)
        
        self.frame_items = frame_scroll
        
        # Botón exportar
        ctk.CTkButton(
            frame_resultados,
            text=f"{Icons.EXPORT} Exportar a Excel",
            width=200,
            height=40,
            **ButtonStyles.SUCCESS,
            command=self.exportar_excel
        ).grid(row=2, column=0, pady=15)
    
    def cargar_referencias(self):
        """Carga referencias para el filtro"""
        try:
            referencias = Referencia.obtener_todas()
            opciones = ["Todas"] + [r.codigo for r in referencias]
            self.combo_referencia.configure(values=opciones)
            self.combo_referencia.set("Todas")
        except Exception as e:
            print(f"Error al cargar referencias: {e}")
    
    def cambiar_tipo(self, tipo):
        """Cambia entre Cheques y Transferencias"""
        self.tipo_actual = tipo
        
        if tipo == "cheques":
            self.btn_cheques.configure(fg_color=ButtonStyles.SUCCESS["fg_color"])
            self.btn_trans.configure(fg_color=ButtonStyles.SECONDARY["fg_color"])
            self.combo_estado.configure(
                values=["Todos", "emitido", "entregado", "cobrado", "anulado"]
            )
        else:
            self.btn_cheques.configure(fg_color=ButtonStyles.SECONDARY["fg_color"])
            self.btn_trans.configure(fg_color=ButtonStyles.SUCCESS["fg_color"])
            self.combo_estado.configure(
                values=["Todos"]
            )
        
        self.combo_estado.set("Todos")
        self.aplicar_filtros()
    
    def aplicar_filtros(self):
        """Aplica los filtros y muestra resultados"""
        # Limpiar resultados anteriores
        for widget in self.frame_items.winfo_children():
            widget.destroy()
        
        try:
            if self.tipo_actual == "cheques":
                items = self.filtrar_cheques()
                self.mostrar_cheques(items)
            else:
                items = self.filtrar_transferencias()
                self.mostrar_transferencias(items)
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al aplicar filtros: {e}")
            import traceback
            traceback.print_exc()
    
    def filtrar_cheques(self):
        """Filtra cheques según criterios"""
        cheques = Cheque.obtener_todos()
        
        # Filtro por referencia
        ref_seleccionada = self.combo_referencia.get()
        if ref_seleccionada != "Todas":
            referencias = Referencia.obtener_todas()
            ref_obj = next((r for r in referencias if r.codigo == ref_seleccionada), None)
            if ref_obj:
                cheques = [c for c in cheques if hasattr(c, 'referencia_id') and c.referencia_id == ref_obj.id]
        
        # Filtro por estado
        estado = self.combo_estado.get()
        if estado != "Todos":
            cheques = [c for c in cheques if c.estado == estado]
        
        # Filtro por fechas
        fecha_desde = self.date_desde.get_date()
        fecha_hasta = self.date_hasta.get_date()
        cheques = [c for c in cheques if fecha_desde <= date.fromisoformat(c.fecha_emision) <= fecha_hasta]
        
        # Filtro por beneficiario
        beneficiario = self.entry_beneficiario.get().strip().lower()
        if beneficiario:
            cheques = [c for c in cheques if beneficiario in c.beneficiario_nombre.lower()]
        
        # Filtro por monto
        monto_min = self.entry_monto_min.get().strip()
        monto_max = self.entry_monto_max.get().strip()
        
        if monto_min:
            try:
                min_val = float(monto_min)
                cheques = [c for c in cheques if c.importe >= min_val]
            except ValueError:
                pass
        
        if monto_max:
            try:
                max_val = float(monto_max)
                cheques = [c for c in cheques if c.importe <= max_val]
            except ValueError:
                pass
        
        return cheques
    
    def filtrar_transferencias(self):
        """Filtra transferencias según criterios"""
        trans = Transferencia.obtener_todas()
        
        # Filtro por referencia
        ref_seleccionada = self.combo_referencia.get()
        if ref_seleccionada != "Todas":
            referencias = Referencia.obtener_todas()
            ref_obj = next((r for r in referencias if r.codigo == ref_seleccionada), None)
            if ref_obj:
                trans = [t for t in trans if t.referencia_id == ref_obj.id]
        
        # Filtro por fechas
        fecha_desde = self.date_desde.get_date()
        fecha_hasta = self.date_hasta.get_date()
        trans = [t for t in trans if fecha_desde <= date.fromisoformat(t.fecha_transferencia) <= fecha_hasta]
        
        # Filtro por beneficiario
        beneficiario = self.entry_beneficiario.get().strip().lower()
        if beneficiario:
            trans = [t for t in trans if beneficiario in t.beneficiario_nombre.lower()]
        
        # Filtro por monto
        monto_min = self.entry_monto_min.get().strip()
        monto_max = self.entry_monto_max.get().strip()
        
        if monto_min:
            try:
                min_val = float(monto_min)
                trans = [t for t in trans if t.importe >= min_val]
            except ValueError:
                pass
        
        if monto_max:
            try:
                max_val = float(monto_max)
                trans = [t for t in trans if t.importe <= max_val]
            except ValueError:
                pass
        
        return trans
    
    def mostrar_cheques(self, cheques):
        """Muestra cheques en la lista"""
        # Estadísticas
        total = sum(c.importe for c in cheques)
        self.label_stats.configure(
            text=f"📄 {len(cheques)} cheques | Total: ${formatear_importe(total)}"
        )
        
        if not cheques:
            ctk.CTkLabel(
                self.frame_items,
                text="No se encontraron cheques con estos filtros",
                text_color="gray"
            ).pack(pady=50)
            return
        
        # Ordenar por fecha
        cheques.sort(key=lambda c: c.fecha_emision, reverse=True)
        
        for idx, cheque in enumerate(cheques):
            self.crear_item_cheque(cheque, idx)
    
    def mostrar_transferencias(self, trans):
        """Muestra transferencias en la lista"""
        # Estadísticas
        total = sum(t.importe for t in trans)
        self.label_stats.configure(
            text=f"💸 {len(trans)} transferencias | Total: ${formatear_importe(total)}"
        )
        
        if not trans:
            ctk.CTkLabel(
                self.frame_items,
                text="No se encontraron transferencias con estos filtros",
                text_color="gray"
            ).pack(pady=50)
            return
        
        # Ordenar por fecha
        trans.sort(key=lambda t: t.fecha_transferencia, reverse=True)
        
        for idx, t in enumerate(trans):
            self.crear_item_transferencia(t, idx)
    
    def crear_item_cheque(self, cheque, index):
        """Crea widget de cheque"""
        color = ("gray90", "gray20") if index % 2 == 0 else ("gray95", "gray25")
        
        item = ctk.CTkFrame(self.frame_items, fg_color=color)
        item.pack(fill="x", pady=2, padx=5)
        item.grid_columnconfigure(1, weight=1)
        
        # Emoji según tipo
        emoji = get_tipo_emoji(cheque.tipo)
        
        ctk.CTkLabel(
            item,
            text=emoji,
            font=("Arial", 18)
        ).grid(row=0, column=0, padx=10, pady=10, rowspan=2)
        
        # Info principal
        # Obtener referencia
        ref_codigo = "---"
        if hasattr(cheque, 'referencia_id') and cheque.referencia_id:
            try:
                ref = Referencia.obtener_por_id(cheque.referencia_id)
                if ref:
                    ref_codigo = ref.codigo
            except:
                pass
        
        ctk.CTkLabel(
            item,
            text=f"Cheque #{cheque.numero_cheque} - {cheque.tipo} - {cheque.estado.upper()}",
            font=("Arial", 13, "bold"),
            anchor="w"
        ).grid(row=0, column=1, sticky="w", padx=10, pady=(10,0))
        
        # Detalles
        detalles = f"{cheque.beneficiario_nombre} | ${formatear_importe(cheque.importe)} | {ref_codigo} | {cheque.fecha_emision}"
        
        ctk.CTkLabel(
            item,
            text=detalles,
            font=("Arial", 10),
            text_color="gray60",
            anchor="w"
        ).grid(row=1, column=1, sticky="w", padx=10, pady=(0,10))
    
    def crear_item_transferencia(self, trans, index):
        """Crea widget de transferencia"""
        color = ("gray90", "gray20") if index % 2 == 0 else ("gray95", "gray25")
        
        item = ctk.CTkFrame(self.frame_items, fg_color=color)
        item.pack(fill="x", pady=2, padx=5)
        item.grid_columnconfigure(1, weight=1)
        
        # Emoji según tipo
        emoji = get_tipo_emoji(trans.tipo)
        
        ctk.CTkLabel(
            item,
            text=emoji,
            font=("Arial", 18)
        ).grid(row=0, column=0, padx=10, pady=10, rowspan=2)
        
        # Info principal
        ref_codigo = "---"
        if trans.referencia_id:
            try:
                ref = Referencia.obtener_por_id(trans.referencia_id)
                if ref:
                    ref_codigo = ref.codigo
            except:
                pass
        
        ctk.CTkLabel(
            item,
            text=f"Transferencia {trans.tipo}",
            font=("Arial", 13, "bold"),
            anchor="w"
        ).grid(row=0, column=1, sticky="w", padx=10, pady=(10,0))
        
        # Detalles
        detalles = f"{trans.beneficiario_nombre} | ${formatear_importe(trans.importe)} | {ref_codigo} | {trans.fecha_transferencia}"
        
        ctk.CTkLabel(
            item,
            text=detalles,
            font=("Arial", 10),
            text_color="gray60",
            anchor="w"
        ).grid(row=1, column=1, sticky="w", padx=10, pady=(0,10))
    
    def limpiar_filtros(self):
        """Limpia todos los filtros"""
        self.combo_referencia.set("Todas")
        self.combo_estado.set("Todos")
        self.date_desde.set_date(date.today() - timedelta(days=90))
        self.date_hasta.set_date(date.today() + timedelta(days=90))
        self.entry_beneficiario.delete(0, "end")
        self.entry_monto_min.delete(0, "end")
        self.entry_monto_max.delete(0, "end")
        
        self.aplicar_filtros()
    
    def exportar_excel(self):
        """Exporta resultados a Excel"""
        try:
            # Aplicar filtros para obtener items actuales
            if self.tipo_actual == "cheques":
                items = self.filtrar_cheques()
                tipo_nombre = "Cheques"
            else:
                items = self.filtrar_transferencias()
                tipo_nombre = "Transferencias"
            
            if not items:
                messagebox.showwarning(
                    "Sin Datos",
                    "No hay datos para exportar con los filtros actuales"
                )
                return
            
            # Pedir dónde guardar
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            nombre_sugerido = f"Reporte_{tipo_nombre}_{timestamp}.xlsx"
            
            ruta = filedialog.asksaveasfilename(
                title="Guardar Reporte",
                initialfile=nombre_sugerido,
                defaultextension=".xlsx",
                filetypes=[("Excel", "*.xlsx"), ("Todos", "*.*")]
            )
            
            if not ruta:
                return
            
            # Crear Excel
            wb = Workbook()
            ws = wb.active
            ws.title = tipo_nombre
            
            # Estilos
            header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
            header_font = Font(bold=True, color="FFFFFF")
            border = Border(
                left=Side(style='thin'),
                right=Side(style='thin'),
                top=Side(style='thin'),
                bottom=Side(style='thin')
            )
            
            if self.tipo_actual == "cheques":
                # Headers Cheques
                headers = ["Número", "Tipo", "Estado", "Beneficiario", "CUIT", "Importe", "Fecha Emisión", "Fecha Pago", "Referencia"]
                ws.append(headers)
                
                # Aplicar estilo al header
                for cell in ws[1]:
                    cell.fill = header_fill
                    cell.font = header_font
                    cell.border = border
                    cell.alignment = Alignment(horizontal='center', vertical='center')
                
                # Datos
                for cheque in items:
                    ref_codigo = "---"
                    if hasattr(cheque, 'referencia_id') and cheque.referencia_id:
                        try:
                            ref = Referencia.obtener_por_id(cheque.referencia_id)
                            if ref:
                                ref_codigo = ref.codigo
                        except:
                            pass
                    
                    ws.append([
                        cheque.numero_cheque,
                        cheque.tipo,
                        cheque.estado,
                        cheque.beneficiario_nombre,
                        cheque.beneficiario_cuit,
                        cheque.importe,
                        cheque.fecha_emision,
                        cheque.fecha_pago or "---",
                        ref_codigo
                    ])
            
            else:
                # Headers Transferencias
                headers = ["Tipo", "Beneficiario", "CUIT", "CBU", "Banco", "Importe", "Fecha", "Referencia"]
                ws.append(headers)
                
                # Aplicar estilo al header
                for cell in ws[1]:
                    cell.fill = header_fill
                    cell.font = header_font
                    cell.border = border
                    cell.alignment = Alignment(horizontal='center', vertical='center')
                
                # Datos
                for trans in items:
                    ref_codigo = "---"
                    if trans.referencia_id:
                        try:
                            ref = Referencia.obtener_por_id(trans.referencia_id)
                            if ref:
                                ref_codigo = ref.codigo
                        except:
                            pass
                    
                    ws.append([
                        trans.tipo,
                        trans.beneficiario_nombre,
                        trans.beneficiario_cuit,
                        trans.beneficiario_cbu,
                        trans.banco or "---",
                        trans.importe,
                        trans.fecha_transferencia,
                        ref_codigo
                    ])
            
            # Ajustar anchos
            for column in ws.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                ws.column_dimensions[column_letter].width = adjusted_width
            
            # Guardar
            wb.save(ruta)
            
            messagebox.showinfo(
                "✅ Exportado",
                f"Reporte guardado exitosamente:\n\n"
                f"{len(items)} {tipo_nombre.lower()}\n"
                f"Total: ${formatear_importe(sum(i.importe for i in items))}\n\n"
                f"Ubicación: {ruta}"
            )
        
        except Exception as e:
            messagebox.showerror("Error", f"Error al exportar: {e}")
            import traceback
            traceback.print_exc()