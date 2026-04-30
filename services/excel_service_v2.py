"""
============================================================================
SERVICE - EXCEL V2 (FORMATO BANCARIO CORRECTO)
============================================================================
Genera archivos Excel separados para cheques y transferencias.
============================================================================
"""

from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from datetime import datetime, date
from config.config_planilla import ConfigPlanilla
import os


class ExcelServiceV2:
    """Servicio para generar archivos Excel bancarios"""
    
    @classmethod
    def generar_planilla_cheques(cls, referencia, cheques, ruta_salida):
        """
        Genera Excel de CHEQUES con formato bancario.
        
        COLUMNAS:
        B: CUIT/CUIL
        C: Sucursal pago (821)
        D: Referencia
        E: Beneficiario
        F: Importe
        G: Cuenta débito (331500000017602)
        H: Nro cheque
        I: Modalidad (6=Común, 8=Diferido)
        J: A la orden (2)
        K: Fecha emisión
        L: Fecha pago (solo diferidos)
        """
        # Cargar configuración
        config = ConfigPlanilla.cargar()
        sucursal = config.get('sucursal_pago', '821')
        cuenta = config.get('cuenta_debito', '331500000017602')
        a_la_orden = config.get('a_la_orden', '2')
        
        # Crear workbook
        wb = Workbook()
        ws = wb.active
        ws.title = "Cheques"
        
        # Encabezados
        headers = [
            "",  # A - vacía
            "CUIT/CUIL",  # B
            "Suc Pago",  # C
            "Referencia",  # D
            "Beneficiario",  # E
            "Importe",  # F
            "Cuenta Débito",  # G
            "Nro Cheque",  # H
            "Modalidad",  # I
            "A la Orden",  # J
            "Fecha Emisión",  # K
            "Fecha Pago"  # L
        ]
        
        ws.append(headers)
        
        # Estilo header
        header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        header_font = Font(bold=True, color="FFFFFF")
        
        for col_num, cell in enumerate(ws[1], 1):
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal='center', vertical='center')
        
        # Datos
        fecha_hoy = date.today().strftime('%d/%m/%Y')
        
        for cheque in cheques:
            # Determinar modalidad
            modalidad = "8" if cheque.tipo == "Diferido" else "6"
            
            # Fecha de pago (solo para diferidos)
            fecha_pago = ""
            if cheque.tipo == "Diferido" and cheque.fecha_pago:
                try:
                    fecha_obj = datetime.strptime(cheque.fecha_pago, "%Y-%m-%d").date()
                    fecha_pago = fecha_obj.strftime('%d/%m/%Y')
                except:
                    pass
            
            fila = [
                "",  # A
                cheque.beneficiario_cuit,  # B
                sucursal,  # C
                referencia.codigo,  # D
                cheque.beneficiario_nombre,  # E
                cheque.importe,  # F
                cuenta,  # G
                str(cheque.numero_cheque),  # H
                modalidad,  # I
                a_la_orden,  # J
                fecha_hoy,  # K
                fecha_pago  # L
            ]
            
            ws.append(fila)
        
        # Ajustar anchos
        ws.column_dimensions['A'].width = 3
        ws.column_dimensions['B'].width = 15
        ws.column_dimensions['C'].width = 10
        ws.column_dimensions['D'].width = 15
        ws.column_dimensions['E'].width = 30
        ws.column_dimensions['F'].width = 15
        ws.column_dimensions['G'].width = 20
        ws.column_dimensions['H'].width = 12
        ws.column_dimensions['I'].width = 12
        ws.column_dimensions['J'].width = 12
        ws.column_dimensions['K'].width = 15
        ws.column_dimensions['L'].width = 15
        
        # Crear directorio si no existe
        os.makedirs(os.path.dirname(ruta_salida), exist_ok=True)
        
        # Guardar
        wb.save(ruta_salida)
        return ruta_salida
    
    @classmethod
    def generar_planilla_transferencias(cls, referencia, transferencias, ruta_salida):
        """
        Genera Excel de TRANSFERENCIAS con formato bancario.
        
        COLUMNAS:
        B: CUIT/CUIL
        C: Sucursal pago (821)
        D: Referencia
        E: Beneficiario
        F: Importe
        G: Cuenta débito (331500000017602)
        H: CBU beneficiario
        I: Modalidad (2=Macro, 4=Otros)
        J: Vacía
        K: Fecha transferencia
        L: Vacía
        """
        # Cargar configuración
        config = ConfigPlanilla.cargar()
        sucursal = config.get('sucursal_pago', '821')
        cuenta = config.get('cuenta_debito', '331500000017602')
        
        # Crear workbook
        wb = Workbook()
        ws = wb.active
        ws.title = "Transferencias"
        
        # Encabezados
        headers = [
            "",  # A
            "CUIT/CUIL",  # B
            "Suc Pago",  # C
            "Referencia",  # D
            "Beneficiario",  # E
            "Importe",  # F
            "Cuenta Débito",  # G
            "CBU",  # H
            "Modalidad",  # I
            "",  # J - vacía
            "Fecha",  # K
            ""  # L - vacía
        ]
        
        ws.append(headers)
        
        # Estilo header
        header_fill = PatternFill(start_color="1ABC9C", end_color="1ABC9C", fill_type="solid")
        header_font = Font(bold=True, color="FFFFFF")
        
        for col_num, cell in enumerate(ws[1], 1):
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal='center', vertical='center')
        
        # Datos
        fecha_hoy = date.today().strftime('%d/%m/%Y')
        
        for trans in transferencias:
            # Determinar modalidad según banco
            # 2 = Banco Macro, 4 = Otros bancos
            modalidad = "2" if trans.banco and "macro" in trans.banco.lower() else "4"
            
            # Fecha según tipo
            if trans.tipo == "Corriente":
                fecha = fecha_hoy
            else:  # Diferida
                try:
                    fecha_obj = datetime.strptime(trans.fecha_transferencia, "%Y-%m-%d").date()
                    fecha = fecha_obj.strftime('%d/%m/%Y')
                except:
                    fecha = trans.fecha_transferencia
            
            fila = [
                "",  # A
                trans.beneficiario_cuit,  # B
                sucursal,  # C
                referencia.codigo,  # D
                trans.beneficiario_nombre,  # E
                trans.importe,  # F
                cuenta,  # G
                trans.beneficiario_cbu,  # H
                modalidad,  # I
                "",  # J
                fecha,  # K
                ""  # L
            ]
            
            ws.append(fila)
        
        # Ajustar anchos
        ws.column_dimensions['A'].width = 3
        ws.column_dimensions['B'].width = 15
        ws.column_dimensions['C'].width = 10
        ws.column_dimensions['D'].width = 15
        ws.column_dimensions['E'].width = 30
        ws.column_dimensions['F'].width = 15
        ws.column_dimensions['G'].width = 20
        ws.column_dimensions['H'].width = 25
        ws.column_dimensions['I'].width = 12
        ws.column_dimensions['J'].width = 5
        ws.column_dimensions['K'].width = 15
        ws.column_dimensions['L'].width = 5
        
        # Crear directorio si no existe
        os.makedirs(os.path.dirname(ruta_salida), exist_ok=True)
        
        # Guardar
        wb.save(ruta_salida)
        return ruta_salida