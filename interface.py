"""Interfaz gráfica de KHESS.

La lógica de la partida vive en game.py y en los módulos de reglas.
Este archivo solo se encarga de la presentación y de traducir los clics.
"""

import pygame

from game import Game
import piezas_arte
import tema


# ---------------------------------------------------------------------------
# Configuración de ventana y layout
# ---------------------------------------------------------------------------

pygame.init()

ANCHO = 1100
ALTO = 720

MARGEN = 20

TABLERO_X = 20
TABLERO_Y = 20
ANCHO_TABLERO = 680
ALTO_TABLERO = 680
TAM_CASILLA = 85

ANCHO_PANEL = 360
PANEL_X = 720
PANEL_Y = 12
PANEL_ALTO = 696

PANEL_INNER_X = PANEL_X + 24
PANEL_INNER_W = ANCHO_PANEL - 48

TARJETA_TABLERO = pygame.Rect(12, 12, 696, 696)
TARJETA_PANEL = pygame.Rect(PANEL_X, PANEL_Y, ANCHO_PANEL, PANEL_ALTO)

VENTANA = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("KHESS | Ajedrez")
RELOJ = pygame.time.Clock()

# Paleta. Los nombres históricos se conservan como alias.
BLANCO = tema.TABLERO_CLARO
MARRON = tema.TABLERO_OSCURO
VERDE = tema.EXITO
AMARILLO = tema.ACENTO
NEGRO = tema.NEGRO
GRIS = tema.PANEL_ALT
ROJO = tema.ALERTA
BLANCO_MENU = tema.PANEL

FONDO = tema.FONDO
PANEL = tema.PANEL
TEXTO = tema.TEXTO
TEXTO_SUAVE = tema.TEXTO_SUAVE
BORDE = tema.BORDE

# Tipografía. Las fuentes se crean una sola vez.
FUENTE_PIEZAS = pygame.font.SysFont(
    "segoeuisymbol,segoeuisl,dejavusans", 70
)
FUENTE_PIEZAS_MENU = pygame.font.SysFont(
    "segoeuisymbol,segoeuisl,dejavusans", 44
)
FUENTE = tema.fuente("ui", 18)
FUENTE_PEQUENA = tema.fuente("ui", 11)
FUENTE_MENU = tema.fuente("ui", 18)
FUENTE_TITULO = tema.fuente("marca", 30)
FUENTE_ETIQUETA = tema.fuente("ui", 9)
FUENTE_NOMBRE = tema.fuente("ui", 16)
FUENTE_BOTON = tema.fuente("ui", 15)
FUENTE_HISTORIAL = tema.fuente("mono", 12)
FUENTE_COORDENADA = tema.fuente("ui", 9)


# ---------------------------------------------------------------------------
# Símbolos de las piezas
# ---------------------------------------------------------------------------

SIMBOLOS = {
    "wK": "\u2654",
    "wQ": "\u2655",
    "wR": "\u2656",
    "wB": "\u2657",
    "wN": "\u2658",
    "wP": "\u2659",
    "bK": "\u265A",
    "bQ": "\u265B",
    "bR": "\u265C",
    "bB": "\u265D",
    "bN": "\u265E",
    "bP": "\u265F"
}


# ---------------------------------------------------------------------------
# Estado de la interfaz
# ---------------------------------------------------------------------------

juego = Game()

seleccionada = None
movimientos_legales = []

promocion_pendiente = None

opciones_promocion = ["Q", "R", "B", "N"]

nombres_promocion = {
    "Q": "Reina",
    "R": "Torre",
    "B": "Alfil",
    "N": "Caballo"
}


# ---------------------------------------------------------------------------
# Zonas de clic centralizadas
# ---------------------------------------------------------------------------

ZONA_TABLERO = pygame.Rect(
    TABLERO_X,
    TABLERO_Y,
    ANCHO_TABLERO,
    ALTO_TABLERO
)

ZONA_REINICIAR = pygame.Rect(
    PANEL_INNER_X,
    552,
    PANEL_INNER_W,
    46
)

ZONA_DESHACER = pygame.Rect(
    PANEL_INNER_X,
    606,
    PANEL_INNER_W,
    42
)

ZONAS_PROMOCION = [
    pygame.Rect(192 + indice * 88, 312, 72, 92)
    for indice in range(4)
]

