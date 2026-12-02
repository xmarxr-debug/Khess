
import pygame
from game import Game


# -----------------------------
# CONFIGURACIÓN
# -----------------------------

pygame.init()

# -----------------------------
# CONFIGURACIÓN
# -----------------------------

ANCHO_TABLERO = 720
ALTO_TABLERO = 720

ANCHO_PANEL = 380

ANCHO = ANCHO_TABLERO + ANCHO_PANEL
ALTO = ALTO_TABLERO

TAM_CASILLA = 90

VENTANA = pygame.display.set_mode((ANCHO, ALTO))

pygame.display.set_caption("KHESS | Ajedrez")

RELOJ = pygame.time.Clock()

# PALETA DE COLORES - KHESS

BLANCO = (238, 230, 215)
MARRON = (183, 157, 128)

VERDE = (105, 145, 115)
AMARILLO = (225, 195, 115)

NEGRO = (45, 43, 40)
GRIS = (242, 240, 234)
ROJO = (190, 95, 85)

BLANCO_MENU = (250, 248, 243)

FONDO = (248, 247, 243)
PANEL = (255, 255, 255)
TEXTO = (55, 53, 49)
TEXTO_SUAVE = (130, 125, 116)
BORDE = (230, 226, 218)

FONDO = (248, 247, 243)
PANEL = (255, 255, 255)
TEXTO = (55, 53, 49)
TEXTO_SUAVE = (130, 125, 116)
BORDE = (230, 226, 218)

FUENTE_PIEZAS = pygame.font.SysFont("segoeuisymbol", 76)
FUENTE = pygame.font.SysFont("arial", 25)
FUENTE_PEQUENA = pygame.font.SysFont("arial", 18)
FUENTE_MENU = pygame.font.SysFont("arial", 23)


# -----------------------------
# SÍMBOLOS DE LAS PIEZAS
# -----------------------------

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


# -----------------------------
# ESTADO DE LA INTERFAZ
# -----------------------------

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


# -----------------------------
# DIBUJAR TABLERO
# -----------------------------

def dibujar_tablero():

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
                    columna * TAM_CASILLA,
                    fila * TAM_CASILLA,
                    TAM_CASILLA,
                    TAM_CASILLA
                )
            )


# -----------------------------
# DIBUJAR PIEZAS
# -----------------------------


def dibujar_piezas():

    for fila in range(8):
        for columna in range(8):

            pieza = juego.get_piece(fila, columna)

            if pieza is not None:

                simbolo = SIMBOLOS.get(pieza, "?")

                # Diferenciar piezas blancas y negras
                if pieza[0] == "w":
                    color_pieza = (250, 246, 235)
                    color_contorno = (95, 72, 54)
                else:
                    color_pieza = (65, 48, 38)
                    color_contorno = (235, 225, 208)

                imagen = FUENTE_PIEZAS.render(
                    simbolo,
                    True,
                    color_pieza
                )

                contorno = FUENTE_PIEZAS.render(
                    simbolo,
                    True,
                    color_contorno
                )

                rectangulo = imagen.get_rect(
                    center=(
                        columna * TAM_CASILLA + TAM_CASILLA // 2,
                        fila * TAM_CASILLA + TAM_CASILLA // 2
                    )
                )

                # Dibujar contorno
                for dx, dy in [
                    (-1, 0), (1, 0),
                    (0, -1), (0, 1),
                    (-1, -1), (1, 1),
                    (-1, 1), (1, -1)
                ]:
                    VENTANA.blit(
                        contorno,
                        rectangulo.move(dx, dy)
                    )

                # Dibujar pieza
                VENTANA.blit(imagen, rectangulo)


# -----------------------------
# DIBUJAR SELECCIÓN Y MOVIMIENTOS
# -----------------------------


