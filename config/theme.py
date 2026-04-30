"""
============================================================================
THEME - COLORES Y ESTILOS
============================================================================
Paleta de colores y estilos consistentes para toda la aplicación.
============================================================================
"""

# ============================================================================
# COLORES PRINCIPALES
# ============================================================================

class Colors:
    """Paleta de colores profesional"""
    
    # Colores de acción
    PRIMARY = "#3498DB"      # Azul principal
    SUCCESS = "#2ECC71"      # Verde éxito
    WARNING = "#F39C12"      # Naranja advertencia
    DANGER = "#E74C3C"       # Rojo error/peligro
    INFO = "#1ABC9C"         # Turquesa información
    
    # Colores secundarios
    SECONDARY = "#95A5A6"    # Gris secundario
    DARK = "#2C3E50"         # Gris oscuro
    LIGHT = "#ECF0F1"        # Gris claro
    
    # Estados
    EMITIDO = "#3498DB"      # Azul
    ENTREGADO = "#F39C12"    # Naranja
    COBRADO = "#2ECC71"      # Verde
    ANULADO = "#E74C3C"      # Rojo
    
    # Backgrounds
    BG_DARK = "gray20"       # Modo oscuro
    BG_LIGHT = "gray95"      # Modo claro
    BG_CARD_DARK = "gray25"  # Tarjeta oscura
    BG_CARD_LIGHT = "gray90" # Tarjeta clara


# ============================================================================
# ESTILOS DE BOTONES
# ============================================================================

class ButtonStyles:
    """Estilos predefinidos para botones"""
    
    PRIMARY = {
        "fg_color": Colors.PRIMARY,
        "hover_color": "#2980B9",
        "border_width": 0,
        "corner_radius": 8,
        "font": ("Arial", 12, "bold")
    }
    
    SUCCESS = {
        "fg_color": Colors.SUCCESS,
        "hover_color": "#27AE60",
        "border_width": 0,
        "corner_radius": 8,
        "font": ("Arial", 12, "bold")
    }
    
    WARNING = {
        "fg_color": Colors.WARNING,
        "hover_color": "#E67E22",
        "border_width": 0,
        "corner_radius": 8,
        "font": ("Arial", 12, "bold")
    }
    
    DANGER = {
        "fg_color": Colors.DANGER,
        "hover_color": "#C0392B",
        "border_width": 0,
        "corner_radius": 8,
        "font": ("Arial", 12, "bold")
    }
    
    SECONDARY = {
        "fg_color": Colors.SECONDARY,
        "hover_color": "#7F8C8D",
        "border_width": 0,
        "corner_radius": 8,
        "font": ("Arial", 12)
    }

    INFO = {
        "fg_color": Colors.PRIMARY,
        "hover_color": "#B8E41A",
        "border_width": 0,
        "corner_radius": 8,
        "font": ("Arial", 12, "bold")
    }


# ============================================================================
# ESTILOS DE FRAMES
# ============================================================================

class FrameStyles:
    """Estilos para frames/contenedores"""
    
    CARD = {
        "corner_radius": 10,
        "border_width": 1,
        "border_color": "gray70"
    }
    
    SECTION = {
        "corner_radius": 8,
        "border_width": 0
    }


# ============================================================================
# FUENTES
# ============================================================================

class Fonts:
    """Fuentes consistentes"""
    
    TITLE = ("Arial", 20, "bold")
    SUBTITLE = ("Arial", 16, "bold")
    HEADING = ("Arial", 14, "bold")
    BODY = ("Arial", 12)
    BODY_BOLD = ("Arial", 12, "bold")
    SMALL = ("Arial", 10)
    SMALL_BOLD = ("Arial", 10, "bold")


# ============================================================================
# ÍCONOS
# ============================================================================

class Icons:
    """Emojis/íconos para estados y acciones"""
    
    # Acciones
    ADD = "➕"
    EDIT = "✏️"
    DELETE = "🗑️"
    SAVE = "💾"
    CANCEL = "❌"
    SEARCH = "🔍"
    FILTER = "🔽"
    EXPORT = "📥"
    PRINT = "🖨️"
    VIEW = "👁️"
    DOWNLOAD = "📥"
    UPLOAD = "📤"
    REFRESH = "🔄"
    
    # Tipos de documento
    CHEQUE_COMUN = "💵"
    CHEQUE_DIFERIDO = "📅"
    TRANSFERENCIA = "💸"
    PLANILLA = "📄"
    REFERENCIA = "📋"
    
    # Estados
    SUCCESS = "✅"
    WARNING = "⚠️"
    ERROR = "❌"
    INFO = "ℹ️"
    
    # Otros
    MONEY = "💰"
    CALENDAR = "📆"
    BUILDING = "🏦"
    PERSON = "👤"
    GRAPH = "📊"


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_estado_color(estado):
    """
    Retorna color según el estado del cheque/transferencia.
    
    EJEMPLOS:
        get_estado_color("emitido") → "#3498DB"
        get_estado_color("cobrado") → "#2ECC71"
    """
    estados = {
        "emitido": Colors.EMITIDO,
        "entregado": Colors.ENTREGADO,
        "cobrado": Colors.COBRADO,
        "anulado": Colors.ANULADO,
        "borrador": Colors.SECONDARY,
        "generada": Colors.SUCCESS,
        "descargada": Colors.INFO
    }
    return estados.get(estado.lower(), Colors.SECONDARY)


def get_tipo_emoji(tipo):
    """
    Retorna emoji según el tipo de documento.
    
    EJEMPLOS:
        get_tipo_emoji("Común") → "💵"
        get_tipo_emoji("Diferido") → "📅"
    """
    tipos = {
        "Común": Icons.CHEQUE_COMUN,
        "común": Icons.CHEQUE_COMUN,
        "Diferido": Icons.CHEQUE_DIFERIDO,
        "diferido": Icons.CHEQUE_DIFERIDO,
        "Corriente": Icons.TRANSFERENCIA,
        "corriente": Icons.TRANSFERENCIA
    }
    return tipos.get(tipo, Icons.PLANILLA)


# ============================================================================
# TESTING
# ============================================================================

if __name__ == "__main__":
    print("=== TESTING THEME ===\n")
    
    print("Colores:")
    print(f"  PRIMARY: {Colors.PRIMARY}")
    print(f"  SUCCESS: {Colors.SUCCESS}")
    print(f"  DANGER: {Colors.DANGER}")
    print()
    
    print("Estados:")
    print(f"  emitido → {get_estado_color('emitido')}")
    print(f"  cobrado → {get_estado_color('cobrado')}")
    print()
    
    print("Emojis:")
    print(f"  Común → {get_tipo_emoji('Común')}")
    print(f"  Diferido → {get_tipo_emoji('Diferido')}")