ZONAS = {
    "tablero": ZONA_TABLERO,
    "reiniciar": ZONA_REINICIAR,
    "deshacer": ZONA_DESHACER,
    "promocion": ZONAS_PROMOCION,
}


# ---------------------------------------------------------------------------
# Utilidades de dibujo
# ---------------------------------------------------------------------------

def _centro_casilla(fila, columna):
    """Devuelve el centro en píxeles de una casilla."""
    return (
        TABLERO_X + columna * TAM_CASILLA + TAM_CASILLA // 2,
        TABLERO_Y + fila * TAM_CASILLA + TAM_CASILLA // 2
    )


# ---------------------------------------------------------------------------
# Dibujar tablero
# ---------------------------------------------------------------------------

def dibujar_tablero():
    """Dibuja el marco, las casillas y las coordenadas del tablero."""

    tema.dibujar_tarjeta(
        VENTANA,
        TARJETA_TABLERO,
        tema.MARCO,
        radio=18,
        borde=None,
        sombra=True,
        alpha_sombra=34,
        dy=6
    )

    for fila in range(8):
        for columna in range(8):

            color = (
                BLANCO
                if (fila + columna) % 2 == 0
                else MARRON
            )

            pygame.draw.rect(
                VENTANA,
                color,
                (
                    TABLERO_X + columna * TAM_CASILLA,
                    TABLERO_Y + fila * TAM_CASILLA,
                    TAM_CASILLA,
                    TAM_CASILLA
                )
            )

    # Borde interior fino que separa las casillas del marco.
    pygame.draw.rect(
        VENTANA,
        tema.MARCO,
        (TABLERO_X, TABLERO_Y, ANCHO_TABLERO, ALTO_TABLERO),
        1
    )

    dibujar_coordenadas()


def dibujar_coordenadas():
    """Dibuja las letras y los números en los bordes del tablero."""

    for columna in range(8):

        letra = chr(ord("a") + columna)
        fila = 7

        color = (
            tema.MARCO
            if (fila + columna) % 2 == 0
            else tema.TABLERO_CLARO
        )

        tema.texto(
            VENTANA,
            letra,
            FUENTE_COORDENADA,
            color,
            (
                TABLERO_X + columna * TAM_CASILLA + TAM_CASILLA - 5,
                TABLERO_Y + fila * TAM_CASILLA + TAM_CASILLA - 4
            ),
            alinear="bottomright"
        )

    for fila in range(8):

        color = (
            tema.MARCO
            if fila % 2 == 0
            else tema.TABLERO_CLARO
        )

        tema.texto(
            VENTANA,
            str(8 - fila),
            FUENTE_COORDENADA,
            color,
            (
                TABLERO_X + 5,
                TABLERO_Y + fila * TAM_CASILLA + 4
            ),
            alinear="topleft"
        )


# ---------------------------------------------------------------------------
# Dibujar piezas
# ---------------------------------------------------------------------------

def dibujar_piezas():
    """Dibuja las piezas Staunton vectoriales sobre el tablero."""

    for fila in range(8):
        for columna in range(8):

            pieza = juego.get_piece(fila, columna)

            if pieza is None:
                continue

            imagen = piezas_arte.superficie_pieza(
                pieza,
                TAM_CASILLA
            )

            rectangulo = imagen.get_rect(
                center=_centro_casilla(fila, columna)
            )

            VENTANA.blit(imagen, rectangulo)


# ---------------------------------------------------------------------------
# Dibujar selección y movimientos
# ---------------------------------------------------------------------------

def dibujar_seleccion():
    """Resalta la casilla seleccionada y sus destinos legales."""

    if seleccionada is None:
        return

    fila, columna = seleccionada

    rectangulo = pygame.Rect(
        TABLERO_X + columna * TAM_CASILLA,
        TABLERO_Y + fila * TAM_CASILLA,
        TAM_CASILLA,
        TAM_CASILLA
    )

    VENTANA.blit(
        tema.capa_alpha(
            rectangulo.w,
            rectangulo.h,
            (*tema.SELECCION, 70)
        ),
        rectangulo.topleft
    )

    pygame.draw.rect(
        VENTANA,
        tema.ACENTO,
        rectangulo,
        2,
        border_radius=2
    )

    for destino in movimientos_legales:

        fila_destino, columna_destino = destino

        centro = _centro_casilla(
            fila_destino,
            columna_destino
        )

        pieza_destino = juego.get_piece(
            fila_destino,
            columna_destino
        )

        if pieza_destino is None:

            pygame.draw.circle(
                VENTANA,
                tema.EXITO,
                centro,
                7
            )

        else:

            pygame.draw.circle(
                VENTANA,
                tema.ALERTA,
                centro,
                30,
                3
            )


