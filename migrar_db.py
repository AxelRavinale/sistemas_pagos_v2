"""
============================================================================
MIGRACIÓN DE BASE DE DATOS
============================================================================
Este script actualiza la base de datos existente para soportar el nuevo
flujo donde numero_cheque es NULL hasta que se descarga la planilla.

¿POR QUÉ necesitamos esto?
SQLite no permite cambiar el tipo de una columna directamente con ALTER TABLE.
La forma correcta es:
  1. Crear una tabla nueva con la estructura actualizada
  2. Copiar los datos de la tabla vieja
  3. Eliminar la tabla vieja
  4. Renombrar la nueva

CUÁNDO ejecutar:
  Solo una vez, si ya tenías datos en la base de datos anterior.
  Si la base de datos es nueva, el schema.sql ya tiene la estructura correcta.
============================================================================
"""

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / 'database' / 'pagos_banco.db'


def migrar():
    """Ejecuta la migración"""

    if not DB_PATH.exists():
        print("No existe base de datos — no hay nada que migrar.")
        print("La próxima vez que ejecutes main.py se crea con el nuevo schema.")
        return

    print(f"Migrando: {DB_PATH}")
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    try:
        # Verificar si ya fue migrada
        cursor.execute("PRAGMA table_info(cheques_emitidos)")
        columnas = {row[1]: row[3] for row in cursor.fetchall()}  # nombre: notnull

        if columnas.get('numero_cheque', 0) == 0:
            print("✅ La base de datos ya está actualizada (numero_cheque permite NULL)")
            return

        print("Iniciando migración de tabla cheques_emitidos...")

        # Dentro de una transacción para que sea "todo o nada"
        conn.execute("BEGIN TRANSACTION")

        # 1. Crear tabla nueva con la estructura actualizada
        conn.execute("""
            CREATE TABLE IF NOT EXISTS cheques_emitidos_nueva (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                numero_cheque INTEGER,
                tipo TEXT NOT NULL,
                estado TEXT DEFAULT 'emitido_pendiente',
                referencia_id INTEGER,
                planilla_id INTEGER,
                beneficiario_nombre TEXT NOT NULL,
                beneficiario_cuit TEXT NOT NULL,
                concepto TEXT,
                importe DECIMAL(12,2),
                fecha_emision DATE,
                fecha_pago DATE,
                rango_id INTEGER,
                fecha_creacion DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (referencia_id) REFERENCES referencias(id),
                FOREIGN KEY (planilla_id) REFERENCES planillas(id),
                FOREIGN KEY (rango_id) REFERENCES rangos_cheques(id)
            )
        """)

        # 2. Copiar datos existentes
        # Los estados viejos ('emitido', 'entregado', 'cobrado', 'anulado')
        # se mapean a los nuevos nombres
        conn.execute("""
            INSERT INTO cheques_emitidos_nueva
            SELECT
                id, numero_cheque, tipo,
                CASE estado
                    WHEN 'emitido' THEN 'emitido_pendiente'
                    WHEN 'entregado' THEN 'emitido_correcto'
                    WHEN 'cobrado' THEN 'cargado_sistema'
                    ELSE estado
                END,
                referencia_id, planilla_id,
                beneficiario_nombre, beneficiario_cuit, concepto,
                importe, fecha_emision, fecha_pago, rango_id, fecha_creacion
            FROM cheques_emitidos
        """)

        # 3. Contar para verificar
        cursor.execute("SELECT COUNT(*) FROM cheques_emitidos")
        antes = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM cheques_emitidos_nueva")
        despues = cursor.fetchone()[0]

        if antes != despues:
            conn.rollback()
            print(f"❌ Error: se copiaron {despues} de {antes} filas — rollback")
            return

        # 4. Reemplazar tabla
        conn.execute("DROP TABLE cheques_emitidos")
        conn.execute("ALTER TABLE cheques_emitidos_nueva RENAME TO cheques_emitidos")

        # 5. Recrear índices
        conn.execute("CREATE INDEX IF NOT EXISTS idx_cheques_numero ON cheques_emitidos(numero_cheque)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_cheques_estado ON cheques_emitidos(estado)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_cheques_planilla ON cheques_emitidos(planilla_id)")

        conn.commit()
        print(f"✅ Migración exitosa: {antes} cheques migrados")
        print("   Estados actualizados: emitido→emitido_pendiente, entregado→emitido_correcto, cobrado→cargado_sistema")

    except Exception as e:
        conn.rollback()
        print(f"❌ Error durante migración: {e}")
        import traceback
        traceback.print_exc()
    finally:
        conn.close()


if __name__ == "__main__":
    migrar()
