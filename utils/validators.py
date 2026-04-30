"""
============================================================================
VALIDATORS - VALIDADORES CON DETECCIÓN DE BANCO
============================================================================
VERSIÓN EDUCATIVA

En este archivo aprenderás:
1. Diccionarios en Python
2. Slicing de strings
3. Algoritmos de validación (dígito verificador)
4. Manejo de casos especiales
============================================================================
"""

# ============================================================================
# DICCIONARIO DE BANCOS POR CÓDIGO CBU
# ============================================================================

BANCOS_ARGENTINA = {
    # CONCEPTOS:
    # - Las claves son strings de 3 dígitos (código del banco)
    # - Los valores son nombres de bancos
    # - Este diccionario mapea código → nombre
    
    # Bancos principales
    '007': 'Banco Galicia',
    '011': 'Banco Nación',
    '014': 'Banco Provincia Buenos Aires',
    '015': 'ICBC',
    '016': 'Citibank',
    '017': 'Banco Macro',
    '020': 'Banco Santander Río',
    '027': 'Banco Supervielle',
    '029': 'Banco Ciudad de Buenos Aires',
    '034': 'Banco Patagonia',
    '044': 'Banco Hipotecario',
    '072': 'Banco Santander',
    '083': 'Banco Chubut',
    '086': 'Banco Santa Cruz',
    '093': 'Banco Neuquén',
    '094': 'Banco Corrientes',
    '097': 'Banco Tierra del Fuego',
    '150': 'HSBC Bank Argentina',
    '191': 'Banco Credicoop',
    '198': 'Banco BBVA Argentina',
    '259': 'Banco Itaú',
    '285': 'Banco Macro (Sucursal)',
    '299': 'Banco Comafi',
    '300': 'Banco Bisel',
    '301': 'Banco Piano',
    '305': 'Banco Coinag',
    '306': 'Banco Bica',
    '309': 'Banco Rioja',
    '310': 'Nuevo Banco Formosa',
    '311': 'Nuevo Banco San Luis',
    '315': 'Banco Salta',
    '319': 'CMF',
    '321': 'Banco Bersa',
    '330': 'Nuevo Banco del Chaco',
    '331': 'Nuevo Banco de Santa Fe',
    '336': 'Banco Bradesco Argentina',
    '338': 'Banco Masventas',
    '339': 'RCI Banque',
    '340': 'BICE',
    '386': 'Nuevo Banco de Entre Ríos',
    '389': 'Banco Provincia de Neuquén',
    
    # Bancos digitales
    '400': 'Brubank',
    '401': 'Bind',
    '406': 'Wilobank',
    '432': 'Banco Industrial y Comercial de Santiago del Estero',
}


def detectar_banco_por_cbu(cbu):
    """
    Detecta el banco a partir de un CBU.
    
    CÓMO FUNCIONA:
        1. El CBU tiene 22 dígitos
        2. Los primeros 3 dígitos identifican el banco
        3. Buscamos esos 3 dígitos en nuestro diccionario
    
    EJEMPLO DE USO:
        >>> detectar_banco_por_cbu("0170099520000003912345")
        ('Banco Macro', '017')
        
        >>> detectar_banco_por_cbu("0070099520000003912345")
        ('Banco Galicia', '007')
        
        >>> detectar_banco_por_cbu("9999999999999999999999")
        (None, '999')  # Banco desconocido
    
    PARÁMETROS:
        cbu (str): CBU de 22 dígitos
    
    RETORNA:
        tuple: (nombre_banco, codigo_banco)
               - nombre_banco: Nombre del banco o None si no se encuentra
               - codigo_banco: Los 3 primeros dígitos del CBU
    
    CONCEPTOS QUE APRENDERÁS:
        - Slicing: cbu[:3] toma los primeros 3 caracteres
        - .get(): Busca en diccionario sin error si no existe
    """
    # Validar que el CBU tenga al menos 3 caracteres
    if not cbu or len(cbu) < 3:
        return (None, '')
    
    # SLICING: Extraer los primeros 3 dígitos
    # cbu[:3] significa "desde el inicio hasta el índice 3 (exclusivo)"
    # Ejemplo: "0170099..." → "017"
    codigo_banco = cbu[:3]
    
    # BUSCAR EN DICCIONARIO
    # .get(key, default) retorna el valor si existe, o 'default' si no
    # Esto evita errores cuando el banco no está en nuestro diccionario
    nombre_banco = BANCOS_ARGENTINA.get(codigo_banco)
    
    # Retornar tupla: (nombre, código)
    return (nombre_banco, codigo_banco)