# ---------------------------------------------------------------------------
# Panel lateral
# ---------------------------------------------------------------------------

def dibujar_interfaz():
    """Dibuja la tarjeta del panel y todo su contenido."""

    tema.dibujar_tarjeta(
        VENTANA,
        TARJETA_PANEL,
        tema.PANEL,
        radio=18,
        borde=tema.BORDE,
        sombra=False
    )

    estado = juego.get_status()

    dibujar_cabecera()
    dibujar_turno(estado)
    dibujar_estado(estado)
    dibujar_historial()
    dibujar_botones()
    dibujar_pie()


def dibujar_cabecera():
    """Marca y subtítulo del panel."""

    tema.texto(
        VENTANA,
        "KHESS",
        FUENTE_TITULO,
        tema.TEXTO,
        (PANEL_INNER_X, 42)
    )

    tema.texto(
        VENTANA,
        "A J E D R E Z",
        FUENTE_ETIQUETA,
        tema.TEXTO_SUAVE,
        (PANEL_INNER_X + 1, 82)
    )

    pygame.draw.line(
        VENTANA,
        tema.BORDE,
        (PANEL_INNER_X, 110),
        (PANEL_INNER_X + PANEL_INNER_W, 110),
        1
    )


def dibujar_turno(estado=None):
    """Muestra las dos filas de jugadores y resalta el turno activo."""

    if estado is None:
        estado = juego.get_status()

    partida_activa = estado["status"] in ("playing", "check")

    tema.texto(
        VENTANA,
        "TURNO",
        FUENTE_ETIQUETA,
        tema.TEXTO_SUAVE,
        (PANEL_INNER_X, 132)
    )

    turno = juego.get_turn()

    jugadores = (
        ("b", "Negras"),
        ("w", "Blancas")
    )

    for indice, (color, nombre) in enumerate(jugadores):

        y = 150 + indice * 50

        rectangulo = pygame.Rect(
            PANEL_INNER_X,
            y,
            PANEL_INNER_W,
            44
        )

        activo = partida_activa and turno == color

        if activo:

            pygame.draw.rect(
                VENTANA,
                tema.PANEL_ALT,
                rectangulo,
                border_radius=10
            )

            pygame.draw.rect(
                VENTANA,
                tema.ACENTO,
                (
                    rectangulo.x,
                    rectangulo.y + 8,
                    3,
                    rectangulo.h - 16
                ),
                border_radius=2
            )

        centro_y = rectangulo.centery
        centro_x = rectangulo.x + 14

        if color == "w":

            pygame.draw.circle(
                VENTANA,
                tema.BLANCO_PIEZA,
                (centro_x, centro_y),
                6
            )

            pygame.draw.circle(
                VENTANA,
                tema.CONTORNO_BLANCO,
                (centro_x, centro_y),
                6,
                1
            )

        else:

            pygame.draw.circle(
                VENTANA,
                tema.NEGRO_PIEZA,
                (centro_x, centro_y),
                6
            )

            pygame.draw.circle(
                VENTANA,
                tema.CONTORNO_NEGRO,
                (centro_x, centro_y),
                6,
                1
            )

        tema.texto(
            VENTANA,
            nombre,
            FUENTE_NOMBRE,
            tema.TEXTO if activo else tema.TEXTO_SUAVE,
            (rectangulo.x + 26, centro_y),
            alinear="midleft"
        )

        if not partida_activa:
            etiqueta = "FIN"
        elif activo:
            etiqueta = "EN TURNO"
        else:
            etiqueta = "EN ESPERA"

        tema.texto(
            VENTANA,
            etiqueta,
            FUENTE_ETIQUETA,
            tema.ACENTO_OSCURO if activo else tema.TEXTO_TENUE,
            (rectangulo.right - 12, centro_y),
            alinear="midright"
        )


