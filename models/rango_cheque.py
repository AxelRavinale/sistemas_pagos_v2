"""
============================================================================
MODEL - RANGO CHEQUE (VERSIÓN EDUCATIVA)
============================================================================
Este módulo maneja los rangos de cheques disponibles.

CONCEPTOS QUE APRENDERÁS:
1. Gestión de rangos numéricos (inicio-fin)
2. Auto-incremento controlado
3. Cálculo de disponibilidad
4. Control de estados

Un rango de cheques representa una chequera física del banco.
Ejemplo: Cheques del 10000 al 10024 (25 cheques)
============================================================================
"""

from config.database import DatabaseConfig
from datetime import datetime


class RangoCheque:
    """
    Representa un rango de cheques de una chequera.
    
    EJEMPLO DEL MUNDO REAL:
        Recibís una chequera del banco con 25 cheques numerados:
        - Primer cheque: 10000
        - Último cheque: 10024
        
        Este objeto gestiona ese rango:
        - Sabe cuántos usaste
        - Sabe cuántos quedan
        - Te da el próximo número automáticamente
    
    ATRIBUTOS:
        id: ID único en BD
        tipo: "Común" o "Diferido"
        numero_orden: Orden de la chequera (1, 2, 3...)
        numero_inicial: Primer cheque del rango
        numero_final: Último cheque del rango
        cantidad_total: Total de cheques (final - inicial + 1)
        proximo_numero: Siguiente cheque a usar
        activo: Si está disponible para usar
        fecha_creacion: Cuándo se registró
    """
    
    def __init__(self, id=None, tipo=None, numero_orden=None, 
                 numero_inicial=None, numero_final=None, cantidad_total=None,
                 proximo_numero=None, activo=True, fecha_creacion=None):
        """
        Constructor del rango.
        
        CONCEPTO - Constructor:
            Es el método que se ejecuta al crear un objeto.
            Inicializa todos los atributos.
        
        EJEMPLO:
            rango = RangoCheque(
                id=1,
                tipo="Común",
                numero_orden=1,
                numero_inicial=10000,
                numero_final=10024
            )
        """
        self.id = id
        self.tipo = tipo
        self.numero_orden = numero_orden
        self.numero_inicial = numero_inicial
        self.numero_final = numero_final
        self.cantidad_total = cantidad_total
        self.proximo_numero = proximo_numero
        self.activo = activo
        self.fecha_creacion = fecha_creacion
    
    @classmethod
    def crear(cls, tipo, numero_orden, numero_inicial, numero_final):
        """
        Crea un nuevo rango de cheques en la BD.
        
        FLUJO PASO A PASO:
            1. Validar que tipo sea "Común" o "Diferido"
            2. Validar que los números sean lógicos
            3. Calcular cantidad total
            4. Verificar que no exista ya
            5. Insertar en BD
            6. Retornar objeto creado
        
        PARÁMETROS:
            tipo (str): "Común" o "Diferido"
            numero_orden (int): Orden de la chequera (1, 2, 3...)
            numero_inicial (int): Primer cheque
            numero_final (int): Último cheque
        
        RETORNA:
            RangoCheque: Objeto creado
        
        EJEMPLO:
            # Crear rango: Común orden 1, del 10000 al 10024
            rango = RangoCheque.crear("Común", 1, 10000, 10024)
            print(f"Creado rango con {rango.cantidad_total} cheques")
        """
        # ═══════════════════════════════════════════════════════════
        # PASO 1: VALIDAR TIPO
        # ═══════════════════════════════════════════════════════════
        
        tipo = tipo.strip().capitalize()  # "común" → "Común"
        
        if tipo not in ["Común", "Diferido"]:
            raise ValueError(
                "El tipo debe ser 'Común' o 'Diferido'\n"
                f"Recibido: '{tipo}'"
            )
        
        # ═══════════════════════════════════════════════════════════
        # PASO 2: VALIDAR NÚMEROS
        # ═══════════════════════════════════════════════════════════
        
        if numero_inicial <= 0:
            raise ValueError("El número inicial debe ser mayor a 0")
        
        if numero_final <= numero_inicial:
            raise ValueError(
                "El número final debe ser mayor al inicial\n"
                f"Inicial: {numero_inicial}, Final: {numero_final}"
            )
        
        # ═══════════════════════════════════════════════════════════
        # PASO 3: CALCULAR CANTIDAD TOTAL
        # ═══════════════════════════════════════════════════════════
        
        # CONCEPTO - Cálculo de cantidad en un rango:
        #   Del 10 al 15 hay: 15 - 10 + 1 = 6 números (10,11,12,13,14,15)
        #   Del 10000 al 10024 hay: 10024 - 10000 + 1 = 25 cheques
        
        cantidad_total = numero_final - numero_inicial + 1
        
        # ═══════════════════════════════════════════════════════════
        # PASO 4: VERIFICAR QUE NO EXISTA
        # ═══════════════════════════════════════════════════════════
        
        if cls.existe(tipo, numero_orden):
            raise ValueError(
                f"Ya existe un rango {tipo} con orden {numero_orden}\n"
                "Use otro número de orden o modifique el existente"
            )
        
        # ═══════════════════════════════════════════════════════════
        # PASO 5: INSERTAR EN BD
        # ═══════════════════════════════════════════════════════════
        
        query = """
            INSERT INTO rangos_cheques 
            (tipo, numero_orden, numero_inicial, numero_final, 
             cantidad_total, proximo_numero, activo)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """
        
        # IMPORTANTE: proximo_numero empieza en numero_inicial
        # Porque todavía no se usó ningún cheque
        
        try:
            id_nuevo = DatabaseConfig.ejecutar_query(
                query,
                params=(tipo, numero_orden, numero_inicial, numero_final,
                       cantidad_total, numero_inicial, 1)
            )
            
            # ═══════════════════════════════════════════════════════════
            # PASO 6: RETORNAR OBJETO CREADO
            # ═══════════════════════════════════════════════════════════
            
            return cls(
                id=id_nuevo,
                tipo=tipo,
                numero_orden=numero_orden,
                numero_inicial=numero_inicial,
                numero_final=numero_final,
                cantidad_total=cantidad_total,
                proximo_numero=numero_inicial,  # Empieza en el primero
                activo=True
            )
        
        except Exception as e:
            raise Exception(f"Error al crear rango: {e}")
    
    @classmethod
    def existe(cls, tipo, numero_orden):
        """
        Verifica si ya existe un rango con ese tipo y orden.
        
        CONCEPTO - Unicidad Compuesta:
            La combinación (tipo + numero_orden) debe ser única.
            Puede haber:
            - "Común" orden 1  ✓
            - "Común" orden 2  ✓
            - "Diferido" orden 1  ✓
            Pero NO puede haber dos "Común" orden 1
        
        PARÁMETROS:
            tipo (str): "Común" o "Diferido"
            numero_orden (int): Número de orden
        
        RETORNA:
            bool: True si existe, False si no
        """
        query = """
            SELECT COUNT(*) as count 
            FROM rangos_cheques 
            WHERE tipo = ? AND numero_orden = ?
        """
        
        resultado = DatabaseConfig.ejecutar_query(
            query,
            params=(tipo, numero_orden),
            fetch_one=True
        )
        
        return resultado['count'] > 0
    
    @classmethod
    def obtener_por_id(cls, id):
        """Busca un rango por su ID"""
        query = "SELECT * FROM rangos_cheques WHERE id = ?"
        fila = DatabaseConfig.ejecutar_query(query, params=(id,), fetch_one=True)
        
        if fila:
            return cls(
                id=fila['id'],
                tipo=fila['tipo'],
                numero_orden=fila['numero_orden'],
                numero_inicial=fila['numero_inicial'],
                numero_final=fila['numero_final'],
                cantidad_total=fila['cantidad_total'],
                proximo_numero=fila['proximo_numero'],
                activo=bool(fila['activo']),
                fecha_creacion=fila['fecha_creacion']
            )
        return None
    
    @classmethod
    def obtener_por_tipo_orden(cls, tipo, numero_orden):
        """
        Busca un rango específico por tipo y orden.
        
        EJEMPLO:
            rango = RangoCheque.obtener_por_tipo_orden("Común", 1)
            if rango:
                print(f"Rango encontrado: del {rango.numero_inicial} al {rango.numero_final}")
        """
        query = """
            SELECT * FROM rangos_cheques 
            WHERE tipo = ? AND numero_orden = ?
        """
        
        fila = DatabaseConfig.ejecutar_query(
            query,
            params=(tipo, numero_orden),
            fetch_one=True
        )
        
        if fila:
            return cls(
                id=fila['id'],
                tipo=fila['tipo'],
                numero_orden=fila['numero_orden'],
                numero_inicial=fila['numero_inicial'],
                numero_final=fila['numero_final'],
                cantidad_total=fila['cantidad_total'],
                proximo_numero=fila['proximo_numero'],
                activo=bool(fila['activo']),
                fecha_creacion=fila['fecha_creacion']
            )
        return None
    
    @classmethod
    def obtener_todos(cls, tipo=None, solo_activos=True):
        """
        Obtiene todos los rangos, con filtros opcionales.
        
        PARÁMETROS:
            tipo (str, optional): Filtrar por "Común" o "Diferido"
            solo_activos (bool): Si True, solo rangos activos
        
        RETORNA:
            list: Lista de objetos RangoCheque
        
        EJEMPLO:
            # Todos los rangos comunes activos
            rangos_comunes = RangoCheque.obtener_todos(tipo="Común")
            
            # Todos los rangos (activos e inactivos)
            todos = RangoCheque.obtener_todos(solo_activos=False)
        """
        query = "SELECT * FROM rangos_cheques WHERE 1=1"
        params = []
        
        if tipo:
            query += " AND tipo = ?"
            params.append(tipo)
        
        if solo_activos:
            query += " AND activo = 1"
        
        query += " ORDER BY tipo, numero_orden"
        
        filas = DatabaseConfig.ejecutar_query(
            query,
            params=tuple(params) if params else None,
            fetch_all=True
        )
        
        return [cls(
            id=fila['id'],
            tipo=fila['tipo'],
            numero_orden=fila['numero_orden'],
            numero_inicial=fila['numero_inicial'],
            numero_final=fila['numero_final'],
            cantidad_total=fila['cantidad_total'],
            proximo_numero=fila['proximo_numero'],
            activo=bool(fila['activo']),
            fecha_creacion=fila['fecha_creacion']
        ) for fila in filas]
    
    def actualizar(self):
        """
        Guarda cambios del rango en BD.
        
        CUÁNDO USAR:
            Cuando modificás atributos y querés persistir:
            
            rango = RangoCheque.obtener_por_id(1)
            rango.activo = False
            rango.actualizar()  # ← Guarda en BD
        """
        if not self.id:
            raise ValueError("No se puede actualizar sin ID")
        
        query = """
            UPDATE rangos_cheques
            SET tipo = ?, numero_orden = ?, numero_inicial = ?, 
                numero_final = ?, cantidad_total = ?, proximo_numero = ?, 
                activo = ?
            WHERE id = ?
        """
        
        try:
            DatabaseConfig.ejecutar_query(
                query,
                params=(self.tipo, self.numero_orden, self.numero_inicial,
                       self.numero_final, self.cantidad_total, 
                       self.proximo_numero, int(self.activo), self.id)
            )
        except Exception as e:
            raise Exception(f"Error al actualizar: {e}")
    
    # ═══════════════════════════════════════════════════════════════
    # MÉTODOS DE INFORMACIÓN (solo lectura)
    # ═══════════════════════════════════════════════════════════════
    
    def numeros_usados(self):
        """
        Calcula cuántos cheques ya se usaron del rango.
        
        FÓRMULA:
            Usados = próximo_numero - número_inicial
        
        EJEMPLO:
            Rango: del 10000 al 10024
            Próximo: 10005
            Usados: 10005 - 10000 = 5 cheques
            
            (Se usaron: 10000, 10001, 10002, 10003, 10004)
        
        RETORNA:
            int: Cantidad de cheques usados
        """
        return self.proximo_numero - self.numero_inicial
    
    def numeros_disponibles(self):
        """
        Calcula cuántos cheques quedan disponibles.
        
        FÓRMULA:
            Disponibles = cantidad_total - usados
        
        EJEMPLO:
            Total: 25 cheques
            Usados: 5 cheques
            Disponibles: 25 - 5 = 20 cheques
        
        RETORNA:
            int: Cantidad de cheques disponibles
        """
        return self.cantidad_total - self.numeros_usados()
    
    def porcentaje_usado(self):
        """
        Calcula qué porcentaje del rango se usó.
        
        FÓRMULA:
            Porcentaje = (usados / total) * 100
        
        EJEMPLO:
            Total: 25 cheques
            Usados: 5 cheques
            Porcentaje: (5 / 25) * 100 = 20%
        
        RETORNA:
            float: Porcentaje usado (0.0 a 100.0)
        """
        if self.cantidad_total == 0:
            return 0.0
        
        return (self.numeros_usados() / self.cantidad_total) * 100
    
    def tiene_disponibles(self):
        """
        Verifica si aún quedan cheques disponibles.
        
        RETORNA:
            bool: True si quedan cheques, False si se agotó
        
        EJEMPLO:
            if rango.tiene_disponibles():
                numero = rango.obtener_siguiente_numero()
            else:
                print("Rango agotado!")
        """
        return self.proximo_numero <= self.numero_final
    
    def obtener_siguiente_numero(self):
        """
        Obtiene el próximo número de cheque disponible y lo marca como usado.
        
        IMPORTANTE: Este método MODIFICA la BD (incrementa proximo_numero)
        
        FLUJO:
            1. Verificar que haya disponibles
            2. Guardar número actual
            3. Incrementar proximo_numero
            4. Guardar en BD
            5. Retornar número
        
        RETORNA:
            int: Número de cheque asignado
        
        EXCEPCIONES:
            ValueError: Si no hay más cheques disponibles
        
        EJEMPLO:
            rango = RangoCheque.obtener_por_id(1)
            numero = rango.obtener_siguiente_numero()
            print(f"Cheque asignado: {numero}")
        """
        # Verificar disponibilidad
        if not self.tiene_disponibles():
            raise ValueError(
                f"No hay más cheques disponibles en el rango {self.tipo} #{self.numero_orden}\n"
                f"Rango: {self.numero_inicial} al {self.numero_final}\n"
                f"Próximo hubiera sido: {self.proximo_numero}"
            )
        
        # Guardar número actual
        numero_asignado = self.proximo_numero
        
        # Incrementar para el próximo
        self.proximo_numero += 1
        
        # Guardar en BD
        self.actualizar()
        
        return numero_asignado
    
    def __str__(self):
        """
        Representación legible del rango.
        
        EJEMPLO:
            rango = RangoCheque.obtener_por_id(1)
            print(rango)
            # Salida: "Común #1: 10000-10024 (25 cheques, 20 disponibles)"
        """
        disponibles = self.numeros_disponibles()
        return (f"{self.tipo} #{self.numero_orden}: "
                f"{self.numero_inicial}-{self.numero_final} "
                f"({self.cantidad_total} cheques, {disponibles} disponibles)")
    
    def __repr__(self):
        """Representación técnica"""
        return (f"RangoCheque(id={self.id}, tipo='{self.tipo}', "
                f"orden={self.numero_orden}, "
                f"rango={self.numero_inicial}-{self.numero_final})")


# ============================================================================
# TESTING
# ============================================================================

if __name__ == "__main__":
    """
    Bloque de testing para probar la clase.
    
    Ejecutar: python models/rango_cheque.py
    """
    print("=== TESTING RANGO CHEQUE ===\n")
    
    try:
        # Test 1: Crear rango
        print("1. Creando rango Común #1 (10000-10024)...")
        rango = RangoCheque.crear("Común", 1, 10000, 10024)
        print(f"   ✓ Creado: {rango}")
        print(f"   Porcentaje usado: {rango.porcentaje_usado():.1f}%\n")
        
        # Test 2: Obtener siguiente número
        print("2. Obteniendo primeros 3 números...")
        for i in range(3):
            numero = rango.obtener_siguiente_numero()
            print(f"   Cheque #{i+1}: {numero}")
        print(f"   Porcentaje usado: {rango.porcentaje_usado():.1f}%\n")
        
        # Test 3: Listar todos
        print("3. Listando todos los rangos...")
        rangos = RangoCheque.obtener_todos()
        for r in rangos:
            print(f"   - {r}")
        
        print("\n=== TESTS COMPLETADOS ===")
        
    except Exception as e:
        print(f"\n❌ Error en test: {e}")
        import traceback
        traceback.print_exc()