def formatear_nombre_banco(nombre_banco, codigo):
    """
    Formatea el nombre del banco para mostrar en UI.
    
    EJEMPLO:
        >>> formatear_nombre_banco("Banco Macro", "017")
        "Banco Macro (017)"
        
        >>> formatear_nombre_banco(None, "999")
        "Banco desconocido (999)"
    
    PARÁMETROS:
        nombre_banco (str or None): Nombre del banco
        codigo (str): Código del banco
    
    RETORNA:
        str: Nombre formateado
    """
    if nombre_banco:
        return f"{nombre_banco} ({codigo})"
    else:
        return f"Banco desconocido ({codigo})"


# ============================================================================
# VALIDADORES (ya existentes, sin cambios)
# ============================================================================

def validar_cuit(cuit):
    """
    Valida el formato y dígito verificador del CUIT.
    
    CUIT tiene 11 dígitos con formato: XX-XXXXXXXX-X
    
    PARÁMETROS:
        cuit (str): CUIT a validar (puede tener o no guiones)
    
    RETORNA:
        tuple: (es_valido, mensaje)
               - es_valido (bool): True si es válido
               - mensaje (str): Descripción del error (vacío si es válido)
    
    ALGORITMO DE VALIDACIÓN:
        1. Quitar guiones y espacios
        2. Verificar que tenga 11 dígitos
        3. Verificar que sean solo números
        4. Calcular dígito verificador
        5. Comparar con el último dígito
    """
    # Limpiar el CUIT
    cuit_limpio = cuit.replace('-', '').replace(' ', '').strip()
    
    # Validar longitud
    if len(cuit_limpio) != 11:
        return (False, "El CUIT debe tener 11 dígitos")
    
    # Validar que sean solo números
    if not cuit_limpio.isdigit():
        return (False, "El CUIT debe contener solo números")
    
    # Calcular dígito verificador
    # Coeficientes para el cálculo
    coeficientes = [5, 4, 3, 2, 7, 6, 5, 4, 3, 2]
    
    # Tomar los primeros 10 dígitos
    base = cuit_limpio[:10]
    
    # Calcular suma ponderada
    suma = sum(int(base[i]) * coeficientes[i] for i in range(10))
    
    # Calcular resto
    resto = suma % 11
    
    # Calcular dígito verificador esperado
    digito_verificador = 11 - resto
    
    # Casos especiales
    if digito_verificador == 11:
        digito_verificador = 0
    elif digito_verificador == 10:
        digito_verificador = 9
    
    # Comparar con el último dígito del CUIT
    if int(cuit_limpio[10]) != digito_verificador:
        return (False, "Dígito verificador inválido")
    
    return (True, "")


def validar_cbu(cbu):
    """
    Valida el formato y dígitos verificadores del CBU.
    
    CBU tiene 22 dígitos con 2 dígitos verificadores.
    
    ESTRUCTURA CBU:
        BBBS SSSV CCCCCCCCCCCCCC V
        ↓    ↓  ↓       ↓        ↓
        |    |  |       |        Dígito verificador 2
        |    |  |       Número de cuenta (14 dígitos)
        |    |  Dígito verificador 1
        |    Sucursal (4 dígitos)
        Banco (3 dígitos)
    
    PARÁMETROS:
        cbu (str): CBU a validar
    
    RETORNA:
        tuple: (es_valido, mensaje)
    """
    # Limpiar el CBU
    cbu_limpio = cbu.replace(' ', '').replace('-', '').strip()
    
    # Validar longitud
    if len(cbu_limpio) != 22:
        return (False, "El CBU debe tener 22 dígitos")
    
    # Validar que sean solo números
    if not cbu_limpio.isdigit():
        return (False, "El CBU debe contener solo números")
    
    # Validar primer bloque (primeros 8 dígitos)
    bloque1 = cbu_limpio[:8]
    suma1 = (int(bloque1[0]) * 7 + int(bloque1[1]) * 1 + int(bloque1[2]) * 3 +
             int(bloque1[3]) * 9 + int(bloque1[4]) * 7 + int(bloque1[5]) * 1 +
             int(bloque1[6]) * 3)
    
    verificador1 = (10 - (suma1 % 10)) % 10
    
    if int(cbu_limpio[7]) != verificador1:
        return (False, "Dígito verificador del bloque 1 inválido")
    
    # Validar segundo bloque (últimos 14 dígitos)
    bloque2 = cbu_limpio[8:22]
    suma2 = (int(bloque2[0]) * 3 + int(bloque2[1]) * 9 + int(bloque2[2]) * 7 +
             int(bloque2[3]) * 1 + int(bloque2[4]) * 3 + int(bloque2[5]) * 9 +
             int(bloque2[6]) * 7 + int(bloque2[7]) * 1 + int(bloque2[8]) * 3 +
             int(bloque2[9]) * 9 + int(bloque2[10]) * 7 + int(bloque2[11]) * 1 +
             int(bloque2[12]) * 3)
    
    verificador2 = (10 - (suma2 % 10)) % 10
    
    if int(cbu_limpio[21]) != verificador2:
        return (False, "Dígito verificador del bloque 2 inválido")
    
    return (True, "")


