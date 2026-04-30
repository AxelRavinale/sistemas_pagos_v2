"""
============================================================================
THEME V2 - DISEÑO PROFESIONAL
============================================================================
Paleta de colores mejorada con gradientes y efectos visuales.
============================================================================
"""

# ============================================================================
# COLORES PRINCIPALES (Paleta Profesional)
# ============================================================================

class ColorsV2:
    """Paleta de colores profesional mejorada"""
    
    # Colores principales (más vibrantes)
    PRIMARY = "#3B82F6"      # Azul brillante
    PRIMARY_DARK = "#2563EB"
    PRIMARY_LIGHT = "#60A5FA"
    
    SUCCESS = "#10B981"      # Verde esmeralda
    SUCCESS_DARK = "#059669"
    SUCCESS_LIGHT = "#34D399"
    
    WARNING = "#F59E0B"      # Ámbar
    WARNING_DARK = "#D97706"
    WARNING_LIGHT = "#FBBF24"
    
    DANGER = "#EF4444"       # Rojo coral
    DANGER_DARK = "#DC2626"
    DANGER_LIGHT = "#F87171"
    
    INFO = "#06B6D4"         # Cyan
    INFO_DARK = "#0891B2"
    INFO_LIGHT = "#22D3EE"
    
    # Grises profesionales
    GRAY_900 = "#111827"
    GRAY_800 = "#1F2937"
    GRAY_700 = "#374151"
    GRAY_600 = "#4B5563"
    GRAY_500 = "#6B7280"
    GRAY_400 = "#9CA3AF"
    GRAY_300 = "#D1D5DB"
    GRAY_200 = "#E5E7EB"
    GRAY_100 = "#F3F4F6"
    
    # Backgrounds (modo oscuro profesional)
    BG_PRIMARY = "#0F172A"      # Azul oscuro profundo
    BG_SECONDARY = "#1E293B"    # Azul oscuro medio
    BG_TERTIARY = "#334155"     # Azul oscuro claro
    
    # Acentos
    ACCENT_PURPLE = "#A855F7"
    ACCENT_PINK = "#EC4899"
    ACCENT_ORANGE = "#F97316"


# ============================================================================
# GRADIENTES
# ============================================================================

class Gradients:
    """Gradientes para elementos visuales"""
    
    PRIMARY = f"linear-gradient(135deg, {ColorsV2.PRIMARY_DARK} 0%, {ColorsV2.PRIMARY_LIGHT} 100%)"
    SUCCESS = f"linear-gradient(135deg, {ColorsV2.SUCCESS_DARK} 0%, {ColorsV2.SUCCESS_LIGHT} 100%)"
    WARNING = f"linear-gradient(135deg, {ColorsV2.WARNING_DARK} 0%, {ColorsV2.WARNING_LIGHT} 100%)"
    DANGER = f"linear-gradient(135deg, {ColorsV2.DANGER_DARK} 0%, {ColorsV2.DANGER_LIGHT} 100%)"
    
    # Gradiente de fondo
    BG_MAIN = f"linear-gradient(180deg, {ColorsV2.BG_PRIMARY} 0%, {ColorsV2.BG_SECONDARY} 100%)"


# ============================================================================
# ESTILOS DE BOTONES V2
# ============================================================================

class ButtonStylesV2:
    """Estilos mejorados con hover effects"""
    
    PRIMARY = {
        "fg_color": ColorsV2.PRIMARY,
        "hover_color": ColorsV2.PRIMARY_DARK,
        "border_width": 0,
        "corner_radius": 10,
        "font": ("Segoe UI", 12, "bold"),
        "height": 40
    }
    
    SUCCESS = {
        "fg_color": ColorsV2.SUCCESS,
        "hover_color": ColorsV2.SUCCESS_DARK,
        "border_width": 0,
        "corner_radius": 10,
        "font": ("Segoe UI", 12, "bold"),
        "height": 40
    }
    
    WARNING = {
        "fg_color": ColorsV2.WARNING,
        "hover_color": ColorsV2.WARNING_DARK,
        "border_width": 0,
        "corner_radius": 10,
        "font": ("Segoe UI", 12, "bold"),
        "height": 40
    }
    
    DANGER = {
        "fg_color": ColorsV2.DANGER,
        "hover_color": ColorsV2.DANGER_DARK,
        "border_width": 0,
        "corner_radius": 10,
        "font": ("Segoe UI", 12, "bold"),
        "height": 40
    }
    
    SECONDARY = {
        "fg_color": ColorsV2.GRAY_600,
        "hover_color": ColorsV2.GRAY_700,
        "border_width": 0,
        "corner_radius": 10,
        "font": ("Segoe UI", 12),
        "height": 40
    }
    
    # Botón pequeño para acciones inline
    SMALL = {
        "corner_radius": 8,
        "font": ("Segoe UI", 10, "bold"),
        "height": 30,
        "border_width": 0
    }
    
    # Botón icono
    ICON = {
        "corner_radius": 8,
        "width": 40,
        "height": 40,
        "font": ("Segoe UI", 16),
        "border_width": 0,
        "text": ""
    }