def dibujar_seleccion():

    if seleccionada is not None:

        fila, columna = seleccionada

        pygame.draw.rect(
            VENTANA,
            AMARILLO,
            (
                columna * TAM_CASILLA,
                fila * TAM_CASILLA,
                TAM_CASILLA,
                TAM_CASILLA
            ),
            5
        )

        for destino in movimientos_legales:

            fila_destino, columna_destino = destino

            centro = (
                columna_destino * TAM_CASILLA + TAM_CASILLA // 2,
                fila_destino * TAM_CASILLA + TAM_CASILLA // 2
            )

            pieza_destino = juego.get_piece(
                fila_destino,
                columna_destino
            )

            if pieza_destino is None:

                pygame.draw.circle(
                    VENTANA,
                    VERDE,
                    centro,
                    12
                )

            else:

                pygame.draw.circle(
                    VENTANA,
                    ROJO,
                    centro,
                    43,
                    5
                )



# -----------------------------
# PANEL LATERAL DERECHO
# -----------------------------

def dibujar_interfaz():

    

    # Panel lateral
    pygame.draw.rect(
        VENTANA,
        PANEL,
        (ANCHO_TABLERO, 0, ANCHO_PANEL, ALTO)
    )

    # Separador del tablero y panel
    pygame.draw.line(
        VENTANA,
        BORDE,
        (ANCHO_TABLERO, 0),
        (ANCHO_TABLERO, ALTO),
        2
    )

    # Título
    fuente_titulo = pygame.font.SysFont("arial", 34, bold=True)

    titulo = fuente_titulo.render(
        "KHESS",
        True,
        TEXTO
    )

    VENTANA.blit(titulo, (840, 65))

    # Subtítulo
    subtitulo = FUENTE_PEQUENA.render(
        "AJEDREZ",
        True,
        TEXTO_SUAVE
    )

    VENTANA.blit(subtitulo, (843, 108))

    # Línea decorativa
    pygame.draw.line(
        VENTANA,
        BORDE,
        (835, 155),
        (1065, 155),
        2
    )

    # Turno actual
    turno = juego.get_turn()

    nombre_turno = (
        "Blancas"
        if turno == "w"
        else "Negras"
    )

    etiqueta_turno = FUENTE_PEQUENA.render(
        "TURNO ACTUAL",
        True,
        TEXTO_SUAVE
    )

    VENTANA.blit(etiqueta_turno, (840, 195))

    texto_turno = FUENTE.render(
        nombre_turno,
        True,
        TEXTO
    )

    VENTANA.blit(texto_turno, (840, 225))

    # Estado de la partida
    estado = juego.get_status()
    mensaje = "Partida en curso"

    if estado["status"] == "check":
        mensaje = "Jaque"

    elif estado["status"] == "checkmate":

        ganador = (
            "Blancas"
            if estado["winner"] == "w"
            else "Negras"
        )

        mensaje = "Ganan " + ganador

    elif estado["status"] == "stalemate":
        mensaje = "Tablas por ahogado"

    elif estado["status"] == "draw":
        mensaje = "Partida en tablas"

    etiqueta_estado = FUENTE_PEQUENA.render(
        "ESTADO",
        True,
        TEXTO_SUAVE
    )

    VENTANA.blit(etiqueta_estado, (840, 300))

    texto_estado = FUENTE.render(
        mensaje,
        True,
        ROJO if estado["status"] != "playing" else VERDE
    )

    VENTANA.blit(texto_estado, (840, 330))

    # Separador
    pygame.draw.line(
        VENTANA,
        BORDE,
        (835, 390),
        (1065, 390),
        2
    )

    # Botón reiniciar
    pygame.draw.rect(
        VENTANA,
        (232, 229, 221),
        (840, 445, 225, 55),
        border_radius=10
    )

    texto_reiniciar = FUENTE.render(
        "Reiniciar",
        True,
        TEXTO
    )

    rect_reiniciar = texto_reiniciar.get_rect(
        center=(952, 472)
    )

    VENTANA.blit(texto_reiniciar, rect_reiniciar)

    # Botón deshacer
    pygame.draw.rect(
        VENTANA,
        (232, 229, 221),
        (840, 520, 225, 55),
        border_radius=10
    )

    texto_deshacer = FUENTE.render(
        "Deshacer",
        True,
        TEXTO
    )

    rect_deshacer = texto_deshacer.get_rect(
        center=(952, 547)
    )

    VENTANA.blit(texto_deshacer, rect_deshacer)

    # Pie del panel
    pygame.draw.line(
        VENTANA,
        BORDE,
        (835, 680),
        (1065, 680),
        2
    )

    pie = FUENTE_PEQUENA.render(
        "KHESS | 2026",
        True,
        TEXTO_SUAVE
    )

    VENTANA.blit(pie, (840, 710))

