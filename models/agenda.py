"""
============================================================================
MODEL - AGENDA (CONTACTOS)
============================================================================
VERSIÓN EDUCATIVA CON EXPLICACIONES DETALLADAS

Este archivo maneja los contactos para:
- Cheques (solo nombre + CUIT)
- Transferencias (nombre + CUIT + CBU + banco)

Autor: Sistema de Gestión de Pagos
Versión: 2.0 Educativa
============================================================================
"""

from config.database import DatabaseConfig
from utils.validators import validar_cuit, validar_cbu


# ============================================================================
# CLASE 1: CONTACTO CHEQUE
# ============================================================================

class ContactoCheque:
    """
    Representa un contacto para pagos con cheque.
    
    CONCEPTOS QUE APRENDERÁS:
    1. Clases y Objetos en Python
    2. Métodos de Clase (@classmethod)
    3. Métodos de Instancia (self)
    4. Interacción con Base de Datos
    5. Validación de Datos
    
    ATRIBUTOS:
        id (int): Identificador único en la base de datos
        nombre (str): Nombre del beneficiario del cheque
        cuit (str): CUIT del beneficiario (formato: XX-XXXXXXXX-X)
        notas (str): Información adicional (opcional)
        activo (bool): True si está activo, False si fue desactivado
        fecha_creacion (datetime): Cuándo se creó el contacto
    """
    
    def __init__(self, id=None, nombre=None, cuit=None, notas=None, 
                 activo=True, fecha_creacion=None):
        """
        CONSTRUCTOR - Se ejecuta cuando creas un nuevo objeto.
        
        Ejemplo de uso:
            contacto = ContactoCheque(
                id=1,
                nombre="Juan Pérez",
                cuit="20-12345678-9",
                notas="Cliente VIP"
            )
        
        PARÁMETROS:
            id: ID de la base de datos (None si es nuevo)
            nombre: Nombre del contacto
            cuit: CUIT del contacto
            notas: Notas opcionales
            activo: Por defecto True
            fecha_creacion: Se establece automáticamente en BD
        
        ¿POR QUÉ self?
            'self' representa la instancia actual del objeto.
            Es como decir "este contacto en particular".
        """
        self.id = id
        self.nombre = nombre
        self.cuit = cuit
        self.notas = notas
        self.activo = activo
        self.fecha_creacion = fecha_creacion
    
    @classmethod
    def crear(cls, nombre, cuit, notas=''):
        """
        MÉTODO DE CLASE - Crea un contacto NUEVO y lo guarda en BD.
        
        ¿POR QUÉ @classmethod?
            Los métodos de clase se llaman sobre la CLASE, no sobre un objeto:
            
            contacto = ContactoCheque.crear("Juan", "20-12345678-9")
                       ↑                    ↑
                    Clase                Método de clase
        
        FLUJO DE EJECUCIÓN:
            1. Validar que el CUIT tenga formato correcto
            2. Verificar que no exista otro contacto con ese CUIT
            3. Insertar en base de datos
            4. Retornar el objeto creado
        
        PARÁMETROS:
            nombre (str): Nombre del beneficiario
            cuit (str): CUIT (puede venir con o sin guiones)
            notas (str): Notas opcionales (por defecto vacío)
        
        RETORNA:
            ContactoCheque: El objeto creado con su ID de BD
        
        EXCEPCIONES:
            ValueError: Si el CUIT es inválido o ya existe
            Exception: Si hay error al insertar en BD
        """
        # PASO 1: Normalizar y validar CUIT
        # .upper() convierte a mayúsculas
        # .strip() quita espacios al inicio y final
        cuit = cuit.upper().strip()
        
        # validar_cuit() viene de utils/validators.py
        # Retorna tupla: (es_valido, mensaje_error)
        valido, mensaje = validar_cuit(cuit)
        
        if not valido:
            # Si no es válido, lanzamos una excepción
            # Esto detiene la ejecución y muestra el error
            raise ValueError(mensaje)
        
        # PASO 2: Verificar que no exista
        # cls.existe() es otro método de clase (ver abajo)
        if cls.existe(cuit):
            raise ValueError(f"Ya existe un contacto con el CUIT {cuit}")
        
        # PASO 3: Preparar query SQL
        # ¿Por qué usar ? en lugar de poner los valores directamente?
        # Para evitar "SQL Injection" (ataques de seguridad)
        query = """
            INSERT INTO agenda_cheques (nombre, cuit, notas)
            VALUES (?, ?, ?)
        """
        
        try:
            # PASO 4: Ejecutar query
            # DatabaseConfig.ejecutar_query() es nuestra función helper
            # Retorna el ID del registro insertado
            id_nuevo = DatabaseConfig.ejecutar_query(
                query,
                params=(nombre, cuit, notas)  # Reemplaza los ? en orden
            )
            
            # PASO 5: Crear y retornar objeto
            # cls(...) es equivalente a ContactoCheque(...)
            # Pero permite que subclases hereden el comportamiento
            return cls(
                id=id_nuevo,
                nombre=nombre,
                cuit=cuit,
                notas=notas,
                activo=True
            )
        
        except Exception as e:
            # Si algo sale mal, lanzamos excepción con mensaje claro
            raise Exception(f"Error al crear contacto: {e}")
    
    @classmethod
    def existe(cls, cuit):
        """
        Verifica si ya existe un contacto con ese CUIT.
        
        ¿CÓMO FUNCIONA?
            1. Hace un COUNT en la base de datos
            2. Si COUNT > 0, entonces existe
        
        PARÁMETROS:
            cuit (str): CUIT a buscar
        
        RETORNA:
            bool: True si existe, False si no
        
        CONCEPTO SQL:
            COUNT(*) cuenta cuántas filas coinciden
            WHERE filtra por condición
        """
        query = "SELECT COUNT(*) as count FROM agenda_cheques WHERE cuit = ?"
        
        # fetch_one=True indica que solo esperamos UNA fila de resultado
        resultado = DatabaseConfig.ejecutar_query(
            query,
            params=(cuit.upper(),),
            fetch_one=True
        )
        
        # resultado es un diccionario: {'count': numero}
        # Retornamos True si count > 0
        return resultado['count'] > 0
    
    @classmethod
    def obtener_por_id(cls, id):
        """
        Busca un contacto por su ID.
        
        USO TÍPICO:
            contacto = ContactoCheque.obtener_por_id(5)
            if contacto:
                print(contacto.nombre)
            else:
                print("No existe")
        
        RETORNA:
            ContactoCheque si existe, None si no
        """
        query = "SELECT * FROM agenda_cheques WHERE id = ?"
        fila = DatabaseConfig.ejecutar_query(
            query,
            params=(id,),
            fetch_one=True
        )
        
        if fila:
            # Si encontramos, creamos objeto desde los datos de BD
            return cls(
                id=fila['id'],
                nombre=fila['nombre'],
                cuit=fila['cuit'],
                notas=fila['notas'],
                activo=bool(fila['activo']),  # Convertir 0/1 a False/True
                fecha_creacion=fila['fecha_creacion']
            )
        
        return None
    
    @classmethod
    def obtener_por_cuit(cls, cuit):
        """
        Busca un contacto por su CUIT.
        
        Similar a obtener_por_id pero busca por CUIT.
        """
        query = "SELECT * FROM agenda_cheques WHERE cuit = ?"
        fila = DatabaseConfig.ejecutar_query(
            query,
            params=(cuit.upper(),),
            fetch_one=True
        )
        
        if fila:
            return cls(
                id=fila['id'],
                nombre=fila['nombre'],
                cuit=fila['cuit'],
                notas=fila['notas'],
                activo=bool(fila['activo']),
                fecha_creacion=fila['fecha_creacion']
            )
        
        return None
    
    @classmethod
    def obtener_todos(cls, solo_activos=True):
        """
        Obtiene TODOS los contactos.
        
        PARÁMETROS:
            solo_activos (bool): Si True, solo trae activos
        
        RETORNA:
            list: Lista de objetos ContactoCheque
        
        CONCEPTO - LIST COMPREHENSION:
            [cls(...) for fila in filas]
            
            Es equivalente a:
            resultado = []
            for fila in filas:
                resultado.append(cls(...))
            return resultado
        """
        query = "SELECT * FROM agenda_cheques"
        
        if solo_activos:
            query += " WHERE activo = 1"
        
        query += " ORDER BY fecha_creacion DESC"
        
        # fetch_all=True retorna lista de filas
        filas = DatabaseConfig.ejecutar_query(query, fetch_all=True)
        
        # Convertir cada fila a objeto ContactoCheque
        return [cls(
            id=fila['id'],
            nombre=fila['nombre'],
            cuit=fila['cuit'],
            notas=fila['notas'],
            activo=bool(fila['activo']),
            fecha_creacion=fila['fecha_creacion']
        ) for fila in filas]
    
    def actualizar(self):
        """
        MÉTODO DE INSTANCIA - Guarda cambios del objeto en BD.
        
        ¿CUÁNDO USAR?
            contacto = ContactoCheque.obtener_por_id(5)
            contacto.nombre = "Nuevo Nombre"
            contacto.actualizar()  # ← Guarda en BD
        
        ¿POR QUÉ NO ES @classmethod?
            Porque trabaja con un objeto específico (self)
        """
        if not self.id:
            raise ValueError("No se puede actualizar sin ID")
        
        query = """
            UPDATE agenda_cheques
            SET nombre = ?, cuit = ?, notas = ?, activo = ?
            WHERE id = ?
        """
        
        try:
            DatabaseConfig.ejecutar_query(
                query,
                params=(
                    self.nombre,
                    self.cuit,
                    self.notas,
                    int(self.activo),  # Convertir True/False a 1/0
                    self.id
                )
            )
        except Exception as e:
            raise Exception(f"Error al actualizar: {e}")
    
    def desactivar(self):
        """
        Marca el contacto como inactivo.
        
        USO:
            contacto.desactivar()
        
        CONCEPTO:
            En lugar de BORRAR registros de BD, los "desactivamos"
            Así mantenemos historial y podemos reactivarlos
        """
        self.activo = False
        self.actualizar()
    
    def __str__(self):
        """
        Define cómo se ve el objeto cuando lo imprimes.
        
        USO:
            contacto = ContactoCheque(...)
            print(contacto)  # ← Llama a __str__()
        
        RETORNA:
            str: Representación legible
        """
        return f"{self.nombre} - CUIT: {self.cuit}"
    
    def __repr__(self):
        """
        Representación técnica del objeto.
        
        DIFERENCIA CON __str__:
            __str__: Para usuarios (legible)
            __repr__: Para programadores (debugging)
        """
        return f"ContactoCheque(id={self.id}, nombre='{self.nombre}')"


