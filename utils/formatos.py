"""
============================================================================
UTILS - FORMATOS
============================================================================
Funciones para formatear números y texto.
============================================================================
"""

def formatear_importe(numero):
    """
    Formatea un número con separadores de miles y decimales.
    
    EJEMPLOS:
        50000.00 → "50.000,00"
        1234567.89 → "1.234.567,89"
        100 → "100,00"
    
    PARÁMETROS:
        numero (float o int): Número a formatear
    
    RETORNA:
        str: Número formateado
    """
    try:
        # Convertir a float si es necesario
        num = float(numero)
        
        # Formatear con separador de miles y 2 decimales
        # Primero en formato estándar: 1,234,567.89
        formateado = f"{num:,.2f}"
        
        # Reemplazar , por punto y . por coma (formato argentino)
        # 1,234,567.89 → 1.234.567,89
        formateado = formateado.replace(',', 'TEMP')
        formateado = formateado.replace('.', ',')
        formateado = formateado.replace('TEMP', '.')
        
        return formateado
    
    except (ValueError, TypeError):
        return "0,00"


def parsear_importe(texto):
    """
    Convierte texto formateado a número.
    
    EJEMPLOS:
        "50.000,00" → 50000.00
        "1.234.567,89" → 1234567.89
        "50000" → 50000.00
    
    PARÁMETROS:
        texto (str): Texto a convertir
    
    RETORNA:
        float: Número parseado
    
    RAISES:
        ValueError: Si el texto no es un número válido
    """
    try:
        # Eliminar espacios
        texto = texto.strip()
        
        # Reemplazar formato argentino por estándar
        # 1.234.567,89 → 1234567.89
        texto = texto.replace('.', '')  # Quitar separadores de miles
        texto = texto.replace(',', '.')  # Reemplazar coma decimal por punto
        
        return float(texto)
    
    except (ValueError, AttributeError):
        raise ValueError(f"'{texto}' no es un número válido")


# ============================================================================
# TESTING
# ============================================================================

if __name__ == "__main__":
    print("=== TESTING FORMATOS ===\n")
    
    # Test formatear
    print("Formatear:")
    print(f"  50000.00 → {formatear_importe(50000.00)}")
    print(f"  1234567.89 → {formatear_importe(1234567.89)}")
    print(f"  100 → {formatear_importe(100)}")
    print()
    
    # Test parsear
    print("Parsear:")
    print(f"  '50.000,00' → {parsear_importe('50.000,00')}")
    print(f"  '1.234.567,89' → {parsear_importe('1.234.567,89')}")
    print(f"  '50000' → {parsear_importe('50000')}")