def dibujar_estado(estado=None):
    """Muestra el estado de la partida en una píldora semántica."""

    if estado is None:
        estado = juego.get_status()

    status = estado["status"]

    mensaje = "Partida en curso"
    color = tema.EXITO
    fondo = tema.EXITO_FONDO

    if status == "check":

        mensaje = "Jaque"
        color = tema.ALERTA
        fondo = tema.ALERTA_FONDO

    elif status == "checkmate":

        ganador = (
            "Blancas"
            if estado["winner"] == "w"
            else "Negras"
        )

        mensaje = "Ganan " + ganador
        color = tema.ALERTA
        fondo = tema.ALERTA_FONDO

    elif status == "stalemate":

        mensaje = "Tablas por ahogado"
        color = tema.ACENTO_OSCURO
        fondo = tema.PANEL_ALT

    elif status == "draw":

        mensaje = "Partida en tablas"
        color = tema.ACENTO_OSCURO
        fondo = tema.PANEL_ALT

    tema.texto(
        VENTANA,
        "ESTADO",
        FUENTE_ETIQUETA,
        tema.TEXTO_SUAVE,
        (PANEL_INNER_X, 266)
    )

    pildora = pygame.Rect(
        PANEL_INNER_X,
        282,
        PANEL_INNER_W,
        46
    )

    pygame.draw.rect(
        VENTANA,
        fondo,
        pildora,
        border_radius=12
    )

    pygame.draw.rect(
        VENTANA,
        tema.BORDE,
        pildora,
        1,
        border_radius=12
    )

    pygame.draw.circle(
        VENTANA,
        color,
        (pildora.x + 18, pildora.centery),
        5
    )

    tema.texto(
        VENTANA,
        mensaje,
        FUENTE,
        color,
        (pildora.x + 32, pildora.centery),
        alinear="midleft"
    )


def notacion_movimiento(movimiento):
    """Convierte un movimiento del historial en notación algebraica breve."""

    if not movimiento:
        return ""

    if movimiento.get("castling"):

        return (
            "O-O"
            if movimiento["end"][1] == 6
            else "O-O-O"
        )

    pieza = movimiento.get("piece") or ""

    tipo = pieza[1] if len(pieza) > 1 else ""

    letra = {
        "K": "R",
        "Q": "D",
        "R": "T",
        "B": "A",
        "N": "C",
        "P": ""
    }.get(tipo, "")

    captura = "x" if movimiento.get("captured") else ""

    fila, columna = movimiento["end"]

    destino = f"{chr(ord('a') + columna)}{8 - fila}"

    promocion = ""

    if movimiento.get("promotion"):

        codigo = movimiento["promotion"]

        promocion = "=" + {
            "Q": "D",
            "R": "T",
            "B": "A",
            "N": "C"
        }.get(
            codigo[1] if len(codigo) > 1 else "",
            ""
        )

    return f"{letra}{captura}{destino}{promocion}"


def dibujar_historial():
    """Dibuja las últimas cinco filas del historial de movimientos."""

    tema.texto(
        VENTANA,
        "MOVIMIENTOS",
        FUENTE_ETIQUETA,
        tema.TEXTO_SUAVE,
        (PANEL_INNER_X, 368)
    )

    tema.texto(
        VENTANA,
        "N.º",
        FUENTE_ETIQUETA,
        tema.TEXTO_SUAVE,
        (PANEL_INNER_X, 390)
    )

    tema.texto(
        VENTANA,
        "BLANCAS",
        FUENTE_ETIQUETA,
        tema.TEXTO_SUAVE,
        (PANEL_INNER_X + 34, 390)
    )

    tema.texto(
        VENTANA,
        "NEGRAS",
        FUENTE_ETIQUETA,
        tema.TEXTO_SUAVE,
        (PANEL_INNER_X + 172, 390)
    )

    historial = juego.get_history()

    if not historial:

        tema.texto(
            VENTANA,
            "Sin movimientos todavía",
            FUENTE_PEQUENA,
            tema.TEXTO_SUAVE,
            (PANEL_INNER_X, 414)
        )

        return

    filas = []

    for indice in range(0, len(historial), 2):

        blanca = historial[indice]

        negra = (
            historial[indice + 1]
            if indice + 1 < len(historial)
            else None
        )

        filas.append((
            indice // 2 + 1,
            blanca,
            negra
        ))

    filas = filas[-5:]

    for posicion, (numero, blanca, negra) in enumerate(filas):

        y = 412 + posicion * 23

        tema.texto(
            VENTANA,
            f"{numero}.",
            FUENTE_HISTORIAL,
            tema.TEXTO_TENUE,
            (PANEL_INNER_X, y)
        )

        tema.texto(
            VENTANA,
            notacion_movimiento(blanca),
            FUENTE_HISTORIAL,
            tema.TEXTO,
            (PANEL_INNER_X + 34, y)
        )

        if negra is not None:

            tema.texto(
                VENTANA,
                notacion_movimiento(negra),
                FUENTE_HISTORIAL,
                tema.TEXTO,
                (PANEL_INNER_X + 172, y)
            )


