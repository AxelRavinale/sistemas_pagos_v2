"""
Script para verificar el contenido de tab_planillas.py
"""

import os

archivo = "ui/tab_planillas.py"

if not os.path.exists(archivo):
    print(f"❌ No existe: {archivo}")
    exit()

print(f"Verificando: {archivo}\n")

with open(archivo, 'r', encoding='utf-8') as f:
    lineas = f.readlines()

# Buscar las líneas problemáticas
encontrados = []

for i, linea in enumerate(lineas, 1):
    if 'label_items_info' in linea:
        encontrados.append((i, linea.strip(), "❌ INCORRECTO"))
    elif 'label_info_items' in linea:
        encontrados.append((i, linea.strip(), "✅ CORRECTO"))

if not encontrados:
    print("⚠️  No se encontró ninguna referencia al label")
else:
    print("Líneas encontradas:\n")
    for num, linea, estado in encontrados:
        print(f"  Línea {num}: {estado}")
        print(f"    {linea}\n")

# Resumen
incorrectas = sum(1 for _, _, estado in encontrados if "❌" in estado)
correctas = sum(1 for _, _, estado in encontrados if "✅" in estado)

print("=" * 60)
print(f"Resumen:")
print(f"  ✅ Correctas: {correctas}")
print(f"  ❌ Incorrectas: {incorrectas}")
print("=" * 60)

if incorrectas > 0:
    print("\n⚠️  HAY LÍNEAS INCORRECTAS. Reemplazá el archivo.")
else:
    print("\n✅ El archivo está correcto. El problema puede ser caché.")
    print("   Borrá carpetas __pycache__ y reiniciá.")