def validar_referencia(referencia):
    """
    Valida el formato de una referencia de planilla.
    
    FORMATO: XXXXX9999999 (5 letras + 7 números)
    
    PARÁMETROS:
        referencia (str): Referencia a validar
    
    RETORNA:
        tuple: (es_valido, mensaje)
    """
    referencia_limpia = referencia.strip().upper()
    
    # Validar longitud
    if len(referencia_limpia) != 12:
        return (False, "La referencia debe tener 12 caracteres (5 letras + 7 números)")
    
    # Validar que los primeros 5 sean letras
    prefijo = referencia_limpia[:5]
    if not prefijo.isalpha():
        return (False, "Los primeros 5 caracteres deben ser letras")
    
    # Validar que los últimos 7 sean números
    numero = referencia_limpia[5:]
    if not numero.isdigit():
        return (False, "Los últimos 7 caracteres deben ser números")
    
    return (True, "")


def formatear_cuit(cuit):
    """
    Formatea un CUIT con guiones: XX-XXXXXXXX-X
    
    EJEMPLO:
        >>> formatear_cuit("20123456789")
        "20-12345678-9"
    
    PARÁMETROS:
        cuit (str): CUIT sin formato
    
    RETORNA:
        str: CUIT formateado
    """
    cuit_limpio = cuit.replace('-', '').replace(' ', '').strip()
    
    if len(cuit_limpio) != 11:
        return cuit  # Retornar sin cambios si no es válido
    
    # SLICING para formatear:
    # cuit[:2] = primeros 2 dígitos
    # cuit[2:10] = siguientes 8 dígitos
    # cuit[10] = último dígito
    return f"{cuit_limpio[:2]}-{cuit_limpio[2:10]}-{cuit_limpio[10]}"


def formatear_cbu(cbu):
    """
    Formatea un CBU con espacios: XXXX XXXX X XXXXXXXXXXXXXX X
    
    EJEMPLO:
        >>> formatear_cbu("0170099520000003912345")
        "0170 0995 2 0000003912345 6"
    
    PARÁMETROS:
        cbu (str): CBU sin formato
    
    RETORNA:
        str: CBU formateado
    """
    cbu_limpio = cbu.replace(' ', '').replace('-', '').strip()
    
    if len(cbu_limpio) != 22:
        return cbu  # Retornar sin cambios si no es válido
    
    # Formatear en bloques para mejor legibilidad
    return (f"{cbu_limpio[:4]} "      # Banco (3) + primera parte sucursal
            f"{cbu_limpio[4:7]} "      # Resto sucursal
            f"{cbu_limpio[7]} "        # Dígito verificador 1
            f"{cbu_limpio[8:21]} "     # Cuenta
            f"{cbu_limpio[21]}")       # Dígito verificador 2


# ============================================================================
# TESTING
# ============================================================================

if __name__ == "__main__":
    """
    Bloque de testing para probar las funciones.
    
    Ejecutá: python utils/validators.py
    """
    print("=== TESTING DETECCIÓN DE BANCO ===\n")
    
    # Test 1: Banco Macro
    cbu_macro = "0170099520000003912345"
    nombre, codigo = detectar_banco_por_cbu(cbu_macro)
    print(f"CBU: {cbu_macro}")
    print(f"Banco: {formatear_nombre_banco(nombre, codigo)}\n")
    
    # Test 2: Banco Galicia
    cbu_galicia = "0070099520000003912345"
    nombre, codigo = detectar_banco_por_cbu(cbu_galicia)
    print(f"CBU: {cbu_galicia}")
    print(f"Banco: {formatear_nombre_banco(nombre, codigo)}\n")
    
    # Test 3: Banco desconocido
    cbu_desconocido = "9990099520000003912345"
    nombre, codigo = detectar_banco_por_cbu(cbu_desconocido)
    print(f"CBU: {cbu_desconocido}")
    print(f"Banco: {formatear_nombre_banco(nombre, codigo)}\n")
    
    print("=== TESTING VALIDACIONES ===\n")
    
    # Test CUIT
    cuit_valido = "20-12345678-9"
    valido, mensaje = validar_cuit(cuit_valido)
    print(f"CUIT: {cuit_valido}")
    print(f"Válido: {valido} - {mensaje if mensaje else 'OK'}\n")
    
    # Test CBU
    cbu_valido = "0170099520000003912345"
    valido, mensaje = validar_cbu(cbu_valido)
    print(f"CBU: {cbu_valido}")
    print(f"Válido: {valido} - {mensaje if mensaje else 'OK'}\n")