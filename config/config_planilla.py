"""
============================================================================
CONFIG - PLANILLA
============================================================================
Configuración de datos fijos para generación de planillas.
============================================================================
"""

import json
import os
from pathlib import Path

# Ruta del archivo de configuración
CONFIG_DIR = Path(__file__).parent.parent / 'database'
CONFIG_FILE = CONFIG_DIR / 'config_planilla.json'

# Valores por defecto
DEFAULTS = {
    'sucursal_pago': '821',
    'cuenta_debito': '331500000017602',
    'a_la_orden': '2'
}


class ConfigPlanilla:
    """Gestiona la configuración de planillas"""
    
    @staticmethod
    def cargar():
        """
        Carga la configuración desde archivo.
        
        RETORNA:
            dict: Configuración actual
        """
        if not CONFIG_FILE.exists():
            return DEFAULTS.copy()
        
        try:
            with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return DEFAULTS.copy()
    
    @staticmethod
    def guardar(config):
        """
        Guarda la configuración en archivo.
        
        PARÁMETROS:
            config (dict): Configuración a guardar
        """
        # Crear directorio si no existe
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        
        with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=4, ensure_ascii=False)
    
    @staticmethod
    def obtener(clave):
        """
        Obtiene un valor de configuración.
        
        PARÁMETROS:
            clave (str): Clave a buscar
        
        RETORNA:
            str: Valor de la configuración
        """
        config = ConfigPlanilla.cargar()
        return config.get(clave, DEFAULTS.get(clave, ''))
    
    @staticmethod
    def actualizar(clave, valor):
        """
        Actualiza un valor de configuración.
        
        PARÁMETROS:
            clave (str): Clave a actualizar
            valor (str): Nuevo valor
        """
        config = ConfigPlanilla.cargar()
        config[clave] = valor
        ConfigPlanilla.guardar(config)
    
    @staticmethod
    def resetear():
        """Restaura valores por defecto"""
        ConfigPlanilla.guardar(DEFAULTS.copy())


# ============================================================================
# TESTING
# ============================================================================

if __name__ == "__main__":
    print("=== TESTING CONFIG PLANILLA ===\n")
    
    print("Valores actuales:")
    config = ConfigPlanilla.cargar()
    for clave, valor in config.items():
        print(f"  {clave}: {valor}")
    print()
    
    print("Actualizar sucursal_pago:")
    ConfigPlanilla.actualizar('sucursal_pago', '999')
    print(f"  Nuevo valor: {ConfigPlanilla.obtener('sucursal_pago')}")
    print()
    
    print("Resetear:")
    ConfigPlanilla.resetear()
    print(f"  Sucursal: {ConfigPlanilla.obtener('sucursal_pago')}")