# ============================================================================
# CLASE 2: CONTACTO TRANSFERENCIA
# ============================================================================

class ContactoTransferencia:
    """
    Representa un contacto para transferencias bancarias.
    
    DIFERENCIAS CON ContactoCheque:
        + Tiene CBU (22 dígitos)
        + Tiene campo banco (opcional)
        + Validación adicional de CBU
    
    SIMILAR A ContactoCheque pero con campos extra.
    """
    
    def __init__(self, id=None, nombre=None, cuit=None, cbu=None, notas=None, 
                 banco=None, activo=True, fecha_creacion=None):
        """Constructor - Similar a ContactoCheque pero con CBU y banco"""
        self.id = id
        self.nombre = nombre
        self.cuit = cuit
        self.cbu = cbu
        self.notas = notas
        self.banco = banco
        self.activo = activo
        self.fecha_creacion = fecha_creacion
    
    @classmethod
    def crear(cls, nombre, cuit, cbu, notas='', banco=None):
        """
        Crea contacto de transferencia.
        
        VALIDACIONES DOBLES:
            1. Validar CUIT
            2. Validar CBU
        
        NOTA IMPORTANTE SOBRE CBU:
            - CBU NO lleva .upper() porque son solo números
            - CUIT SÍ lleva .upper() porque puede tener letras
        """
        # Validar CUIT
        cuit = cuit.upper().strip()
        valido_cuit, mensaje_cuit = validar_cuit(cuit)
        if not valido_cuit:
            raise ValueError(f"CUIT inválido: {mensaje_cuit}")
        
        # Validar CBU
        cbu = cbu.strip()  # Solo strip(), NO upper()
        valido_cbu, mensaje_cbu = validar_cbu(cbu)
        if not valido_cbu:
            raise ValueError(f"CBU inválido: {mensaje_cbu}")
        
        # Verificar que no exista (por CBU, que es único)
        if cls.obtener_por_cbu(cbu):
            raise ValueError(f"Ya existe un contacto con el CBU {cbu}")
        
        # Insertar - NOTA: 6 campos, 6 valores
        query = """
            INSERT INTO agenda_transferencias (nombre, cuit, cbu, notas, banco, activo)
            VALUES (?, ?, ?, ?, ?, ?)
        """
        
        try:
            id_nuevo = DatabaseConfig.ejecutar_query(
                query,
                params=(nombre, cuit, cbu, notas, banco, 1)
            )
            
            return cls(
                id=id_nuevo,
                nombre=nombre,
                cuit=cuit,
                cbu=cbu,
                notas=notas,
                banco=banco,
                activo=True
            )
        
        except Exception as e:
            raise Exception(f"Error al crear contacto: {e}")
    
    @classmethod
    def obtener_por_id(cls, id):
        """Obtiene por ID"""
        query = "SELECT * FROM agenda_transferencias WHERE id = ?"
        fila = DatabaseConfig.ejecutar_query(query, params=(id,), fetch_one=True)
        
        if fila:
            # MANEJO DEFENSIVO del campo 'banco'
            # Usamos try-except por si la columna no existe en BD vieja
            try:
                banco = fila['banco']
            except (KeyError, IndexError):
                banco = None
            
            return cls(
                id=fila['id'],
                nombre=fila['nombre'],
                cuit=fila['cuit'],
                cbu=fila['cbu'],
                notas=fila['notas'],
                banco=banco,
                activo=bool(fila['activo']),
                fecha_creacion=fila['fecha_creacion']
            )
        return None
    
    @classmethod
    def obtener_por_cbu(cls, cbu):
        """Obtiene por CBU"""
        query = "SELECT * FROM agenda_transferencias WHERE cbu = ?"
        fila = DatabaseConfig.ejecutar_query(query, params=(cbu,), fetch_one=True)
        
        if fila:
            try:
                banco = fila['banco']
            except (KeyError, IndexError):
                banco = None
            
            return cls(
                id=fila['id'],
                nombre=fila['nombre'],
                cuit=fila['cuit'],
                cbu=fila['cbu'],
                notas=fila['notas'],
                banco=banco,
                activo=bool(fila['activo']),
                fecha_creacion=fila['fecha_creacion']
            )
        return None
    
    @classmethod
    def obtener_todos(cls, solo_activos=True):
        """Obtiene todos los contactos"""
        query = "SELECT * FROM agenda_transferencias"
        if solo_activos:
            query += " WHERE activo = 1"
        query += " ORDER BY fecha_creacion DESC"
        
        filas = DatabaseConfig.ejecutar_query(query, fetch_all=True)
        
        return [cls(
            id=fila['id'],
            nombre=fila['nombre'],
            cuit=fila['cuit'],
            cbu=fila['cbu'],
            notas=fila['notas'],
            banco=fila.get('banco') if hasattr(fila, 'get') else (
                fila['banco'] if 'banco' in fila.keys() else None
            ),
            activo=bool(fila['activo']),
            fecha_creacion=fila['fecha_creacion']
        ) for fila in filas]
    
    def actualizar(self):
        """Actualiza el contacto"""
        if not self.id:
            raise ValueError("No se puede actualizar sin ID")
        
        query = """
            UPDATE agenda_transferencias
            SET nombre = ?, cuit = ?, cbu = ?, notas = ?, banco = ?, activo = ?
            WHERE id = ?
        """
        
        try:
            DatabaseConfig.ejecutar_query(
                query,
                params=(self.nombre, self.cuit, self.cbu, self.notas, 
                       self.banco, int(self.activo), self.id)
            )
        except Exception as e:
            raise Exception(f"Error al actualizar: {e}")
    
    def desactivar(self):
        """Desactiva el contacto"""
        self.activo = False
        self.actualizar()
    
    def __str__(self):
        return f"{self.nombre} - CBU: {self.cbu}"
    
    def __repr__(self):
        return f"ContactoTransferencia(id={self.id}, nombre='{self.nombre}')"


