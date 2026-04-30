"""
============================================================================
MODEL - CHEQUE
============================================================================
Gestiona cheques emitidos.

FLUJO DE VIDA CORRECTO:
1. Usuario emite → estado 'emitido_pendiente', SIN número (número = None)
2. Usuario genera planilla → se asignan números correlativos del rango
3. Planilla descargada → estado 'emitido_correcto', número grabado
4. Usuario lo confirma en el sistema → estado 'cargado_sistema'

Si un cheque falla ANTES de descargar:
  → estado 'sin_usar' (no consume número porque nunca tuvo)

Si un cheque falla DESPUÉS de descargar:
  → El usuario puede marcarlo manualmente como 'sin_usar'
  → El número ya fue consumido del rango pero se puede ingresar manualmente

¿POR QUÉ numero=None hasta descargar?
  Garantiza correlatividad perfecta: al descargar una planilla, todos
  sus cheques reciben números consecutivos sin saltos entre planillas.
============================================================================
"""

from config.database import DatabaseConfig
from models.rango_cheque import RangoCheque
from utils.validators import validar_cuit
from datetime import datetime, date


class Cheque:
    """Representa un cheque emitido."""

    def __init__(self, id=None, tipo=None, numero_cheque=None, importe=None,
                 fecha_emision=None, fecha_pago=None, beneficiario_nombre=None,
                 beneficiario_cuit=None, concepto=None, estado='emitido_pendiente',
                 rango_id=None, referencia_id=None, planilla_id=None,
                 fecha_creacion=None):
        self.id = id
        self.tipo = tipo
        self.numero_cheque = numero_cheque
        self.importe = importe
        self.fecha_emision = fecha_emision
        self.fecha_pago = fecha_pago
        self.beneficiario_nombre = beneficiario_nombre
        self.beneficiario_cuit = beneficiario_cuit
        self.concepto = concepto
        self.estado = estado
        self.rango_id = rango_id
        self.referencia_id = referencia_id
        self.planilla_id = planilla_id
        self.fecha_creacion = fecha_creacion

    @classmethod
    def crear(cls, tipo, importe, fecha_emision, beneficiario_nombre,
              beneficiario_cuit, concepto='', fecha_pago=None, referencia_id=None):
        """
        Crea un cheque SIN asignarle número todavía.

        ¿POR QUÉ sin número?
        El número se asigna recién cuando se DESCARGA la planilla Excel.
        Esto garantiza correlatividad perfecta: los números van seguidos
        dentro de cada planilla, sin saltos entre planillas distintas.

        FLUJO CORRECTO:
        1. Usuario emite cheque → se guarda con estado 'emitido_pendiente', sin número
        2. Usuario genera planilla → se asignan los números del rango EN ORDEN
        3. Planilla se descarga → los números quedan grabados definitivamente
        """
        tipo = tipo.strip().capitalize()
        if tipo not in ["Común", "Diferido"]:
            raise ValueError("Tipo debe ser 'Común' o 'Diferido'")

        if importe <= 0:
            raise ValueError("El importe debe ser mayor a 0")

        valido, mensaje = validar_cuit(beneficiario_cuit)
        if not valido:
            raise ValueError(f"CUIT inválido: {mensaje}")

        # Verificar que existe rango (sin consumir número aún)
        rangos = RangoCheque.obtener_todos(tipo=tipo, solo_activos=True)

        if not rangos:
            raise ValueError(
                f"No hay rangos activos de tipo {tipo}\n"
                "Por favor, cree un rango primero en la pestaña Rangos."
            )

        hay_disponibles = any(r.tiene_disponibles() for r in rangos)
        if not hay_disponibles:
            raise ValueError(
                f"No hay números disponibles en los rangos de tipo {tipo}\n"
                "Por favor, cree un nuevo rango."
            )

        # Insertar en BD sin número (numero_cheque = NULL)
        query = """
            INSERT INTO cheques_emitidos
            (numero_cheque, tipo, estado, referencia_id, planilla_id,
             beneficiario_nombre, beneficiario_cuit, concepto,
             importe, fecha_emision, fecha_pago, rango_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """

        try:
            id_nuevo = DatabaseConfig.ejecutar_query(
                query,
                params=(None, tipo, 'emitido_pendiente', referencia_id, None,
                       beneficiario_nombre, beneficiario_cuit, concepto,
                       importe, fecha_emision, fecha_pago, None)
            )

            return cls(
                id=id_nuevo,
                tipo=tipo,
                numero_cheque=None,
                importe=importe,
                fecha_emision=fecha_emision,
                fecha_pago=fecha_pago,
                beneficiario_nombre=beneficiario_nombre,
                beneficiario_cuit=beneficiario_cuit,
                concepto=concepto,
                estado='emitido_pendiente',
                rango_id=None,
                referencia_id=referencia_id
            )

        except Exception as e:
            raise Exception(f"Error al crear cheque: {e}")

    @classmethod
    def asignar_numeros_para_planilla(cls, cheques):
        """
        Asigna números correlativos del rango a una lista de cheques.

        Se llama UNA VEZ cuando el usuario descarga la planilla Excel.
        Garantiza correlatividad: números consecutivos sin saltos.

        PARÁMETROS:
            cheques (list): Lista de Cheque con numero_cheque=None

        RETORNA:
            list: Los mismos cheques, ahora con numero_cheque asignado

        CONCEPTO - Verificar antes de asignar:
        Primero verificamos que haya suficientes números disponibles.
        Si algo falla, no dejamos cheques "a medias" con números asignados.
        """
        if not cheques:
            return cheques

        # Separar por tipo
        por_tipo = {}
        for cheque in cheques:
            if cheque.tipo not in por_tipo:
                por_tipo[cheque.tipo] = []
            por_tipo[cheque.tipo].append(cheque)

        # Verificar disponibilidad ANTES de asignar
        for tipo, lista in por_tipo.items():
            rangos = RangoCheque.obtener_todos(tipo=tipo, solo_activos=True)
            total_disponible = sum(
                r.numero_final - r.proximo_numero + 1
                for r in rangos if r.tiene_disponibles()
            )
            if total_disponible < len(lista):
                raise ValueError(
                    f"No hay suficientes números en los rangos de {tipo}.\n"
                    f"Necesarios: {len(lista)} | Disponibles: {total_disponible}\n"
                    "Agregue más rangos antes de generar la planilla."
                )

        # Asignar números
        for tipo, lista in por_tipo.items():
            rangos = RangoCheque.obtener_todos(tipo=tipo, solo_activos=True)
            rango_idx = 0

            for cheque in lista:
                # Avanzar hasta el primer rango con disponibilidad
                while rango_idx < len(rangos) and not rangos[rango_idx].tiene_disponibles():
                    rango_idx += 1

                if rango_idx >= len(rangos):
                    raise ValueError(f"Se agotaron los rangos de {tipo} durante la asignación")

                rango = rangos[rango_idx]
                numero = rango.obtener_siguiente_numero()

                # Actualizar en BD
                DatabaseConfig.ejecutar_query(
                    "UPDATE cheques_emitidos SET numero_cheque = ?, rango_id = ?, "
                    "estado = 'emitido_correcto' WHERE id = ?",
                    params=(numero, rango.id, cheque.id)
                )
                cheque.numero_cheque = numero
                cheque.rango_id = rango.id
                cheque.estado = 'emitido_correcto'

        return cheques

    @classmethod
    def marcar_sin_usar(cls, cheque_id, numero_manual=None):
        """
        Marca un cheque como 'sin_usar' para que no aparezca en planillas.

        El numero_manual es SOLO informativo — si el cheque ya tenía número
        asignado (fue descargado) se puede registrar cuál fue para control.
        NO afecta la correlatividad del rango porque el rango ya avanzó.

        PARÁMETROS:
            cheque_id (int): ID del cheque
            numero_manual (int, opcional): Número a registrar (solo informativo)
        """
        cheque = cls.obtener_por_id(cheque_id)
        if not cheque:
            raise ValueError(f"No existe el cheque con ID {cheque_id}")

        if cheque.estado == 'sin_usar':
            raise ValueError("El cheque ya está marcado como sin usar")

        if numero_manual is not None:
            DatabaseConfig.ejecutar_query(
                "UPDATE cheques_emitidos SET estado = 'sin_usar', numero_cheque = ? WHERE id = ?",
                params=(numero_manual, cheque_id)
            )
        else:
            DatabaseConfig.ejecutar_query(
                "UPDATE cheques_emitidos SET estado = 'sin_usar' WHERE id = ?",
                params=(cheque_id,)
            )

    @classmethod
    def obtener_por_id(cls, id):
        """Busca cheque por ID"""
        query = "SELECT * FROM cheques_emitidos WHERE id = ?"
        fila = DatabaseConfig.ejecutar_query(query, params=(id,), fetch_one=True)

        if fila:
            return cls(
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
                rango_id=fila['rango_id'],
                referencia_id=fila['referencia_id'],
                planilla_id=fila['planilla_id'],
                fecha_creacion=fila['fecha_creacion']
            )
        return None

    @classmethod
    def obtener_todos(cls, tipo=None, estado=None, referencia_id=None):
        """
        Obtiene cheques con filtros opcionales.

        EJEMPLO:
            # Cheques pendientes (sin número aún)
            pendientes = Cheque.obtener_todos(estado='emitido_pendiente')

            # Cheques de una referencia específica
            de_ref = Cheque.obtener_todos(referencia_id=5)
        """
        query = "SELECT * FROM cheques_emitidos WHERE 1=1"
        params = []

        if tipo:
            query += " AND tipo = ?"
            params.append(tipo)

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
            tipo=fila['tipo'],
            numero_cheque=fila['numero_cheque'],
            importe=fila['importe'],
            fecha_emision=fila['fecha_emision'],
            fecha_pago=fila['fecha_pago'],
            beneficiario_nombre=fila['beneficiario_nombre'],
            beneficiario_cuit=fila['beneficiario_cuit'],
            concepto=fila['concepto'],
            estado=fila['estado'],
            rango_id=fila['rango_id'],
            referencia_id=fila['referencia_id'],
            planilla_id=fila['planilla_id'],
            fecha_creacion=fila['fecha_creacion']
        ) for fila in filas]

    def actualizar(self):
        """Guarda cambios en BD"""
        if not self.id:
            raise ValueError("No se puede actualizar sin ID")

        query = """
            UPDATE cheques_emitidos
            SET tipo = ?, numero_cheque = ?, importe = ?, fecha_emision = ?,
                fecha_pago = ?, beneficiario_nombre = ?, beneficiario_cuit = ?,
                concepto = ?, estado = ?, rango_id = ?, referencia_id = ?
            WHERE id = ?
        """

        DatabaseConfig.ejecutar_query(
            query,
            params=(self.tipo, self.numero_cheque, self.importe,
                   self.fecha_emision, self.fecha_pago, self.beneficiario_nombre,
                   self.beneficiario_cuit, self.concepto, self.estado,
                   self.rango_id, self.referencia_id, self.id)
        )

    def marcar_emitido_correcto(self):
        """Marca cheque como emitido correctamente (tras descarga)"""
        self.estado = 'emitido_correcto'
        self.actualizar()

    def marcar_cargado_sistema(self):
        """Marca cheque como cargado en el sistema bancario"""
        self.estado = 'cargado_sistema'
        self.actualizar()

    def anular(self):
        """Anula el cheque"""
        self.estado = 'anulado'
        self.actualizar()

    # Aliases para compatibilidad con código existente
    def entregar(self):
        self.estado = 'emitido_correcto'
        self.actualizar()

    def cobrar(self):
        self.estado = 'cargado_sistema'
        self.actualizar()

    def __str__(self):
        num = f"#{self.numero_cheque}" if self.numero_cheque else "(sin número)"
        return f"Cheque {self.tipo} {num} - ${self.importe:,.2f} - {self.estado}"

    def __repr__(self):
        return f"Cheque(id={self.id}, num={self.numero_cheque}, estado='{self.estado}')"
