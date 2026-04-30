"""
============================================================================
UTILS - VALIDACIONES DE RANGOS
============================================================================
Funciones para validar disponibilidad de rangos de cheques.
============================================================================
"""

from models.rango_cheque import RangoCheque
from models.cheque import Cheque


def obtener_disponibilidad_rango(rango_id):
    """
    Obtiene información sobre disponibilidad de un rango.
    
    RETORNA:
        dict: {
            'disponibles': int,
            'usados': int,
            'total': int,
            'porcentaje_usado': float,
            'alerta': str  # 'ninguna', 'advertencia', 'critico', 'agotado'
        }
    """
    # Obtener rango
    rango = RangoCheque.obtener_por_id(rango_id)
    if not rango:
        return None
    
    # Obtener cheques del rango
    cheques = Cheque.obtener_todos()
    cheques_rango = [c for c in cheques if c.rango_id == rango_id]
    
    # Calcular
    total = rango.numero_fin - rango.numero_inicio + 1
    usados = len(cheques_rango)
    disponibles = total - usados
    porcentaje_usado = (usados / total * 100) if total > 0 else 0
    
    # Determinar nivel de alerta
    if disponibles == 0:
        alerta = 'agotado'
    elif porcentaje_usado >= 90:
        alerta = 'critico'
    elif porcentaje_usado >= 75:
        alerta = 'advertencia'
    else:
        alerta = 'ninguna'
    
    return {
        'disponibles': disponibles,
        'usados': usados,
        'total': total,
        'porcentaje_usado': porcentaje_usado,
        'alerta': alerta,
        'rango': rango
    }


def validar_disponibilidad_tipo(tipo):
    """
    Valida si hay rangos disponibles para un tipo de cheque.
    
    PARÁMETROS:
        tipo (str): "Común" o "Diferido"
    
    RETORNA:
        dict: {
            'disponible': bool,
            'mensaje': str,
            'nivel': str  # 'ok', 'advertencia', 'error'
        }
    """
    # Obtener rangos del tipo
    rangos = RangoCheque.obtener_todos()
    rangos_tipo = [r for r in rangos if r.tipo == tipo]
    
    if not rangos_tipo:
        return {
            'disponible': False,
            'mensaje': f'No hay rangos de cheques {tipo} configurados.\n\n'
                      'Andá a la pestaña "Rangos" para crear uno.',
            'nivel': 'error'
        }
    
    # Verificar si hay al menos uno con disponibilidad
    tiene_disponibles = False
    total_disponibles = 0
    rangos_criticos = []
    
    for rango in rangos_tipo:
        info = obtener_disponibilidad_rango(rango.id)
        if info:
            total_disponibles += info['disponibles']
            if info['disponibles'] > 0:
                tiene_disponibles = True
            if info['alerta'] in ['critico', 'advertencia']:
                rangos_criticos.append((rango, info))
    
    if not tiene_disponibles:
        return {
            'disponible': False,
            'mensaje': f'¡Todos los rangos de cheques {tipo} están agotados!\n\n'
                      'Necesitás crear un nuevo rango en la pestaña "Rangos".',
            'nivel': 'error'
        }
    
    # Advertencia si hay pocos disponibles
    if total_disponibles <= 10:
        msg = f'⚠️ Quedan solo {total_disponibles} cheques {tipo} disponibles.\n\n'
        if rangos_criticos:
            msg += 'Rangos con poca disponibilidad:\n'
            for rango, info in rangos_criticos:
                msg += f'  • Rango {rango.numero_inicio}-{rango.numero_fin}: {info["disponibles"]} disponibles\n'
        msg += '\nConsiderá crear un nuevo rango pronto.'
        
        return {
            'disponible': True,
            'mensaje': msg,
            'nivel': 'advertencia'
        }
    
    return {
        'disponible': True,
        'mensaje': f'{total_disponibles} cheques {tipo} disponibles',
        'nivel': 'ok'
    }


def obtener_siguiente_numero(tipo):
    """
    Obtiene el siguiente número de cheque disponible para un tipo.
    
    PARÁMETROS:
        tipo (str): "Común" o "Diferido"
    
    RETORNA:
        dict: {
            'numero': int o None,
            'rango_id': int o None,
            'mensaje': str
        }
    """
    # Obtener rangos del tipo
    rangos = RangoCheque.obtener_todos()
    rangos_tipo = [r for r in rangos if r.tipo == tipo]
    
    if not rangos_tipo:
        return {
            'numero': None,
            'rango_id': None,
            'mensaje': f'No hay rangos {tipo} configurados'
        }
    
    # Buscar en cada rango
    for rango in rangos_tipo:
        info = obtener_disponibilidad_rango(rango.id)
        if info and info['disponibles'] > 0:
            # Obtener números usados de este rango
            cheques = Cheque.obtener_todos()
            numeros_usados = set(c.numero_cheque for c in cheques if c.rango_id == rango.id)
            
            # Buscar primer número disponible
            for num in range(rango.numero_inicio, rango.numero_fin + 1):
                if num not in numeros_usados:
                    return {
                        'numero': num,
                        'rango_id': rango.id,
                        'mensaje': f'Número {num} asignado del rango {rango.numero_inicio}-{rango.numero_fin}'
                    }
    
    return {
        'numero': None,
        'rango_id': None,
        'mensaje': 'Todos los rangos están agotados'
    }


# ============================================================================
# TESTING
# ============================================================================

if __name__ == "__main__":
    print("=== TESTING VALIDACIONES RANGO ===\n")
    
    # Nota: Requiere datos en BD
    print("Validar disponibilidad Común:")
    resultado = validar_disponibilidad_tipo("Común")
    print(f"  Disponible: {resultado['disponible']}")
    print(f"  Nivel: {resultado['nivel']}")
    print(f"  Mensaje: {resultado['mensaje']}")