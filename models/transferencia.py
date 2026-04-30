"""
============================================================================
MODEL - TRANSFERENCIA (VERSIÓN EDUCATIVA)
============================================================================
Gestiona transferencias bancarias registradas para planillas.

TIPOS:
- Corriente: Fecha de hoy
- Diferida: Fecha futura

DIFERENCIA CON CHEQUES:
- No tiene número (no viene de rangos)
- No tiene estados de seguimiento
- Se registra y listo (para incluir en planilla)
============================================================================
"""

from config.database import DatabaseConfig
from models.agenda import ContactoTransferencia
from utils.validators import validar_cuit, validar_cbu
from datetime import datetime, date


class Transferencia:
    """
    Representa una transferencia bancaria registrada.
    
    FLUJO:
    1. Registrar transferencia (con referencia)
    2. Se incluye en planilla
    3. Se exporta a Excel
    """
    
    def __init__(self, id=None, tipo=None, importe=None, fecha_transferencia=None,
                 beneficiario_nombre=None, beneficiario_cuit=None, beneficiario_cbu=None,
                 banco=None, concepto=None, referencia_id=None, planilla_id=None,
                 fecha_creacion=None):
        """Constructor - Inicializa todos los atributos"""
        self.id = id
        self.tipo = tipo
        self.importe = importe
        self.fecha_transferencia = fecha_transferencia
        self.beneficiario_nombre = beneficiario_nombre
        self.beneficiario_cuit = beneficiario_cuit
        self.beneficiario_cbu = beneficiario_cbu
        self.banco = banco
        self.concepto = concepto
        self.referencia_id = referencia_id
        self.planilla_id = planilla_id
        self.fecha_creacion = fecha_creacion
    
    @classmethod
    def crear(cls, tipo, importe, fecha_transferencia, beneficiario_nombre,
              beneficiario_cuit, beneficiario_cbu, banco, concepto='', referencia_id=None):
        """
        Crea una transferencia bancaria.
        
        VALIDACIONES:
        1. Tipo válido ("Corriente" o "Diferida")
        2. Importe > 0
        3. CUIT válido
        4. CBU válido
        5. Fecha según tipo:
           - Corriente: debe ser hoy
           - Diferida: debe ser futura
        
        PARÁMETROS:
            tipo (str): "Corriente" o "Diferida"
            importe (float): Monto de la transferencia
            fecha_transferencia (date): Cuándo se transferirá
            beneficiario_nombre (str): Nombre del beneficiario
            beneficiario_cuit (str): CUIT del beneficiario
            beneficiario_cbu (str): CBU destino
            banco (str): Nombre del banco
            concepto (str): Descripción opcional
            referencia_id (int): Referencia asociada (opcional)
        
        RETORNA:
            Transferencia: Objeto creado
        """
        # === VALIDACIONES ===
        
        tipo = tipo.strip().capitalize()
        if tipo not in ["Corriente", "Diferida"]:
            raise ValueError("Tipo debe ser 'Corriente' o 'Diferida'")
        
        if importe <= 0:
            raise ValueError("El importe debe ser mayor a 0")
        
        valido, mensaje = validar_cuit(beneficiario_cuit)
        if not valido:
            raise ValueError(f"CUIT inválido: {mensaje}")
        
        valido, mensaje = validar_cbu(beneficiario_cbu)
        if not valido:
            raise ValueError(f"CBU inválido: {mensaje}")
        
        # === VALIDAR FECHA SEGÚN TIPO ===
        
        if tipo == "Corriente":
            # Debe ser hoy
            if fecha_transferencia != date.today():
                raise ValueError(
                    f"Las transferencias Corrientes deben ser de HOY.\n"
                    f"Hoy: {date.today().strftime('%d/%m/%Y')}\n"
                    f"Ingresaste: {fecha_transferencia.strftime('%d/%m/%Y')}"
                )
        else:  # Diferida
            # Debe ser futura
            if fecha_transferencia <= date.today():
                raise ValueError(
                    f"Las transferencias Diferidas deben ser FUTURAS.\n"
                    f"Hoy: {date.today().strftime('%d/%m/%Y')}\n"
                    f"Ingresaste: {fecha_transferencia.strftime('%d/%m/%Y')}"
                )
        
        # === INSERTAR EN BD ===
        
        # Tabla: items_planilla (se usará para las transferencias)
        # NOTA: En el schema existe transferencias_en_planilla pero
        # aquí crearemos una tabla separada para transferencias registradas
        
        query = """
            INSERT INTO transferencias_registradas
            (tipo, importe, fecha_transferencia, 
             beneficiario_nombre, beneficiario_cuit, beneficiario_cbu,
             banco, concepto, referencia_id, planilla_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        
        try:
            id_nuevo = DatabaseConfig.ejecutar_query(
                query,
                params=(tipo, importe, fecha_transferencia,
                       beneficiario_nombre, beneficiario_cuit, beneficiario_cbu,
                       banco, concepto, referencia_id, None)
            )
            
            return cls(
                id=id_nuevo,
                tipo=tipo,
                importe=importe,
                fecha_transferencia=fecha_transferencia,
                beneficiario_nombre=beneficiario_nombre,
                beneficiario_cuit=beneficiario_cuit,
                beneficiario_cbu=beneficiario_cbu,
                banco=banco,
                concepto=concepto,
                referencia_id=referencia_id,
                planilla_id=None
            )
        
        except Exception as e:
            raise Exception(f"Error al crear transferencia: {e}")
    
    @classmethod
    def obtener_por_id(cls, id):
        """Busca transferencia por ID"""
        query = "SELECT * FROM transferencias_registradas WHERE id = ?"
        fila = DatabaseConfig.ejecutar_query(query, params=(id,), fetch_one=True)
        
        if fila:
            return cls(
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
                planilla_id=fila['planilla_id'],
                fecha_creacion=fila['fecha_creacion']
            )
        return None
    
    @classmethod
    def obtener_todas(cls, tipo=None, referencia_id=None):
        """
        Obtiene transferencias con filtros opcionales.
        
        EJEMPLO:
            # Todas las corrientes
            trans = Transferencia.obtener_todas(tipo="Corriente")
            
            # Todas de una referencia
            trans = Transferencia.obtener_todas(referencia_id=5)
        """
        query = "SELECT * FROM transferencias_registradas WHERE 1=1"
        params = []
        
        if tipo:
            query += " AND tipo = ?"
            params.append(tipo)
        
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
            tipo=fila['tipo'],
            importe=fila['importe'],
            fecha_transferencia=fila['fecha_transferencia'],
            beneficiario_nombre=fila['beneficiario_nombre'],
            beneficiario_cuit=fila['beneficiario_cuit'],
            beneficiario_cbu=fila['beneficiario_cbu'],
            banco=fila['banco'],
            concepto=fila['concepto'],
            referencia_id=fila['referencia_id'],
            planilla_id=fila['planilla_id'],
            fecha_creacion=fila['fecha_creacion']
        ) for fila in filas]
    
    def actualizar(self):
        """Guarda cambios en BD"""
        if not self.id:
            raise ValueError("No se puede actualizar sin ID")
        
        query = """
            UPDATE transferencias_registradas
            SET tipo = ?, importe = ?, fecha_transferencia = ?,
                beneficiario_nombre = ?, beneficiario_cuit = ?, beneficiario_cbu = ?,
                banco = ?, concepto = ?, referencia_id = ?, planilla_id = ?
            WHERE id = ?
        """
        
        DatabaseConfig.ejecutar_query(
            query,
            params=(self.tipo, self.importe, self.fecha_transferencia,
                   self.beneficiario_nombre, self.beneficiario_cuit, 
                   self.beneficiario_cbu, self.banco, self.concepto,
                   self.referencia_id, self.planilla_id, self.id)
        )
    
    def eliminar(self):
        """
        Elimina la transferencia.
        
        IMPORTANTE: Solo si no está en planilla
        """
        if self.planilla_id:
            raise ValueError(
                "No se puede eliminar una transferencia que ya está en una planilla"
            )
        
        query = "DELETE FROM transferencias_registradas WHERE id = ?"
        DatabaseConfig.ejecutar_query(query, params=(self.id,))
    
    def __str__(self):
        """Representación legible"""
        return (f"Transferencia {self.tipo} - ${self.importe:,.2f} - "
                f"{self.beneficiario_nombre}")
    
    def __repr__(self):
        """Representación técnica"""
        return f"Transferencia(id={self.id}, tipo='{self.tipo}', importe={self.importe})"


# ============================================================================
# TESTING
# ============================================================================

if __name__ == "__main__":
    print("=== TESTING TRANSFERENCIA ===\n")
    
    try:
        from datetime import timedelta
        
        # Test 1: Transferencia Corriente
        print("1. Creando transferencia Corriente...")
        trans_corriente = Transferencia.crear(
            tipo="Corriente",
            importe=25000.00,
            fecha_transferencia=date.today(),  # HOY
            beneficiario_nombre="Juan Pérez",
            beneficiario_cuit="20-12345678-9",
            beneficiario_cbu="0170099520000003912345",
            banco="Banco Macro"
        )
        print(f"   ✓ Creada: {trans_corriente}\n")
        
        # Test 2: Transferencia Diferida
        print("2. Creando transferencia Diferida...")
        trans_diferida = Transferencia.crear(
            tipo="Diferida",
            importe=50000.00,
            fecha_transferencia=date.today() + timedelta(days=10),  # FUTURO
            beneficiario_nombre="María López",
            beneficiario_cuit="27-98765432-1",
            beneficiario_cbu="0070099520000003912345",
            banco="Banco Galicia"
        )
        print(f"   ✓ Creada: {trans_diferida}\n")
        
        # Test 3: Listar todas
        print("3. Listando todas las transferencias...")
        todas = Transferencia.obtener_todas()
        for t in todas:
            print(f"   - {t}")
        
        print("\n=== TESTS COMPLETADOS ===")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()