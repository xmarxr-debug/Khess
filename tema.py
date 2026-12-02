"""Sistema de tema visual de KHESS.

Reúne la paleta, la tipografía y los helpers de dibujo compartidos.
No contiene lógica de ajedrez ni conoce el estado de la partida.
"""

from functools import lru_cache

import pygame


# ---------------------------------------------------------------------------
# Paleta
# ---------------------------------------------------------------------------

FONDO = (243, 238, 229)
PANEL = (251, 248, 242)
PANEL_ALT = (241, 232, 217)
BORDE = (227, 216, 200)
BORDE_FUERTE = (214, 199, 180)

TABLERO_CLARO = (241, 231, 214)
TABLERO_OSCURO = (200, 172, 137)
MARCO = (138, 110, 82)

TEXTO = (47, 40, 34)
TEXTO_SUAVE = (126, 111, 94)
TEXTO_TENUE = (166, 151, 132)

ACENTO = (169, 133, 91)
ACENTO_OSCURO = (132, 101, 67)

EXITO = (111, 128, 101)
EXITO_FONDO = (237, 241, 232)
ALERTA = (176, 87, 76)
ALERTA_FONDO = (246, 231, 227)

SELECCION = (228, 200, 143)
ULTIMO_MOV = (216, 193, 160)

BLANCO_PIEZA = (247, 238, 221)
NEGRO_PIEZA = (59, 44, 36)
CONTORNO_BLANCO = (107, 81, 56)
CONTORNO_NEGRO = (232, 217, 194)

SOMBRA = (0, 0, 0)

# Alias históricos. Se conservan para no romper imports ni pruebas antiguas.
BLANCO = TABLERO_CLARO
MARRON = TABLERO_OSCURO
VERDE = EXITO
AMARILLO = ACENTO
NEGRO = (45, 43, 40)
GRIS = PANEL_ALT
ROJO = ALERTA
BLANCO_MENU = PANEL


# ---------------------------------------------------------------------------
# Tipografía
# ---------------------------------------------------------------------------

_FAMILIAS = {
    "marca": "georgia,palatinolinotype,timesnewroman,liberationserif,serif",
    "ui": "segoeui,helveticaneue,arial,liberationsans,sans",
    "mono": "consolas,couriernew,liberationmono,monospace",
}


@lru_cache(maxsize=None)
def fuente(rol="ui", tamano=14, negrita=False):
    """Devuelve una fuente cacheada con un fallback seguro."""
    familias = _FAMILIAS.get(rol, _FAMILIAS["ui"])
    ruta = pygame.font.match_font(familias, bold=negrita)

    if ruta:
        return pygame.font.Font(ruta, tamano)

    return pygame.font.Font(None, tamano)


# ---------------------------------------------------------------------------
# Helpers de dibujo
# ---------------------------------------------------------------------------


def capa_alpha(ancho, alto, color):
    """Crea una capa transparente del tamaño indicado."""
    capa = pygame.Surface(
        (max(1, int(ancho)), max(1, int(alto))),
        pygame.SRCALPHA,
    )
    capa.fill(color)
    return capa


@lru_cache(maxsize=64)
def _sombra_surface(ancho, alto, radio, alpha, dy):
    """Genera una sombra suave cacheada para una tarjeta."""
    margen = 16
    capa = pygame.Surface(
        (ancho + margen * 2, alto + margen * 2),
        pygame.SRCALPHA,
    )

    for indice, factor in enumerate((1.0, 0.65, 0.4)):
        valor_alpha = max(1, int(alpha * factor))
        rect = pygame.Rect(
            margen - indice * 2,
            margen - indice * 2 + dy,
            ancho + indice * 4,
            alto + indice * 4,
        )
        pygame.draw.rect(
            capa,
            (*SOMBRA, valor_alpha),
            rect,
            border_radius=radio + indice * 2,
        )

    return capa


def dibujar_sombra(destino, rect, radio=18, alpha=32, dy=5):
    """Dibuja una sombra suave detrás de una tarjeta."""
    capa = _sombra_surface(rect.w, rect.h, radio, alpha, dy)
    destino.blit(capa, (rect.x - 16, rect.y - 16))


def dibujar_tarjeta(
    destino,
    rect,
    color,
    radio=18,
    borde=BORDE,
    sombra=True,
    alpha_sombra=32,
    dy=5,
):
    """Dibuja una tarjeta redondeada con sombra y borde opcionales."""
    if sombra:
        dibujar_sombra(
            destino,
            rect,
            radio=radio,
            alpha=alpha_sombra,
            dy=dy,
        )

    pygame.draw.rect(destino, color, rect, border_radius=radio)

    if borde is not None:
        pygame.draw.rect(
            destino,
            borde,
            rect,
            width=1,
            border_radius=radio,
        )


def texto(destino, cadena, fuente_obj, color, pos, alinear="topleft"):
    """Renderiza texto y lo coloca usando cualquier anclaje de pygame.Rect."""
    imagen = fuente_obj.render(str(cadena), True, color)
    rect = imagen.get_rect(**{alinear: pos})
    destino.blit(imagen, rect)
    return rect
