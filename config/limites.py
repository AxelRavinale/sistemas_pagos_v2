"""
============================================================================
CONFIG - LÍMITES
============================================================================
Límites de importes y otras validaciones.
============================================================================
"""

# ============================================================================
# LÍMITES DE IMPORTES
# ============================================================================

class Limites:
    """Límites de importes para cheques y transferencias"""
    
    # Cheques
    CHEQUE_MIN = 100.00          # Mínimo $100
    CHEQUE_MAX = 10000000.00     # Máximo $10.000.000
    CHEQUE_ADVERTENCIA = 1000000.00  # Advertir si supera $1.000.000
    
    # Transferencias
    TRANSFERENCIA_MIN = 1.00     # Mínimo $1
    TRANSFERENCIA_MAX = 50000000.00  # Máximo $50.000.000
    TRANSFERENCIA_ADVERTENCIA = 5000000.00  # Advertir si supera $5.000.000


def validar_importe(importe, tipo="cheque"):
    """
    Valida que un importe esté dentro de los límites.
    
    PARÁMETROS:
        importe (float): Importe a validar
        tipo (str): "cheque" o "transferencia"
    
    RETORNA:
        dict: {
            'valido': bool,
            'mensaje': str,
            'nivel': str  # 'ok', 'advertencia', 'error'
        }
    """
    if tipo == "cheque":
        minimo = Limites.CHEQUE_MIN
        maximo = Limites.CHEQUE_MAX
        advertencia = Limites.CHEQUE_ADVERTENCIA
    else:
        minimo = Limites.TRANSFERENCIA_MIN
        maximo = Limites.TRANSFERENCIA_MAX
        advertencia = Limites.TRANSFERENCIA_ADVERTENCIA
    
    # Validar mínimo
    if importe < minimo:
        from utils.formatos import formatear_importe
        return {
            'valido': False,
            'mensaje': f'El importe mínimo es ${formatear_importe(minimo)}',
            'nivel': 'error'
        }
    
    # Validar máximo
    if importe > maximo:
        from utils.formatos import formatear_importe
        return {
            'valido': False,
            'mensaje': f'El importe máximo es ${formatear_importe(maximo)}',
            'nivel': 'error'
        }
    
    # Advertencia si es muy alto
    if importe >= advertencia:
        from utils.formatos import formatear_importe
        return {
            'valido': True,
            'mensaje': f'⚠️ El importe es muy alto: ${formatear_importe(importe)}\n\n'
                      '¿Confirmás que es correcto?',
            'nivel': 'advertencia'
        }
    
    return {
        'valido': True,
        'mensaje': 'Importe válido',
        'nivel': 'ok'
    }


# ============================================================================
# TESTING
# ============================================================================

if __name__ == "__main__":
    print("=== TESTING LÍMITES ===\n")
    
    print("Validar $50:")
    resultado = validar_importe(50, "cheque")
    print(f"  Válido: {resultado['valido']}")
    print(f"  Mensaje: {resultado['mensaje']}")
    print()
    
    print("Validar $50.000:")
    resultado = validar_importe(50000, "cheque")
    print(f"  Válido: {resultado['valido']}")
    print(f"  Mensaje: {resultado['mensaje']}")
    print()
    
    print("Validar $2.000.000:")
    resultado = validar_importe(2000000, "cheque")
    print(f"  Válido: {resultado['valido']}")
    print(f"  Nivel: {resultado['nivel']}")
    print(f"  Mensaje: {resultado['mensaje']}")