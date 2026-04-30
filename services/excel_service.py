"""
============================================================================
SERVICE - EXCEL (GENERACIÓN DE PLANILLAS BANCARIAS)
============================================================================
Genera archivos Excel con el formato requerido por el banco.

FORMATO:
- Columnas específicas según tipo de pago
- Formatos de fecha y moneda
- Validaciones de datos

REQUIERE: pip install openpyxl
============================================================================
"""

from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from datetime import datetime
import os


class ExcelService:
    """Servicio para generar archivos Excel de planillas"""
    
    # Modalidades de pago (según banco)
    MODALIDAD_TRANSFERENCIA_MACRO = 2
    MODALIDAD_TRANSFERENCIA_OTROS = 4
    MODALIDAD_ECHEQ_COMUN = 6
    MODALIDAD_ECHEQ_DIFERIDO = 8
    
    @classmethod
    def generar_planilla(cls, planilla, referencia, cheques, transferencias, ruta_salida):
        """
        Genera archivo Excel de la planilla.
        
        PARÁMETROS:
            planilla (Planilla): Objeto planilla
            referencia (Referencia): Objeto referencia
            cheques (list): Lista de Cheque
            transferencias (list): Lista de Transferencia
            ruta_salida (str): Donde guardar el archivo
        
        RETORNA:
            str: Ruta del archivo generado
        """
        # Crear workbook
        wb = Workbook()
        ws = wb.active
        ws.title = f"Planilla {planilla.numero_planilla}"
        
        # === CONFIGURAR ESTILOS ===
        
        # Encabezado
        header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        header_font = Font(color="FFFFFF", bold=True, size=11)
        header_alignment = Alignment(horizontal="center", vertical="center")
        
        # Bordes
        thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        
        # === TÍTULO DE LA PLANILLA ===
        
        ws.merge_cells('A1:K1')
        titulo = ws['A1']
        titulo.value = f"PLANILLA DE PAGOS - {referencia.codigo}"
        titulo.font = Font(size=14, bold=True)
        titulo.alignment = Alignment(horizontal="center")
        
        ws.merge_cells('A2:K2')
        subtitulo = ws['A2']
        subtitulo.value = f"Planilla N° {planilla.numero_planilla} - {datetime.now().strftime('%d/%m/%Y %H:%M')}"
        subtitulo.font = Font(size=10)
        subtitulo.alignment = Alignment(horizontal="center")
        
        # === ENCABEZADOS DE COLUMNAS ===
        
        headers = [
            "Tipo Doc.",
            "Nro. Doc.",
            "Identif. Pago",
            "Beneficiario",
            "Importe",
            "Cuenta Pago",
            "Modalidad",
            "Marca Reg.",
            "Fecha Emisión",
            "Fecha Pago",
            "Concepto"
        ]
        
        for col, header in enumerate(headers, start=1):
            cell = ws.cell(row=4, column=col)
            cell.value = header
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = header_alignment
            cell.border = thin_border
        
        # === DATOS - CHEQUES ===
        
        fila_actual = 5
        
        for cheque in cheques:
            # Tipo Doc (siempre CUIT para cheques)
            ws.cell(row=fila_actual, column=1).value = "CUIT"
            
            # Nro. Doc
            ws.cell(row=fila_actual, column=2).value = cheque.beneficiario_cuit
            
            # Identif. Pago (número de cheque)
            ws.cell(row=fila_actual, column=3).value = str(cheque.numero_cheque)
            
            # Beneficiario
            ws.cell(row=fila_actual, column=4).value = cheque.beneficiario_nombre
            
            # Importe
            cell_importe = ws.cell(row=fila_actual, column=5)
            cell_importe.value = cheque.importe
            cell_importe.number_format = '#,##0.00'
            
            # Cuenta Pago (número de cheque)
            ws.cell(row=fila_actual, column=6).value = str(cheque.numero_cheque)
            
            # Modalidad (6=Común, 8=Diferido)
            modalidad = cls.MODALIDAD_ECHEQ_COMUN if cheque.tipo == "Común" else cls.MODALIDAD_ECHEQ_DIFERIDO
            ws.cell(row=fila_actual, column=7).value = modalidad
            
            # Marca Registración (vacío para ahora)
            ws.cell(row=fila_actual, column=8).value = ""
            
            # Fecha Emisión
            if cheque.fecha_emision:
                try:
                    if isinstance(cheque.fecha_emision, str):
                        fecha = datetime.strptime(cheque.fecha_emision, "%Y-%m-%d")
                    else:
                        fecha = cheque.fecha_emision
                    ws.cell(row=fila_actual, column=9).value = fecha.strftime("%d/%m/%Y")
                except:
                    ws.cell(row=fila_actual, column=9).value = cheque.fecha_emision
            
            # Fecha Pago (solo para diferidos)
            if cheque.tipo == "Diferido" and cheque.fecha_pago:
                try:
                    if isinstance(cheque.fecha_pago, str):
                        fecha = datetime.strptime(cheque.fecha_pago, "%Y-%m-%d")
                    else:
                        fecha = cheque.fecha_pago
                    ws.cell(row=fila_actual, column=10).value = fecha.strftime("%d/%m/%Y")
                except:
                    ws.cell(row=fila_actual, column=10).value = cheque.fecha_pago
            else:
                ws.cell(row=fila_actual, column=10).value = ""
            
            # Concepto
            ws.cell(row=fila_actual, column=11).value = cheque.concepto or ""
            
            fila_actual += 1
        
        # === DATOS - TRANSFERENCIAS ===
        
        for trans in transferencias:
            # Tipo Doc
            ws.cell(row=fila_actual, column=1).value = "CUIT"
            
            # Nro. Doc
            ws.cell(row=fila_actual, column=2).value = trans.beneficiario_cuit
            
            # Identif. Pago (CBU)
            ws.cell(row=fila_actual, column=3).value = trans.beneficiario_cbu
            
            # Beneficiario
            ws.cell(row=fila_actual, column=4).value = trans.beneficiario_nombre
            
            # Importe
            cell_importe = ws.cell(row=fila_actual, column=5)
            cell_importe.value = trans.importe
            cell_importe.number_format = '#,##0.00'
            
            # Cuenta Pago (CBU)
            ws.cell(row=fila_actual, column=6).value = trans.beneficiario_cbu
            
            # Modalidad (2=Macro, 4=Otros - por ahora usamos 4)
            # TODO: Detectar si es Macro por código de banco
            modalidad = cls.MODALIDAD_TRANSFERENCIA_OTROS
            ws.cell(row=fila_actual, column=7).value = modalidad
            
            # Marca Registración
            ws.cell(row=fila_actual, column=8).value = ""
            
            # Fecha Emisión (fecha de transferencia)
            if trans.fecha_transferencia:
                try:
                    if isinstance(trans.fecha_transferencia, str):
                        fecha = datetime.strptime(trans.fecha_transferencia, "%Y-%m-%d")
                    else:
                        fecha = trans.fecha_transferencia
                    ws.cell(row=fila_actual, column=9).value = fecha.strftime("%d/%m/%Y")
                except:
                    ws.cell(row=fila_actual, column=9).value = trans.fecha_transferencia
            
            # Fecha Pago (solo para diferidas)
            if trans.tipo == "Diferida":
                ws.cell(row=fila_actual, column=10).value = ws.cell(row=fila_actual, column=9).value
            else:
                ws.cell(row=fila_actual, column=10).value = ""
            
            # Concepto
            ws.cell(row=fila_actual, column=11).value = trans.concepto or ""
            
            fila_actual += 1
        
        # === TOTALES ===
        
        fila_actual += 1
        
        total_cheques = sum(c.importe for c in cheques)
        total_trans = sum(t.importe for t in transferencias)
        total_general = total_cheques + total_trans
        
        # Total Cheques
        ws.cell(row=fila_actual, column=4).value = "Total Cheques:"
        ws.cell(row=fila_actual, column=4).font = Font(bold=True)
        cell_total_cheques = ws.cell(row=fila_actual, column=5)
        cell_total_cheques.value = total_cheques
        cell_total_cheques.number_format = '#,##0.00'
        cell_total_cheques.font = Font(bold=True)
        
        fila_actual += 1
        
        # Total Transferencias
        ws.cell(row=fila_actual, column=4).value = "Total Transferencias:"
        ws.cell(row=fila_actual, column=4).font = Font(bold=True)
        cell_total_trans = ws.cell(row=fila_actual, column=5)
        cell_total_trans.value = total_trans
        cell_total_trans.number_format = '#,##0.00'
        cell_total_trans.font = Font(bold=True)
        
        fila_actual += 1
        
        # Total General
        ws.cell(row=fila_actual, column=4).value = "TOTAL GENERAL:"
        ws.cell(row=fila_actual, column=4).font = Font(bold=True, size=12)
        cell_total_general = ws.cell(row=fila_actual, column=5)
        cell_total_general.value = total_general
        cell_total_general.number_format = '#,##0.00'
        cell_total_general.font = Font(bold=True, size=12)
        cell_total_general.fill = PatternFill(start_color="FFFF00", end_color="FFFF00", fill_type="solid")
        
        # === AJUSTAR ANCHOS DE COLUMNA ===
        
        ws.column_dimensions['A'].width = 12
        ws.column_dimensions['B'].width = 15
        ws.column_dimensions['C'].width = 25
        ws.column_dimensions['D'].width = 35
        ws.column_dimensions['E'].width = 15
        ws.column_dimensions['F'].width = 25
        ws.column_dimensions['G'].width = 12
        ws.column_dimensions['H'].width = 15
        ws.column_dimensions['I'].width = 15
        ws.column_dimensions['J'].width = 15
        ws.column_dimensions['K'].width = 30
        
        # === GUARDAR ===
        
        # Crear carpeta si no existe
        os.makedirs(os.path.dirname(ruta_salida) if os.path.dirname(ruta_salida) else '.', exist_ok=True)
        
        wb.save(ruta_salida)
        
        return ruta_salida