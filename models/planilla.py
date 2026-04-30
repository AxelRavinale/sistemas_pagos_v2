"""
============================================================================
MODEL - PLANILLA (VERSIÓN EDUCATIVA)
============================================================================
Gestiona planillas de pago que agrupan cheques y transferencias.

FLUJO:
1. Crear planilla para una referencia
2. Agregar cheques y transferencias
3. Generar Excel
4. Marcar como generada/descargada

CONCEPTO CLAVE:
Una planilla es como un "lote" de pagos que se procesa junto.
============================================================================
"""

from config.database import DatabaseConfig
from models.referencia import Referencia
from models.cheque import Cheque
from models.transferencia import Transferencia
from datetime import datetime, date


class Planilla:
    """
    Representa una planilla de pagos.
    
    ESTADOS:
    - borrador: En construcción
    - generada: Excel creado
    - descargada: Usuario descargó el archivo
    """
    
    def __init__(self, id=None, referencia_id=None, numero_planilla=None,
                 sucursal=None, cuenta_debito=None, archivo_excel=None,
                 estado='borrador', fecha_creacion=None):
        """Constructor"""
        self.id = id
        self.referencia_id = referencia_id
        self.numero_planilla = numero_planilla
        self.sucursal = sucursal
        self.cuenta_debito = cuenta_debito
        self.archivo_excel = archivo_excel
        self.estado = estado
        self.fecha_creacion = fecha_creacion
    
    @classmethod
    def crear(cls, referencia_id, sucursal='', cuenta_debito=''):
        """
        Crea una planilla nueva.
        
        PARÁMETROS:
            referencia_id (int): ID de la referencia
            sucursal (str): Sucursal bancaria (opcional)
            cuenta_debito (str): Cuenta de débito (opcional)
        
        RETORNA:
            Planilla: Objeto creado
        """
        # Validar que existe la referencia
        referencia = Referencia.obtener_por_id(referencia_id)
        if not referencia:
            raise ValueError(f"No existe la referencia con ID {referencia_id}")
        
        if not referencia.activa:
            raise ValueError(
                f"La referencia {referencia.codigo} está inactiva.\n"
                "No se pueden crear planillas con referencias inactivas."
            )
        
        # Obtener próximo número de planilla
        query = """
            SELECT COALESCE(MAX(numero_planilla), 0) + 1 as proximo
            FROM planillas
        """
        resultado = DatabaseConfig.ejecutar_query(query, fetch_one=True)
        numero_planilla = resultado['proximo']
        
        # Insertar
        query = """
            INSERT INTO planillas 
            (referencia_id, numero_planilla, sucursal, cuenta_debito, estado)
            VALUES (?, ?, ?, ?, ?)
        """
        
        try:
            id_nuevo = DatabaseConfig.ejecutar_query(
                query,
                params=(referencia_id, numero_planilla, sucursal, 
                       cuenta_debito, 'borrador')
            )
            
            return cls(
                id=id_nuevo,
                referencia_id=referencia_id,
                numero_planilla=numero_planilla,
                sucursal=sucursal,
                cuenta_debito=cuenta_debito,
                estado='borrador'
            )
        
        except Exception as e:
            raise Exception(f"Error al crear planilla: {e}")
    
    @classmethod
    def obtener_por_id(cls, id):
        """Busca planilla por ID"""
        query = "SELECT * FROM planillas WHERE id = ?"
        fila = DatabaseConfig.ejecutar_query(query, params=(id,), fetch_one=True)
        
        if fila:
            return cls(
                id=fila['id'],
                referencia_id=fila['referencia_id'],
                numero_planilla=fila['numero_planilla'],
                sucursal=fila['sucursal'],
                cuenta_debito=fila['cuenta_debito'],
                archivo_excel=fila['archivo_excel'],
                estado=fila['estado'],
                fecha_creacion=fila['fecha_creacion']
            )
        return None
    
    @classmethod
    def obtener_todas(cls, estado=None, referencia_id=None):
        """
        Obtiene planillas con filtros opcionales.
        
        EJEMPLO:
            # Todas las borradores
            planillas = Planilla.obtener_todas(estado="borrador")
            
            # Todas de una referencia
            planillas = Planilla.obtener_todas(referencia_id=5)
        """
        query = "SELECT * FROM planillas WHERE 1=1"
        params = []
        
        if estado:
            query += " AND estado = ?"
            params.append(estado)
        
        if referencia_id:
            query += " AND referencia_id = ?"
            params.append(referencia_id)
        
        query += " ORDER BY fecha_creacion DESC"
        
        filas = DatabaseConfig.ejecutar_query(
            query,
            params=tuple(params) if params else None,
            fetch_all=True
        )
        
        return [cls(
            id=fila['id'],
            referencia_id=fila['referencia_id'],
            numero_planilla=fila['numero_planilla'],
            sucursal=fila['sucursal'],
            cuenta_debito=fila['cuenta_debito'],
            archivo_excel=fila['archivo_excel'],
            estado=fila['estado'],
            fecha_creacion=fila['fecha_creacion']
        ) for fila in filas]
    
    def actualizar(self):
        """Guarda cambios en BD"""
        if not self.id:
            raise ValueError("No se puede actualizar sin ID")
        
        query = """
            UPDATE planillas
            SET referencia_id = ?, numero_planilla = ?, sucursal = ?,
                cuenta_debito = ?, archivo_excel = ?, estado = ?
            WHERE id = ?
        """
        
        DatabaseConfig.ejecutar_query(
            query,
            params=(self.referencia_id, self.numero_planilla, self.sucursal,
                   self.cuenta_debito, self.archivo_excel, self.estado, self.id)
        )
    
    # ========================================================================
    # MÉTODOS DE ITEMS (Cheques y Transferencias)
    # ========================================================================
    
    def obtener_cheques(self):
        """
        Obtiene todos los cheques de la planilla.
        
        RETORNA:
            list: Lista de objetos Cheque
        """
        query = """
            SELECT * FROM cheques_emitidos
            WHERE referencia_id = ?
            ORDER BY tipo, numero_cheque
        """
        
        filas = DatabaseConfig.ejecutar_query(
            query,
            params=(self.referencia_id,),
            fetch_all=True
        )
        
        cheques = []
        for fila in filas:
            cheque = Cheque(
                id=fila['id'],
                tipo=fila['tipo'],
                numero_cheque=fila['numero_cheque'],
                importe=fila['importe'],
                fecha_emision=fila['fecha_emision'],
                fecha_pago=fila['fecha_pago'],
                beneficiario_nombre=fila['beneficiario_nombre'],
                beneficiario_cuit=fila['beneficiario_cuit'],
                concepto=fila['concepto'],
                estado=fila['estado'],
                rango_id=fila['rango_id']
            )
            cheques.append(cheque)
        
        return cheques
    
    def obtener_transferencias(self):
        """
        Obtiene todas las transferencias de la planilla.
        
        RETORNA:
            list: Lista de objetos Transferencia
        """
        query = """
            SELECT * FROM transferencias_registradas
            WHERE referencia_id = ?
            ORDER BY tipo, fecha_transferencia
        """
        
        filas = DatabaseConfig.ejecutar_query(
            query,
            params=(self.referencia_id,),
            fetch_all=True
        )
        
        transferencias = []
        for fila in filas:
            trans = Transferencia(
                id=fila['id'],
                tipo=fila['tipo'],
                importe=fila['importe'],
                fecha_transferencia=fila['fecha_transferencia'],
                beneficiario_nombre=fila['beneficiario_nombre'],
                beneficiario_cuit=fila['beneficiario_cuit'],
                beneficiario_cbu=fila['beneficiario_cbu'],
                banco=fila['banco'],
                concepto=fila['concepto'],
                referencia_id=fila['referencia_id'],
                planilla_id=fila['planilla_id']
            )
            transferencias.append(trans)
        
        return transferencias
    
    def contar_items(self):
        """
        Cuenta cheques y transferencias.
        
        RETORNA:
            dict: {'cheques': int, 'transferencias': int, 'total': int}
        """
        cheques = len(self.obtener_cheques())
        transferencias = len(self.obtener_transferencias())
        
        return {
            'cheques': cheques,
            'transferencias': transferencias,
            'total': cheques + transferencias
        }
    
    def calcular_totales(self):
        """
        Calcula totales de importes.
        
        RETORNA:
            dict: {'total_cheques': float, 'total_transferencias': float, 'total_general': float}
        """
        cheques = self.obtener_cheques()
        transferencias = self.obtener_transferencias()
        
        total_cheques = sum(c.importe for c in cheques)
        total_transferencias = sum(t.importe for t in transferencias)
        
        return {
            'total_cheques': total_cheques,
            'total_transferencias': total_transferencias,
            'total_general': total_cheques + total_transferencias
        }
    
    def vincular_items(self):
        """
        Vincula todos los cheques y transferencias a esta planilla.
        
        IMPORTANTE: Actualiza planilla_id en cheques_emitidos y transferencias_registradas
        """
        # Actualizar cheques
        query_cheques = """
            UPDATE cheques_emitidos
            SET planilla_id = ?
            WHERE referencia_id = ? AND (planilla_id IS NULL OR planilla_id = ?)
        """
        
        DatabaseConfig.ejecutar_query(
            query_cheques,
            params=(self.id, self.referencia_id, self.id)
        )
        
        # Actualizar transferencias
        query_trans = """
            UPDATE transferencias_registradas
            SET planilla_id = ?
            WHERE referencia_id = ? AND (planilla_id IS NULL OR planilla_id = ?)
        """
        
        DatabaseConfig.ejecutar_query(
            query_trans,
            params=(self.id, self.referencia_id, self.id)
        )
    
    def marcar_como_generada(self, ruta_archivo):
        """
        Marca la planilla como generada.
        
        PARÁMETROS:
            ruta_archivo (str): Ruta del archivo Excel generado
        """
        self.archivo_excel = ruta_archivo
        self.estado = 'generada'
        self.actualizar()
    
    def marcar_como_descargada(self):
        """Marca la planilla como descargada"""
        self.estado = 'descargada'
        self.actualizar()
    
    def __str__(self):
        """Representación legible"""
        return f"Planilla #{self.numero_planilla} - {self.estado}"
    
    def __repr__(self):
        """Representación técnica"""
        return f"Planilla(id={self.id}, num={self.numero_planilla}, estado='{self.estado}')"


# ============================================================================
# TESTING
# ============================================================================

if __name__ == "__main__":
    print("=== TESTING PLANILLA ===\n")
    
    try:
        # Nota: Requiere una referencia existente
        print("1. Creando planilla...")
        # planilla = Planilla.crear(referencia_id=1, sucursal="001", cuenta_debito="123456")
        # print(f"   ✓ Creada: {planilla}\n")
        
        print("   (Descomentar código para probar con datos reales)")
        
    except Exception as e:
        print(f"❌ Error: {e}")