# ============================================================================
# FUNCIONES DE UTILIDAD
# ============================================================================

def buscar_contactos_cheque(termino):
    """
    Busca contactos de cheque por nombre, CUIT o notas.
    
    CONCEPTO SQL - LIKE:
        LIKE '%termino%' encuentra cualquier texto que CONTENGA 'termino'
        Ejemplos:
            'Juan' coincide con: 'Juan Pérez', 'María Juana', etc.
    
    PARÁMETROS:
        termino (str): Texto a buscar
    
    RETORNA:
        list: Lista de ContactoCheque que coinciden
    """
    query = """
        SELECT * FROM agenda_cheques 
        WHERE nombre LIKE ? OR cuit LIKE ? OR notas LIKE ?
        ORDER BY fecha_creacion DESC
    """
    
    # Agregar % antes y después para buscar CONTENGA
    termino_busqueda = f"%{termino.upper()}%"
    
    filas = DatabaseConfig.ejecutar_query(
        query,
        params=(termino_busqueda, termino_busqueda, termino_busqueda),
        fetch_all=True
    )
    
    return [ContactoCheque(
        id=fila['id'],
        nombre=fila['nombre'],
        cuit=fila['cuit'],
        notas=fila['notas'],
        activo=bool(fila['activo']),
        fecha_creacion=fila['fecha_creacion']
    ) for fila in filas]