def dibujar_botones():
    """Dibuja los botones de nueva partida y deshacer."""

    mouse = pygame.mouse.get_pos()

    dibujar_boton(
        ZONAS["reiniciar"],
        "Nueva partida",
        primario=True,
        mouse=mouse
    )

    dibujar_boton(
        ZONAS["deshacer"],
        "Deshacer",
        primario=False,
        mouse=mouse,
        deshabilitado=not juego.get_history()
    )


def dibujar_boton(rectangulo, etiqueta, primario, mouse, deshabilitado=False):
    """Dibuja un botón con estado hover y, si aplica, deshabilitado."""

    hover = rectangulo.collidepoint(mouse) and not deshabilitado

    if primario:

        fondo = tema.ACENTO_OSCURO if hover else tema.TEXTO

        pygame.draw.rect(
            VENTANA,
            fondo,
            rectangulo,
            border_radius=12
        )

        color_texto = tema.PANEL

    else:

        if hover:

            pygame.draw.rect(
                VENTANA,
                tema.PANEL_ALT,
                rectangulo,
                border_radius=10
            )

        borde = (
            tema.BORDE
            if deshabilitado
            else (tema.ACENTO if hover else tema.BORDE_FUERTE)
        )

        pygame.draw.rect(
            VENTANA,
            borde,
            rectangulo,
            1,
            border_radius=10
        )

        color_texto = (
            tema.TEXTO_TENUE
            if deshabilitado
            else tema.TEXTO
        )

    tema.texto(
        VENTANA,
        etiqueta,
        FUENTE_BOTON,
        color_texto,
        rectangulo.center,
        alinear="center"
    )


