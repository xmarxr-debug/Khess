
import pygame
from game import Game


# -----------------------------
# CONFIGURACIÓN
# -----------------------------

pygame.init()

ANCHO = 800
ALTO_TABLERO = 800
ALTO_PANEL = 100
TAM_CASILLA = 100

VENTANA = pygame.display.set_mode((ANCHO, ALTO_TABLERO + ALTO_PANEL))
pygame.display.set_caption("Juego de Ajedrez")

RELOJ = pygame.time.Clock()

BLANCO = (240, 217, 181)
MARRON = (181, 136, 99)
VERDE = (100, 180, 100)
AMARILLO = (240, 220, 70)
NEGRO = (30, 30, 30)
GRIS = (210, 210, 210)
ROJO = (200, 70, 70)

FUENTE_PIEZAS = pygame.font.SysFont("segoeuisymbol", 76)
FUENTE = pygame.font.SysFont("arial", 25)
FUENTE_PEQUENA = pygame.font.SysFont("arial", 18)


# Símbolos de las piezas
SIMBOLOS = {
    "wK": "♔",
    "wQ": "♕",
    "wR": "♖",
    "wB": "♗",
    "wN": "♘",
    "wP": "♙",
    "bK": "♚",
    "bQ": "♛",
    "bR": "♜",
    "bB": "♝",
    "bN": "♞",
    "bP": "♟"
}


# -----------------------------
# ESTADO DE LA INTERFAZ
# -----------------------------

juego = Game()
seleccionada = None
movimientos_legales = []


# -----------------------------
# DIBUJAR TABLERO
# -----------------------------

def dibujar_tablero():
    for fila in range(8):
        for columna in range(8):

            color = BLANCO if (fila + columna) % 2 == 0 else MARRON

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

                imagen = FUENTE_PIEZAS.render(
                    simbolo,
                    True,
                    NEGRO
                )

                rectangulo = imagen.get_rect(
                    center=(
                        columna * TAM_CASILLA + TAM_CASILLA // 2,
                        fila * TAM_CASILLA + TAM_CASILLA // 2
                    )
                )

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
# PANEL INFERIOR
# -----------------------------

def dibujar_interfaz():
    pygame.draw.rect(
        VENTANA,
        GRIS,
        (0, ALTO_TABLERO, ANCHO, ALTO_PANEL)
    )

    turno = juego.get_turn()

    nombre_turno = "Blancas" if turno == "w" else "Negras"

    texto_turno = FUENTE.render(
        "Turno: " + nombre_turno,
        True,
        NEGRO
    )

    VENTANA.blit(texto_turno, (30, 815))

    estado = juego.get_status()
    mensaje = ""

    if estado["status"] == "check":
        mensaje = "Jaque"

    elif estado["status"] == "checkmate":
        ganador = "Blancas" if estado["winner"] == "w" else "Negras"
        mensaje = "Jaque mate. Ganan " + ganador

    elif estado["status"] == "stalemate":
        mensaje = "Tablas por ahogado"

    elif estado["status"] == "draw":
        mensaje = "Partida en tablas"

    if mensaje:
        texto_estado = FUENTE_PEQUENA.render(
            mensaje,
            True,
            ROJO
        )
        VENTANA.blit(texto_estado, (30, 855))

    # Botón reiniciar
    pygame.draw.rect(
        VENTANA,
        (100, 160, 100),
        (490, 820, 130, 50),
        border_radius=8
    )

    texto_reiniciar = FUENTE.render(
        "Reiniciar",
        True,
        NEGRO
    )

    VENTANA.blit(texto_reiniciar, (505, 830))

    # Botón deshacer
    pygame.draw.rect(
        VENTANA,
        (180, 180, 180),
        (650, 820, 120, 50),
        border_radius=8
    )

    texto_deshacer = FUENTE.render(
        "Deshacer",
        True,
        NEGRO
    )

    VENTANA.blit(texto_deshacer, (655, 830))


# -----------------------------
# SELECCIONAR Y MOVER PIEZAS
# -----------------------------

def manejar_clic(posicion):
    global seleccionada, movimientos_legales

    x, y = posicion

    # Botón reiniciar
    if y >= ALTO_TABLERO and 490 <= x <= 620:
        juego.reset()
        seleccionada = None
        movimientos_legales = []
        return

    # Botón deshacer
    if y >= ALTO_TABLERO and 650 <= x <= 770:
        juego.undo()
        seleccionada = None
        movimientos_legales = []
        return

    # Ignorar clics fuera del tablero
    if y >= ALTO_TABLERO:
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
                movimientos_legales = juego.get_legal_moves(casilla)

        return

    # Mover si el destino es legal
    if casilla in movimientos_legales:

        juego.make_move(seleccionada, casilla)

        seleccionada = None
        movimientos_legales = []
        return

    # Cambiar la selección a otra pieza propia
    if pieza is not None and pieza[0] == juego.get_turn():

        seleccionada = casilla
        movimientos_legales = juego.get_legal_moves(casilla)

    else:
        seleccionada = None
        movimientos_legales = []


# -----------------------------
# BUCLE PRINCIPAL
# -----------------------------

def ejecutar_juego():
    global seleccionada, movimientos_legales

    ejecutando = True

    while ejecutando:

        for evento in pygame.event.get():

            if evento.type == pygame.QUIT:
                ejecutando = False

            elif evento.type == pygame.MOUSEBUTTONDOWN:
                if evento.button == 1:
                    manejar_clic(evento.pos)

        dibujar_tablero()
        dibujar_seleccion()
        dibujar_piezas()
        dibujar_interfaz()

        pygame.display.flip()
        RELOJ.tick(60)

    pygame.quit()
