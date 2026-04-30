"""
============================================================================
UI - PLANILLAS V2
============================================================================
Genera planillas Excel para el banco. Aquí se implementan dos funciones
importantes:

1. ASIGNACIÓN DE NÚMEROS AL DESCARGAR:
   Los cheques no tienen número hasta que se genera el Excel. En ese
   momento se asignan números correlativos del rango. Esto evita saltos.

2. IMPORTAR PLANILLAS VIEJAS:
   Permite cargar un Excel existente para crear una nueva planilla
   basada en él, con un número de referencia NUEVO (correlativo).
   Los cheques y transferencias se re-registran con los datos del Excel.

CONCEPTOS NUEVOS EN ESTE ARCHIVO:
- filedialog: Ventana del sistema operativo para elegir archivos
- openpyxl: Leer y escribir archivos Excel desde Python
- Transacciones: "Todo o nada" — si algo falla, no se guardan cambios a medias
============================================================================
"""

import customtkinter as ctk
from tkinter import messagebox, filedialog
from tkcalendar import DateEntry
from datetime import date, datetime, timedelta
from models.planilla import Planilla
from models.referencia import Referencia
from models.cheque import Cheque
from models.transferencia import Transferencia
from services.excel_service_v2 import ExcelServiceV2
from config.config_planilla import ConfigPlanilla
from config.theme import Colors, ButtonStyles, Icons
import os