# ============================================================================
# ESTILOS DE FRAMES V2
# ============================================================================

class FrameStylesV2:
    """Estilos para contenedores con sombras visuales"""
    
    CARD = {
        "corner_radius": 12,
        "border_width": 1,
        "border_color": ColorsV2.GRAY_700,
        "fg_color": ColorsV2.BG_SECONDARY
    }
    
    CARD_HOVER = {
        "corner_radius": 12,
        "border_width": 2,
        "border_color": ColorsV2.PRIMARY,
        "fg_color": ColorsV2.BG_TERTIARY
    }
    
    SECTION = {
        "corner_radius": 10,
        "border_width": 0,
        "fg_color": ColorsV2.BG_SECONDARY
    }
    
    COMPACT = {
        "corner_radius": 8,
        "border_width": 1,
        "border_color": ColorsV2.GRAY_700,
        "fg_color": ColorsV2.BG_TERTIARY
    }


# ============================================================================
# FUENTES V2
# ============================================================================

class FontsV2:
    """Fuentes modernas y legibles"""
    
    # Títulos
    TITLE_LARGE = ("Segoe UI", 24, "bold")
    TITLE = ("Segoe UI", 20, "bold")
    SUBTITLE = ("Segoe UI", 16, "bold")
    
    # Headers
    H1 = ("Segoe UI", 18, "bold")
    H2 = ("Segoe UI", 16, "bold")
    H3 = ("Segoe UI", 14, "bold")
    
    # Cuerpo
    BODY_LARGE = ("Segoe UI", 13)
    BODY = ("Segoe UI", 12)
    BODY_BOLD = ("Segoe UI", 12, "bold")
    
    # Pequeño
    SMALL = ("Segoe UI", 10)
    SMALL_BOLD = ("Segoe UI", 10, "bold")
    TINY = ("Segoe UI", 9)


# ============================================================================
# ÍCONOS MEJORADOS
# ============================================================================

class IconsV2:
    """Emojis mejorados con variaciones"""
    
    # Acciones
    ADD = "➕"
    EDIT = "✏️"
    DELETE = "🗑️"
    SAVE = "💾"
    CANCEL = "❌"
    SEARCH = "🔍"
    FILTER = "🔽"
    EXPORT = "📥"
    VIEW = "👁️"
    DOWNLOAD = "📥"
    REFRESH = "🔄"
    EXPAND = "⛶"  # Pantalla completa
    COLLAPSE = "🗗"  # Restaurar
    
    # Estados
    SUCCESS = "✅"
    WARNING = "⚠️"
    ERROR = "❌"
    INFO = "ℹ️"
    PENDING = "⏳"
    
    # Documentos
    CHEQUE_COMUN = "💵"
    CHEQUE_DIFERIDO = "📅"
    TRANSFERENCIA = "💸"
    PLANILLA = "📄"
    REFERENCIA = "📋"
    
    # Otros
    MONEY = "💰"
    CALENDAR = "📆"
    BUILDING = "🏦"
    PERSON = "👤"
    GRAPH = "📊"
    SETTINGS = "⚙️"
    STATS = "📈"


# ============================================================================
# ANIMACIONES (helpers CSS-like)
# ============================================================================

class Animations:
    """Configuraciones para efectos de hover y transiciones"""
    
    HOVER_SCALE = 1.02
    HOVER_DURATION = 0.2
    
    @staticmethod
    def get_hover_color(base_color):
        """Oscurece un color para el hover"""
        # Simplificado - en producción usar librería de colores
        return base_color


# ============================================================================
# ESPACIADO
# ============================================================================

class Spacing:
    """Espaciado consistente"""
    
    XS = 4
    SM = 8
    MD = 12
    LG = 16
    XL = 20
    XXL = 24
    XXXL = 32


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_estado_color_v2(estado):
    """Retorna color según estado (versión mejorada)"""
    estados = {
        "emitido": ColorsV2.PRIMARY,
        "entregado": ColorsV2.WARNING,
        "cobrado": ColorsV2.SUCCESS,
        "anulado": ColorsV2.DANGER,
        "borrador": ColorsV2.GRAY_500,
        "generada": ColorsV2.SUCCESS,
        "descargada": ColorsV2.INFO
    }
    return estados.get(estado.lower(), ColorsV2.GRAY_500)