def buscar_contactos_transferencia(termino):
    """
    Busca contactos de transferencia.
    
    Similar a buscar_contactos_cheque pero también busca en CBU y banco.
    """
    query = """
        SELECT * FROM agenda_transferencias 
        WHERE nombre LIKE ? OR cuit LIKE ? OR cbu LIKE ? OR notas LIKE ? OR banco LIKE ?
        ORDER BY fecha_creacion DESC
    """
    
    termino_busqueda = f"%{termino}%"
    
    filas = DatabaseConfig.ejecutar_query(
        query,
        params=(termino_busqueda, termino_busqueda, termino_busqueda, 
               termino_busqueda, termino_busqueda),
        fetch_all=True
    )
    
    return [ContactoTransferencia(
        id=fila['id'],
        nombre=fila['nombre'],
        cuit=fila['cuit'],
        cbu=fila['cbu'],
        notas=fila['notas'],
        banco=fila['banco'] if 'banco' in fila.keys() else None,
        activo=bool(fila['activo']),
        fecha_creacion=fila['fecha_creacion']
    ) for fila in filas]


# ============================================================================
# PUNTO DE ENTRADA (para testing)
# ============================================================================

if __name__ == "__main__":
    """
    Este bloque solo se ejecuta si ejecutás directamente este archivo:
        python models/agenda.py
    
    NO se ejecuta cuando importás el módulo:
        from models.agenda import ContactoCheque
    """
    print("Modelo Agenda cargado correctamente")
    print("Para testing, usa: python test.py")