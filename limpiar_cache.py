"""
Script para limpiar COMPLETAMENTE el caché de Python
Ejecutar: python limpiar_cache.py
"""

import os
import shutil
from pathlib import Path

def borrar_pycache(directorio):
    """Borra recursivamente todos los __pycache__"""
    contador = 0
    
    for root, dirs, files in os.walk(directorio):
        # Borrar carpetas __pycache__
        if '__pycache__' in dirs:
            pycache_path = os.path.join(root, '__pycache__')
            try:
                shutil.rmtree(pycache_path)
                print(f"✓ Borrado: {pycache_path}")
                contador += 1
            except Exception as e:
                print(f"✗ Error en {pycache_path}: {e}")
        
        # Borrar archivos .pyc
        for file in files:
            if file.endswith('.pyc'):
                pyc_path = os.path.join(root, file)
                try:
                    os.remove(pyc_path)
                    print(f"✓ Borrado: {pyc_path}")
                    contador += 1
                except Exception as e:
                    print(f"✗ Error en {pyc_path}: {e}")
    
    return contador

print("=" * 60)
print("  LIMPIEZA COMPLETA DE CACHÉ")
print("=" * 60)
print()

# Limpiar directorio actual
directorio_actual = os.getcwd()
print(f"Limpiando: {directorio_actual}")
print()

total = borrar_pycache(directorio_actual)

print()
print("=" * 60)
print(f"  ✅ COMPLETADO - {total} elementos eliminados")
print("=" * 60)
print()
print("Ahora ejecutá:")
print("  python main.py")