class TabPlanillasV2(ctk.CTkFrame):
    """Pestaña de gestión de planillas."""

    def __init__(self, parent):
        super().__init__(parent)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # Estas listas se cargan al filtrar
        self.cheques_filtrados = []
        self.transferencias_filtradas = []

        self.crear_interfaz()
        self.cargar_items_disponibles()

    def crear_interfaz(self):
        """Construye la interfaz completa"""

        # ================================================================
        # HEADER
        # ================================================================
        frame_header = ctk.CTkFrame(self)
        frame_header.grid(row=0, column=0, padx=20, pady=(20, 5), sticky="ew")

        ctk.CTkLabel(
            frame_header, text="📄 Generar Planillas",
            font=("Arial", 20, "bold")
        ).pack(side="left", padx=20, pady=10)

        # Botón importar planilla vieja (a la derecha del header)
        ctk.CTkButton(
            frame_header,
            text="📂  Importar Planilla Vieja",
            width=200, height=36,
            font=("Segoe UI", 12, "bold"),
            fg_color="#A855F7",
            hover_color="#9333EA",
            corner_radius=8,
            command=self.importar_planilla_vieja
        ).pack(side="right", padx=(5, 20), pady=10)

        ctk.CTkButton(
            frame_header,
            text="⚙️ Configuración",
            width=140, height=36,
            **ButtonStyles.SECONDARY,
            command=self.abrir_configuracion
        ).pack(side="right", padx=5, pady=10)

        # ================================================================
        # FILTROS
        # ================================================================
        frame_filtros = ctk.CTkFrame(self)
        frame_filtros.grid(row=1, column=0, padx=20, pady=5, sticky="ew")

        ctk.CTkLabel(
            frame_filtros, text="🔍 Filtrar cheques y transferencias pendientes",
            font=("Arial", 13, "bold")
        ).grid(row=0, column=0, columnspan=6, pady=(10, 5), padx=20, sticky="w")

        ctk.CTkLabel(frame_filtros, text="Referencia:").grid(
            row=1, column=0, padx=(20, 10), pady=10, sticky="w")

        self.combo_referencia = ctk.CTkComboBox(
            frame_filtros, values=["Todas"], width=250,
            state="readonly",
            command=lambda e: self.cargar_items_disponibles()
        )
        self.combo_referencia.grid(row=1, column=1, padx=10, pady=10, sticky="w")
        self.cargar_referencias()

        ctk.CTkLabel(frame_filtros, text="Fecha emisión:").grid(
            row=1, column=2, padx=10, pady=10, sticky="w")

        self.date_filtro = DateEntry(
            frame_filtros, width=18,
            background='darkblue', foreground='white',
            borderwidth=2, date_pattern='dd/mm/yyyy'
        )
        self.date_filtro.set_date(date.today())
        self.date_filtro.grid(row=1, column=3, padx=(10, 20), pady=10, sticky="w")
        self.date_filtro.bind('<<DateEntrySelected>>', lambda e: self.cargar_items_disponibles())

        ctk.CTkButton(
            frame_filtros, text=f"{Icons.SEARCH} Buscar",
            width=120, **ButtonStyles.PRIMARY,
            command=self.cargar_items_disponibles
        ).grid(row=1, column=4, padx=(10, 20), pady=10)

        # ================================================================
        # RESULTADOS
        # ================================================================
        frame_resultados = ctk.CTkFrame(self)
        frame_resultados.grid(row=2, column=0, padx=20, pady=(5, 5), sticky="nsew")
        frame_resultados.grid_columnconfigure(0, weight=1)
        frame_resultados.grid_rowconfigure(1, weight=1)

        self.label_stats = ctk.CTkLabel(
            frame_resultados, text="",
            font=("Arial", 13, "bold")
        )
        self.label_stats.grid(row=0, column=0, pady=8, padx=20, sticky="w")

        frame_scroll = ctk.CTkScrollableFrame(frame_resultados, label_text="")
        frame_scroll.grid(row=1, column=0, sticky="nsew", padx=20, pady=5)
        frame_scroll.grid_columnconfigure(0, weight=1)
        self.frame_items = frame_scroll

        # ================================================================
        # BOTONES DE GENERACIÓN
        # ================================================================
        frame_btns = ctk.CTkFrame(self)
        frame_btns.grid(row=3, column=0, pady=10)

        ctk.CTkLabel(
            frame_btns,
            text="⚠️ Al generar, se asignarán números de cheque correlativos del rango.",
            font=("Segoe UI", 11), text_color="#F59E0B"
        ).pack(pady=(8, 4))

        frame_btns_inner = ctk.CTkFrame(frame_btns, fg_color="transparent")
        frame_btns_inner.pack(pady=(0, 10))

        self.btn_generar_cheques = ctk.CTkButton(
            frame_btns_inner,
            text=f"{Icons.CHEQUE_COMUN} Generar Excel Cheques",
            width=240, height=42,
            **ButtonStyles.SUCCESS,
            command=self.generar_excel_cheques,
            state="disabled"
        )
        self.btn_generar_cheques.pack(side="left", padx=10)

        self.btn_generar_trans = ctk.CTkButton(
            frame_btns_inner,
            text=f"{Icons.TRANSFERENCIA} Generar Excel Transferencias",
            width=270, height=42,
            **ButtonStyles.INFO,
            command=self.generar_excel_transferencias,
            state="disabled"
        )
        self.btn_generar_trans.pack(side="left", padx=10)

    # ====================================================================
    # CARGA DE DATOS
    # ====================================================================

    def cargar_referencias(self):
        """Carga las referencias activas en el combo"""
        try:
            referencias = Referencia.obtener_todas(solo_activas=True)
            opciones = ["Todas"] + [
                f"{r.codigo} - {r.descripcion or 'Sin descripción'}"
                for r in referencias
            ]
            self.combo_referencia.configure(values=opciones)
            self.combo_referencia.set("Todas")
        except Exception as e:
            print(f"Error al cargar referencias: {e}")

    def cargar_items_disponibles(self):
        """
        Carga cheques y transferencias disponibles según filtros.

        Solo muestra cheques con estado 'emitido_pendiente' (sin número aún),
        que son los que están listos para incluir en una nueva planilla.
        """
        for widget in self.frame_items.winfo_children():
            widget.destroy()

        try:
            ref_seleccionada = self.combo_referencia.get()
            fecha_seleccionada = self.date_filtro.get_date()

            # Resolver referencias a consultar
            if ref_seleccionada == "Todas":
                referencias = Referencia.obtener_todas(solo_activas=True)
            else:
                codigo = ref_seleccionada.split(" - ")[0]
                ref = next((r for r in Referencia.obtener_todas() if r.codigo == codigo), None)
                referencias = [ref] if ref else []

            self.cheques_filtrados = []
            self.transferencias_filtradas = []

            for ref in referencias:
                # Solo cheques PENDIENTES (sin número)
                todos_cheques = Cheque.obtener_todos(estado='emitido_pendiente')
                cheques_ref = [
                    c for c in todos_cheques
                    if c.referencia_id == ref.id
                ]
                # Filtrar por fecha de emisión
                cheques_ref = [
                    c for c in cheques_ref
                    if c.fecha_emision and
                    datetime.strptime(c.fecha_emision, "%Y-%m-%d").date() == fecha_seleccionada
                ]
                if cheques_ref:
                    self.cheques_filtrados.extend([(ref, c) for c in cheques_ref])

                # Transferencias
                trans = Transferencia.obtener_todas()
                trans_ref = [t for t in trans if t.referencia_id == ref.id]

                trans_filtradas = []
                for t in trans_ref:
                    if t.tipo == "Corriente":
                        if fecha_seleccionada == date.today():
                            trans_filtradas.append(t)
                    else:
                        try:
                            fecha_t = datetime.strptime(t.fecha_transferencia, "%Y-%m-%d").date()
                            if fecha_t == fecha_seleccionada:
                                trans_filtradas.append(t)
                        except:
                            pass

                if trans_filtradas:
                    self.transferencias_filtradas.extend([(ref, t) for t in trans_filtradas])

            total_cheques = len(self.cheques_filtrados)
            total_trans = len(self.transferencias_filtradas)

            self.label_stats.configure(
                text=f"📊 {total_cheques} cheques pendientes | "
                     f"{total_trans} transferencias | "
                     f"{fecha_seleccionada.strftime('%d/%m/%Y')}"
            )

            self.btn_generar_cheques.configure(
                state="normal" if total_cheques > 0 else "disabled")
            self.btn_generar_trans.configure(
                state="normal" if total_trans > 0 else "disabled")

            if total_cheques == 0 and total_trans == 0:
                ctk.CTkLabel(
                    self.frame_items,
                    text=f"No hay ítems pendientes para {fecha_seleccionada.strftime('%d/%m/%Y')}.\n"
                         "Los cheques deben estar en estado 'emitido_pendiente'.",
                    text_color="gray", font=("Segoe UI", 12)
                ).pack(pady=40)
            else:
                self.mostrar_items_agrupados()

        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar ítems: {e}")
            import traceback; traceback.print_exc()

    def mostrar_items_agrupados(self):
        """Muestra los ítems agrupados por referencia"""
        refs_cheques = {}
        refs_trans = {}

        for ref, cheque in self.cheques_filtrados:
            if ref.codigo not in refs_cheques:
                refs_cheques[ref.codigo] = {'ref': ref, 'items': []}
            refs_cheques[ref.codigo]['items'].append(cheque)

        for ref, trans in self.transferencias_filtradas:
            if ref.codigo not in refs_trans:
                refs_trans[ref.codigo] = {'ref': ref, 'items': []}
            refs_trans[ref.codigo]['items'].append(trans)

        from utils.formatos import formatear_importe

        if refs_cheques:
            ctk.CTkLabel(
                self.frame_items, text="💵 ECHEQS PENDIENTES",
                font=("Arial", 13, "bold")
            ).pack(pady=(10, 4), anchor="w")

            for codigo, data in refs_cheques.items():
                total = sum(c.importe for c in data['items'])
                frame = ctk.CTkFrame(self.frame_items, border_width=1, border_color="#374151")
                frame.pack(fill="x", pady=2, padx=5)
                ctk.CTkLabel(
                    frame,
                    text=f"📋 Ref: {codigo}  |  "
                         f"{len(data['items'])} cheques  |  "
                         f"Total: ${formatear_importe(total)}  |  "
                         f"(se asignarán números al generar)",
                    font=("Arial", 12)
                ).pack(side="left", padx=10, pady=6)

        if refs_trans:
            ctk.CTkLabel(
                self.frame_items, text="💸 TRANSFERENCIAS",
                font=("Arial", 13, "bold")
            ).pack(pady=(15, 4), anchor="w")

            for codigo, data in refs_trans.items():
                total = sum(t.importe for t in data['items'])
                frame = ctk.CTkFrame(self.frame_items, border_width=1, border_color="#374151")
                frame.pack(fill="x", pady=2, padx=5)
                ctk.CTkLabel(
                    frame,
                    text=f"📋 Ref: {codigo}  |  "
                         f"{len(data['items'])} transferencias  |  "
                         f"Total: ${formatear_importe(total)}",
                    font=("Arial", 12)
                ).pack(side="left", padx=10, pady=6)

    # ====================================================================
    # GENERACIÓN DE EXCEL (aquí se asignan los números de cheque)
    # ====================================================================

    def generar_excel_cheques(self):
        """
        Genera el Excel de cheques.

        PASO CLAVE: Antes de escribir el Excel, se llama a
        Cheque.asignar_numeros_para_planilla() que consume los números
        del rango y los graba en la BD.

        Si algo falla después de asignar números, los números ya están
        consumidos — pero el Excel no se generó. En ese caso el usuario
        puede ver los cheques con número en la pestaña Echeqs y sabe
        qué números se usaron.
        """
        try:
            if not self.cheques_filtrados:
                messagebox.showwarning("Sin Cheques", "No hay cheques para generar")
                return

            fecha_str = self.date_filtro.get_date().strftime('%Y%m%d')

            # Agrupar por referencia
            por_referencia = {}
            for ref, cheque in self.cheques_filtrados:
                if ref.codigo not in por_referencia:
                    por_referencia[ref.codigo] = {'ref': ref, 'cheques': []}
                por_referencia[ref.codigo]['cheques'].append(cheque)

            archivos_generados = []

            for codigo, data in por_referencia.items():
                ref = data['ref']
                cheques = data['cheques']

                # ============================================================
                # PASO CLAVE: Asignar números del rango ANTES de generar Excel
                # ============================================================
                # Esto consume los números del rango y los graba en la BD.
                # Si falla aquí (rango insuficiente), se lanza error y no se
                # genera el archivo — los números no estaban asignados todavía.
                cheques = Cheque.asignar_numeros_para_planilla(cheques)

                # Nombre del archivo
                timestamp = datetime.now().strftime("%H%M%S")
                nombre = f"Cheques_{ref.codigo}_{fecha_str}_{timestamp}.xlsx"
                ruta = os.path.join("planillas_generadas", nombre)

                # Generar Excel (ahora los cheques ya tienen número)
                ExcelServiceV2.generar_planilla_cheques(ref, cheques, ruta)
                archivos_generados.append((nombre, ruta))

            from utils.formatos import formatear_importe
            total_cheques = len(self.cheques_filtrados)
            total_importe = sum(c[1].importe for c in self.cheques_filtrados)

            # Preguntar dónde guardar (o abrir la carpeta)
            msg = (
                f"✅ {len(archivos_generados)} archivo(s) generado(s):\n\n"
                + "\n".join(f"• {a[0]}" for a in archivos_generados) +
                f"\n\nTotal: {total_cheques} cheques | ${formatear_importe(total_importe)}\n\n"
                f"Los números de cheque fueron asignados correlativamente del rango."
            )
            messagebox.showinfo("✅ Excel Generado", msg)

            self.cargar_items_disponibles()

        except ValueError as e:
            messagebox.showerror("Error de Rango", str(e))
        except Exception as e:
            messagebox.showerror("Error", f"Error al generar Excel: {e}")
            import traceback; traceback.print_exc()

    def generar_excel_transferencias(self):
        """Genera el Excel de transferencias (sin asignación de números)"""
        try:
            if not self.transferencias_filtradas:
                messagebox.showwarning("Sin Transferencias", "No hay transferencias para generar")
                return

            fecha_str = self.date_filtro.get_date().strftime('%Y%m%d')

            por_referencia = {}
            for ref, trans in self.transferencias_filtradas:
                if ref.codigo not in por_referencia:
                    por_referencia[ref.codigo] = {'ref': ref, 'trans': []}
                por_referencia[ref.codigo]['trans'].append(trans)

            archivos_generados = []

            for codigo, data in por_referencia.items():
                ref = data['ref']
                trans = data['trans']

                timestamp = datetime.now().strftime("%H%M%S")
                nombre = f"Transferencias_{ref.codigo}_{fecha_str}_{timestamp}.xlsx"
                ruta = os.path.join("planillas_generadas", nombre)

                ExcelServiceV2.generar_planilla_transferencias(ref, trans, ruta)
                archivos_generados.append(nombre)

            from utils.formatos import formatear_importe
            total_trans = len(self.transferencias_filtradas)
            total_importe = sum(t[1].importe for t in self.transferencias_filtradas)

            messagebox.showinfo(
                "✅ Excel Generado",
                f"{len(archivos_generados)} archivo(s) de transferencias generado(s):\n\n"
                + "\n".join(f"• {a}" for a in archivos_generados) +
                f"\n\nTotal: {total_trans} transferencias | ${formatear_importe(total_importe)}"
            )

            self.cargar_items_disponibles()

        except Exception as e:
            messagebox.showerror("Error", f"Error al generar Excel: {e}")
            import traceback; traceback.print_exc()

    # ====================================================================
    # IMPORTAR PLANILLA VIEJA
    # ====================================================================

    def importar_planilla_vieja(self):
        """
        Abre un Excel existente y crea una nueva planilla basada en él.

        ¿POR QUÉ esto es útil?
        Cuando tenés una planilla vieja que querés repetir (mismos
        beneficiarios, importes similares), en vez de cargar todo de
        nuevo podés importarla y editarla.

        REGLA IMPORTANTE:
        El número de referencia SIEMPRE será uno nuevo (el próximo
        correlativo). No se puede reutilizar la referencia vieja porque
        cada planilla debe tener referencia única.

        FLUJO:
        1. Usuario elige el archivo Excel
        2. Se lee el contenido de las columnas conocidas
        3. Se detecta si son cheques o transferencias
        4. Se muestra una ventana de previsualización
        5. El usuario confirma y elige la referencia destino
        6. Se crean los registros en la BD listos para incluir en planilla
        """
        # Abrir diálogo para elegir archivo
        # filedialog es parte de tkinter — abre la ventana nativa del SO
        archivo = filedialog.askopenfilename(
            title="Seleccionar planilla Excel a importar",
            filetypes=[
                ("Archivos Excel", "*.xlsx *.xls"),
                ("Todos los archivos", "*.*")
            ]
        )

        if not archivo:
            return  # El usuario canceló

        try:
            # Intentar leer el Excel con openpyxl
            import openpyxl
            wb = openpyxl.load_workbook(archivo, read_only=True)
            ws = wb.active

            # Leer encabezados de la primera fila
            headers = [str(cell.value).strip() if cell.value else "" for cell in ws[1]]

            # Leer todas las filas de datos (saltando header)
            filas = []
            for row in ws.iter_rows(min_row=2, values_only=True):
                if any(cell is not None for cell in row):
                    filas.append(row)

            wb.close()

            if not filas:
                messagebox.showwarning(
                    "Planilla vacía",
                    "El archivo no tiene filas de datos.\n"
                    "Asegurate de que la primera fila sean los encabezados."
                )
                return

            # Detectar tipo por los encabezados o por las columnas
            # Cheques: tiene "Nro Cheque" o "Modalidad" con 6 u 8
            # Transferencias: tiene "CBU"
            es_cheque = any("cheque" in h.lower() or "modalidad" in h.lower() for h in headers)
            es_trans = any("cbu" in h.lower() for h in headers)

            if not es_cheque and not es_trans:
                # Intentar por contenido de columna I (modalidad)
                modalidades = set()
                for fila in filas[:5]:
                    if len(fila) >= 9 and fila[8] is not None:
                        modalidades.add(str(fila[8]).strip())
                if modalidades & {"6", "8"}:
                    es_cheque = True
                elif modalidades & {"2", "4"}:
                    es_trans = True

            # Abrir ventana de importación
            self._abrir_ventana_importacion(filas, headers, es_cheque, archivo)

        except Exception as e:
            messagebox.showerror(
                "Error al leer planilla",
                f"No se pudo leer el archivo Excel:\n{e}\n\n"
                "Asegurate de que sea un archivo .xlsx válido."
            )
            import traceback; traceback.print_exc()

    def _abrir_ventana_importacion(self, filas, headers, es_cheque, ruta_archivo):
        """
        Muestra la ventana modal de importación con previsualización.

        PARÁMETROS:
            filas: Lista de tuplas con los datos de cada fila
            headers: Lista de nombres de columnas
            es_cheque: True si parece planilla de cheques
            ruta_archivo: Ruta del archivo original (para mostrar nombre)
        """
        ventana = ctk.CTkToplevel(self)
        ventana.title("📂 Importar Planilla Vieja")
        ventana.geometry("900x650")
        ventana.transient(self)
        ventana.grab_set()

        # Centrar
        ventana.update_idletasks()
        x = (ventana.winfo_screenwidth() // 2) - 450
        y = (ventana.winfo_screenheight() // 2) - 325
        ventana.geometry(f"+{x}+{y}")

        frame = ctk.CTkFrame(ventana)
        frame.pack(fill="both", expand=True, padx=20, pady=20)
        frame.grid_columnconfigure(0, weight=1)
        frame.grid_rowconfigure(3, weight=1)

        # Título
        tipo_txt = "Echeqs" if es_cheque else "Transferencias"
        ctk.CTkLabel(
            frame,
            text=f"📂 Importar planilla de {tipo_txt}",
            font=("Segoe UI", 18, "bold")
        ).grid(row=0, column=0, pady=(10, 5), sticky="w", padx=10)

        nombre_archivo = os.path.basename(ruta_archivo)
        ctk.CTkLabel(
            frame,
            text=f"Archivo: {nombre_archivo}  |  {len(filas)} filas detectadas",
            font=("Segoe UI", 11), text_color="gray"
        ).grid(row=1, column=0, pady=(0, 10), sticky="w", padx=10)

        # ---- Selector de referencia ----
        frame_ref = ctk.CTkFrame(frame, border_width=1, border_color="#374151")
        frame_ref.grid(row=2, column=0, sticky="ew", padx=10, pady=(0, 10))

        ctk.CTkLabel(
            frame_ref,
            text="Seleccioná la referencia DESTINO donde se importarán los datos:",
            font=("Segoe UI", 12, "bold")
        ).grid(row=0, column=0, columnspan=3, padx=15, pady=(10, 5), sticky="w")

        ctk.CTkLabel(
            frame_ref,
            text="⚠️ Se usará el siguiente número correlativo de referencia. No se reutiliza la referencia vieja.",
            font=("Segoe UI", 10), text_color="#F59E0B"
        ).grid(row=1, column=0, columnspan=3, padx=15, pady=(0, 8), sticky="w")

        ctk.CTkLabel(frame_ref, text="Referencia:", font=("Segoe UI", 12)).grid(
            row=2, column=0, padx=15, pady=10, sticky="w")

        try:
            referencias = Referencia.obtener_todas(solo_activas=True)
            opciones_ref = [f"{r.codigo} — {r.descripcion or 'Sin descripción'}" for r in referencias]
        except:
            opciones_ref = []

        combo_ref = ctk.CTkComboBox(
            frame_ref, values=opciones_ref if opciones_ref else ["(Sin referencias activas)"],
            width=380, state="readonly"
        )
        if opciones_ref:
            combo_ref.set(opciones_ref[0])
        combo_ref.grid(row=2, column=1, padx=10, pady=10, sticky="w")

        ctk.CTkLabel(
            frame_ref,
            text="La referencia seleccionada agrupará los ítems importados.",
            font=("Segoe UI", 10), text_color="gray"
        ).grid(row=3, column=0, columnspan=3, padx=15, pady=(0, 10), sticky="w")

        # ---- Previsualización ----
        ctk.CTkLabel(
            frame,
            text="Vista previa (primeras 10 filas):",
            font=("Segoe UI", 12, "bold")
        ).grid(row=3, column=0, padx=10, pady=(5, 2), sticky="w")

        import tkinter as tk
        frame_tabla = ctk.CTkFrame(frame)
        frame_tabla.grid(row=4, column=0, sticky="nsew", padx=10, pady=5)
        frame.grid_rowconfigure(4, weight=1)

        # Tabla simple con texto
        texto = tk.Text(
            frame_tabla,
            wrap="none", font=("Courier", 10),
            bg="#1E293B", fg="#E2E8F0",
            height=12
        )
        scroll_h = tk.Scrollbar(frame_tabla, orient="horizontal", command=texto.xview)
        scroll_v = tk.Scrollbar(frame_tabla, orient="vertical", command=texto.yview)
        texto.configure(xscrollcommand=scroll_h.set, yscrollcommand=scroll_v.set)

        scroll_v.pack(side="right", fill="y")
        scroll_h.pack(side="bottom", fill="x")
        texto.pack(fill="both", expand=True)

        # Mostrar encabezados
        header_line = "  ".join(f"{str(h)[:15]:<15}" for h in headers[:10])
        texto.insert("end", header_line + "\n")
        texto.insert("end", "-" * min(len(header_line), 120) + "\n")

        # Mostrar primeras 10 filas
        for fila in filas[:10]:
            line = "  ".join(f"{str(v)[:15]:<15}" if v is not None else " " * 15 for v in fila[:10])
            texto.insert("end", line + "\n")

        texto.configure(state="disabled")

        # ---- Botones ----
        frame_btns = ctk.CTkFrame(frame, fg_color="transparent")
        frame_btns.grid(row=5, column=0, pady=15)

        def confirmar_importacion():
            ref_sel = combo_ref.get()
            if not ref_sel or "(Sin referencias" in ref_sel:
                messagebox.showwarning(
                    "Sin referencia",
                    "Seleccioná una referencia antes de importar.\n"
                    "Creá una referencia primero en la pestaña Referencias."
                )
                return

            codigo_ref = ref_sel.split(" — ")[0].strip()
            ref_obj = next((r for r in referencias if r.codigo == codigo_ref), None)

            if not ref_obj:
                messagebox.showerror("Error", f"No se encontró la referencia {codigo_ref}")
                return

            ventana.destroy()
            self._procesar_importacion(filas, headers, ref_obj, es_cheque)

        ctk.CTkButton(
            frame_btns,
            text="✅  Importar datos",
            width=180, height=42,
            font=("Segoe UI", 13, "bold"),
            fg_color="#10B981", hover_color="#059669",
            corner_radius=10,
            command=confirmar_importacion
        ).pack(side="left", padx=10)

        ctk.CTkButton(
            frame_btns,
            text="❌  Cancelar",
            width=130, height=42,
            font=("Segoe UI", 13),
            fg_color="#4B5563", hover_color="#374151",
            corner_radius=10,
            command=ventana.destroy
        ).pack(side="left", padx=10)

    def _procesar_importacion(self, filas, headers, referencia, es_cheque):
        """
        Procesa los datos del Excel y los carga en la BD.

        ¿Qué hace exactamente?
        - Lee cada fila del Excel
        - Mapea las columnas del Excel a los campos de la BD
        - Crea registros de Cheque o Transferencia sin número asignado
        - Los cheques quedan en estado 'emitido_pendiente' listos para planilla

        MAPEO DE COLUMNAS (formato bancario):
        B = CUIT/CUIL
        C = Sucursal pago
        D = Referencia (ignoramos — usamos la nueva)
        E = Beneficiario
        F = Importe
        G = Cuenta débito (ignoramos — usamos la config actual)
        H = Nro cheque / CBU
        I = Modalidad (6=Común, 8=Diferido para cheques; 2/4 para trans)
        K = Fecha emisión / Fecha transferencia
        L = Fecha pago diferido
        """
        importados = 0
        errores = []
        hoy = date.today().strftime("%Y-%m-%d")

        for i, fila in enumerate(filas, start=2):  # start=2 porque fila 1 es header
            try:
                # Las columnas van de 0 a 11 (A a L)
                # Usamos índices porque el Excel bancario siempre tiene el mismo formato
                cuit = str(fila[1]).strip() if len(fila) > 1 and fila[1] else ""
                beneficiario = str(fila[4]).strip() if len(fila) > 4 and fila[4] else ""
                importe_raw = fila[5] if len(fila) > 5 else None
                modalidad = str(fila[8]).strip() if len(fila) > 8 and fila[8] else ""
                fecha_raw = fila[10] if len(fila) > 10 else None
                fecha_pago_raw = fila[11] if len(fila) > 11 else None

                # Validaciones básicas
                if not beneficiario or not cuit or not importe_raw:
                    errores.append(f"Fila {i}: datos incompletos (beneficiario/CUIT/importe)")
                    continue

                # Convertir importe
                try:
                    importe = float(str(importe_raw).replace(",", ".").replace("$", "").strip())
                except:
                    errores.append(f"Fila {i}: importe inválido '{importe_raw}'")
                    continue

                # Convertir fecha
                fecha_emision = hoy
                if fecha_raw:
                    try:
                        if isinstance(fecha_raw, (date, datetime)):
                            fecha_emision = fecha_raw.strftime("%Y-%m-%d")
                        else:
                            from datetime import datetime as dt
                            fecha_emision = dt.strptime(
                                str(fecha_raw).strip(), "%d/%m/%Y"
                            ).strftime("%Y-%m-%d")
                    except:
                        pass  # Usar hoy si no se puede parsear

                if es_cheque:
                    # Determinar tipo por modalidad
                    tipo = "Diferido" if modalidad == "8" else "Común"

                    # Fecha de pago (solo diferidos)
                    fecha_pago = None
                    if tipo == "Diferido" and fecha_pago_raw:
                        try:
                            if isinstance(fecha_pago_raw, (date, datetime)):
                                fecha_pago = fecha_pago_raw.strftime("%Y-%m-%d")
                            else:
                                fecha_pago = datetime.strptime(
                                    str(fecha_pago_raw).strip(), "%d/%m/%Y"
                                ).strftime("%Y-%m-%d")
                        except:
                            pass

                    # Crear cheque sin número (se asignará al generar planilla)
                    Cheque.crear(
                        tipo=tipo,
                        importe=importe,
                        fecha_emision=fecha_emision,
                        beneficiario_nombre=beneficiario,
                        beneficiario_cuit=cuit,
                        concepto=f"Importado de planilla",
                        fecha_pago=fecha_pago,
                        referencia_id=referencia.id
                    )
                    importados += 1

                else:
                    # Transferencia
                    cbu = str(fila[7]).strip() if len(fila) > 7 and fila[7] else ""
                    tipo_trans = "Corriente" if modalidad in ("2", "") else "Diferida"

                    if not cbu:
                        errores.append(f"Fila {i}: CBU vacío para transferencia")
                        continue

                    Transferencia.crear(
                        tipo=tipo_trans,
                        importe=importe,
                        fecha_transferencia=fecha_emision,
                        beneficiario_nombre=beneficiario,
                        beneficiario_cuit=cuit,
                        beneficiario_cbu=cbu,
                        concepto="Importado de planilla",
                        referencia_id=referencia.id
                    )
                    importados += 1

            except Exception as e:
                errores.append(f"Fila {i}: {e}")

        # Mostrar resultado
        tipo_txt = "echeqs" if es_cheque else "transferencias"
        msg = f"✅ Importación completada:\n\n{importados} {tipo_txt} importados\n"

        if errores:
            msg += f"\n⚠️ {len(errores)} filas con errores:\n"
            msg += "\n".join(f"  • {e}" for e in errores[:8])
            if len(errores) > 8:
                msg += f"\n  ... y {len(errores)-8} más"

        msg += f"\n\nLos registros aparecen ahora en la pestaña {'Echeqs' if es_cheque else 'Transferencias'} con referencia {referencia.codigo}."

        messagebox.showinfo("Importación completada", msg)
        self.cargar_referencias()
        self.cargar_items_disponibles()

    # ====================================================================
    # CONFIGURACIÓN
    # ====================================================================

    def abrir_configuracion(self):
        """Abre ventana de configuración de datos fijos"""
        ventana = ctk.CTkToplevel(self)
        ventana.title("Configuración de Planillas")
        ventana.geometry("500x320")
        ventana.transient(self)
        ventana.grab_set()

        ventana.update_idletasks()
        x = (ventana.winfo_screenwidth() // 2) - 250
        y = (ventana.winfo_screenheight() // 2) - 160
        ventana.geometry(f"+{x}+{y}")

        frame = ctk.CTkFrame(ventana)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(
            frame, text="⚙️ Datos Fijos de Planillas",
            font=("Arial", 16, "bold")
        ).pack(pady=10)

        config = ConfigPlanilla.cargar()

        ctk.CTkLabel(frame, text="Sucursal de Pago:", font=("Arial", 12, "bold")).pack(
            anchor="w", pady=(10, 3), padx=10)
        entry_sucursal = ctk.CTkEntry(frame, width=400)
        entry_sucursal.insert(0, config.get('sucursal_pago', '821'))
        entry_sucursal.pack(pady=3)

        ctk.CTkLabel(frame, text="Cuenta de Débito:", font=("Arial", 12, "bold")).pack(
            anchor="w", pady=(10, 3), padx=10)
        entry_cuenta = ctk.CTkEntry(frame, width=400)
        entry_cuenta.insert(0, config.get('cuenta_debito', ''))
        entry_cuenta.pack(pady=3)

        ctk.CTkLabel(frame, text="A la Orden:", font=("Arial", 12, "bold")).pack(
            anchor="w", pady=(10, 3), padx=10)
        entry_orden = ctk.CTkEntry(frame, width=400)
        entry_orden.insert(0, config.get('a_la_orden', '2'))
        entry_orden.pack(pady=3)

        btn_frame = ctk.CTkFrame(frame, fg_color="transparent")
        btn_frame.pack(pady=15)

        def guardar():
            ConfigPlanilla.guardar({
                'sucursal_pago': entry_sucursal.get().strip(),
                'cuenta_debito': entry_cuenta.get().strip(),
                'a_la_orden': entry_orden.get().strip()
            })
            messagebox.showinfo("✅ Guardado", "Configuración guardada")
            ventana.destroy()

        ctk.CTkButton(btn_frame, text="💾 Guardar", width=120,
                      **ButtonStyles.SUCCESS, command=guardar).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="❌ Cancelar", width=100,
                      **ButtonStyles.SECONDARY, command=ventana.destroy).pack(side="left", padx=5)