# -----------------------------
# MENÚ DE PROMOCIÓN
# -----------------------------

def dibujar_menu_promocion():

    if promocion_pendiente is None:
        return

    color_jugador = promocion_pendiente[2][0]

    pygame.draw.rect(
        VENTANA,
        NEGRO,
        (175, 295, 450, 210),
        border_radius=12
    )

    pygame.draw.rect(
        VENTANA,
        BLANCO_MENU,
        (180, 300, 440, 200),
        border_radius=10
    )

    titulo = FUENTE_MENU.render(
        "Elige una pieza",
        True,
        NEGRO
    )

    titulo_rect = titulo.get_rect(
        center=(400, 335)
    )

    VENTANA.blit(titulo, titulo_rect)

    for indice, tipo in enumerate(opciones_promocion):

        x = 205 + indice * 100

        pygame.draw.rect(
            VENTANA,
            (220, 220, 220),
            (x, 375, 70, 90),
            border_radius=8
        )

        pieza = color_jugador + tipo

        simbolo = SIMBOLOS[pieza]

        imagen = FUENTE_PIEZAS.render(
            simbolo,
            True,
            NEGRO
        )

        imagen_rect = imagen.get_rect(
            center=(x + 35, 405)
        )

        VENTANA.blit(imagen, imagen_rect)

        nombre = FUENTE_PEQUENA.render(
            nombres_promocion[tipo],
            True,
            NEGRO
        )

        nombre_rect = nombre.get_rect(
            center=(x + 35, 445)
        )

        VENTANA.blit(nombre, nombre_rect)


# -----------------------------
# REALIZAR PROMOCIÓN
# -----------------------------

def completar_promocion(tipo):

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


# -----------------------------
# SELECCIONAR Y MOVER PIEZAS
# -----------------------------

def manejar_clic(posicion):

    global seleccionada
    global movimientos_legales
    global promocion_pendiente

    x, y = posicion

    # Si hay una promoción pendiente,
    # solamente se permite elegir una pieza.

    if promocion_pendiente is not None:

        if 375 <= y <= 465 and 175 <= x <= 625:

            for indice, tipo in enumerate(opciones_promocion):

                izquierda = 205 + indice * 100
                derecha = izquierda + 70

                if izquierda <= x <= derecha:

                    completar_promocion(tipo)
                    return

        return

        # Botón reiniciar

    if 840 <= x <= 1065 and 445 <= y <= 500:

        juego.reset()

        seleccionada = None
        movimientos_legales = []
        promocion_pendiente = None

        return

    # Botón deshacer

    if 840 <= x <= 1065 and 520 <= y <= 575:

        juego.undo()

        seleccionada = None
        movimientos_legales = []
        promocion_pendiente = None

        return

    # Ignorar clics fuera del tablero

    if not (0 <= x < ANCHO_TABLERO and 0 <= y < ALTO_TABLERO):
        return

    fila = y // TAM_CASILLA
    columna = x // TAM_CASILLA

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


# -----------------------------
# BUCLE PRINCIPAL
# -----------------------------

def ejecutar_juego():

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

        VENTANA.fill(FONDO)

        dibujar_tablero()
        dibujar_seleccion()
        dibujar_piezas()
        dibujar_interfaz()

        # Mostrar el menú cuando hay promoción pendiente

        dibujar_menu_promocion()

        pygame.display.flip()

        RELOJ.tick(60)

    pygame.quit()