def dibujar_pie():
    """Pie discreto del panel."""

    pygame.draw.line(
        VENTANA,
        tema.BORDE,
        (PANEL_INNER_X, 664),
        (PANEL_INNER_X + PANEL_INNER_W, 664),
        1
    )

    tema.texto(
        VENTANA,
        "KHESS · 2026",
        FUENTE_ETIQUETA,
        tema.TEXTO_TENUE,
        (PANEL_INNER_X + PANEL_INNER_W // 2, 674),
        alinear="midtop"
    )


# ---------------------------------------------------------------------------
# Menú de promoción
# ---------------------------------------------------------------------------

def dibujar_menu_promocion():
    """Dibuja el modal de promoción centrado sobre el tablero."""

    if promocion_pendiente is None:
        return

    color_jugador = promocion_pendiente[2][0]

    VENTANA.blit(
        tema.capa_alpha(
            ANCHO_TABLERO,
            ALTO_TABLERO,
            (20, 15, 10, 110)
        ),
        (TABLERO_X, TABLERO_Y)
    )

    tarjeta = pygame.Rect(160, 270, 400, 180)

    tema.dibujar_tarjeta(
        VENTANA,
        tarjeta,
        tema.PANEL,
        radio=16,
        borde=tema.BORDE,
        sombra=True,
        alpha_sombra=55,
        dy=8
    )

    tema.texto(
        VENTANA,
        "Elige una pieza",
        FUENTE_MENU,
        tema.TEXTO,
        (tarjeta.centerx, 284),
        alinear="midtop"
    )

    mouse = pygame.mouse.get_pos()

    for indice, tipo in enumerate(opciones_promocion):

        zona = ZONAS["promocion"][indice]

        hover = zona.collidepoint(mouse)

        pygame.draw.rect(
            VENTANA,
            tema.PANEL_ALT if hover else tema.TABLERO_CLARO,
            zona,
            border_radius=10
        )

        pygame.draw.rect(
            VENTANA,
            tema.ACENTO if hover else tema.BORDE,
            zona,
            1,
            border_radius=10
        )

        pieza = color_jugador + tipo

        imagen = piezas_arte.superficie_pieza(pieza, 50)

        rectangulo_imagen = imagen.get_rect(
            center=(zona.centerx, zona.y + 36)
        )

        VENTANA.blit(imagen, rectangulo_imagen)

        tema.texto(
            VENTANA,
            nombres_promocion[tipo],
            FUENTE_PEQUENA,
            tema.TEXTO_SUAVE,
            (zona.centerx, zona.bottom - 12),
            alinear="midbottom"
        )


# ---------------------------------------------------------------------------
# Realizar promoción
# ---------------------------------------------------------------------------

def completar_promocion(tipo):
    """Completa la promoción pendiente con la pieza elegida."""

    global promocion_pendiente
    global seleccionada
    global movimientos_legales

    if promocion_pendiente is None:
        return

    inicio, destino, pieza = promocion_pendiente

    resultado = juego.make_move(
        inicio,
        destino,
        promotion=tipo
    )

    if resultado:

        promocion_pendiente = None
        seleccionada = None
        movimientos_legales = []


# ---------------------------------------------------------------------------
# Seleccionar y mover piezas
# ---------------------------------------------------------------------------

def manejar_clic(posicion):
    """Traduce un clic a una acción del juego usando las zonas centralizadas."""

    global seleccionada
    global movimientos_legales
    global promocion_pendiente

    x, y = posicion

    # Si hay una promoción pendiente, solo se permite elegir una pieza.

    if promocion_pendiente is not None:

        for tipo, zona in zip(opciones_promocion, ZONAS["promocion"]):

            if zona.collidepoint(x, y):

                completar_promocion(tipo)
                return

        return

    # Botón reiniciar

    if ZONAS["reiniciar"].collidepoint(x, y):

        juego.reset()

        seleccionada = None
        movimientos_legales = []
        promocion_pendiente = None

        return

    # Botón deshacer

    if ZONAS["deshacer"].collidepoint(x, y):

        juego.undo()

        seleccionada = None
        movimientos_legales = []
        promocion_pendiente = None

        return

    # Ignorar clics fuera del tablero

    if not ZONAS["tablero"].collidepoint(x, y):
        return

    fila = (y - TABLERO_Y) // TAM_CASILLA
    columna = (x - TABLERO_X) // TAM_CASILLA

    casilla = (fila, columna)

    pieza = juego.get_piece(fila, columna)

    # Seleccionar una pieza

    if seleccionada is None:

        if pieza is not None:

            if pieza[0] == juego.get_turn():

                seleccionada = casilla

                movimientos_legales = juego.get_legal_moves(
                    casilla
                )

        return

    # Mover si el destino es legal

    if casilla in movimientos_legales:

        pieza_seleccionada = juego.get_piece(
            seleccionada[0],
            seleccionada[1]
        )

        fila_destino = casilla[0]

        # Comprobar si el peón va a promocionar

        if (
            pieza_seleccionada is not None
            and pieza_seleccionada[1] == "P"
            and fila_destino in (0, 7)
        ):

            promocion_pendiente = (
                seleccionada,
                casilla,
                pieza_seleccionada
            )

            return

        # Movimiento normal

        juego.make_move(
            seleccionada,
            casilla
        )

        seleccionada = None
        movimientos_legales = []

        return

    # Cambiar selección a otra pieza propia

    if pieza is not None and pieza[0] == juego.get_turn():

        seleccionada = casilla

        movimientos_legales = juego.get_legal_moves(
            casilla
        )

    else:

        seleccionada = None
        movimientos_legales = []


# ---------------------------------------------------------------------------
# Bucle principal
# ---------------------------------------------------------------------------

def ejecutar_juego():
    """Bucle principal de la interfaz."""

    global seleccionada
    global movimientos_legales
    global promocion_pendiente

    ejecutando = True

    while ejecutando:

        for evento in pygame.event.get():

            if evento.type == pygame.QUIT:

                ejecutando = False

            elif evento.type == pygame.MOUSEBUTTONDOWN:

                if evento.button == 1:

                    manejar_clic(evento.pos)

        VENTANA.fill(tema.FONDO)

        dibujar_tablero()
        dibujar_seleccion()
        dibujar_piezas()
        dibujar_interfaz()

        # Mostrar el menú cuando hay promoción pendiente

        dibujar_menu_promocion()

        pygame.display.flip()

        RELOJ.tick(60)

    pygame.quit()
