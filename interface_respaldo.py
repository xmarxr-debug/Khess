
import pygame

pygame.init()


ANCHO = 800
ALTO = 900
TAM_CASILLA = 100


BLANCO = (240, 217, 181)
MARRON = (181, 136, 99)
AMARILLO = (255, 230, 0)
VERDE = (80, 180, 80)
NEGRO = (20, 20, 20)
GRIS = (180, 180, 180)


pantalla = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("Juego de Ajedrez")


fuente_piezas = pygame.font.SysFont("segoeuisymbol", 75)
fuente_texto = pygame.font.SysFont("Arial", 28)


seleccionada = None
turno = "Blancas"


tablero = [
    ["♜", "♞", "♝", "♛", "♚", "♝", "♞", "♜"],
    ["♟", "♟", "♟", "♟", "♟", "♟", "♟", "♟"],
    [None, None, None, None, None, None, None, None],
    [None, None, None, None, None, None, None, None],
    [None, None, None, None, None, None, None, None],
    [None, None, None, None, None, None, None, None],
    ["♙", "♙", "♙", "♙", "♙", "♙", "♙", "♙"],
    ["♖", "♘", "♗", "♕", "♔", "♗", "♘", "♖"]
]

tablero_inicial = [fila.copy() for fila in tablero]



def dibujar_tablero():

    for fila in range(8):
        for columna in range(8):

            if (fila + columna) % 2 == 0:
                color = BLANCO
            else:
                color = MARRON

            pygame.draw.rect(
                pantalla,
                color,
                (
                    columna * TAM_CASILLA,
                    fila * TAM_CASILLA,
                    TAM_CASILLA,
                    TAM_CASILLA
                )
            )



def dibujar_movimientos():

    if seleccionada is None:
        return

    fila, columna = seleccionada

    
    for df in [-1, 0, 1]:
        for dc in [-1, 0, 1]:

            nueva_fila = fila + df
            nueva_columna = columna + dc

            if 0 <= nueva_fila < 8 and 0 <= nueva_columna < 8:

                if tablero[nueva_fila][nueva_columna] is None:

                    centro_x = nueva_columna * TAM_CASILLA + 50
                    centro_y = nueva_fila * TAM_CASILLA + 50

                    pygame.draw.circle(
                        pantalla,
                        VERDE,
                        (centro_x, centro_y),
                        12
                    )



def dibujar_piezas():

    for fila in range(8):
        for columna in range(8):

            pieza = tablero[fila][columna]

            if pieza is not None:

                imagen = fuente_piezas.render(
                    pieza,
                    True,
                    NEGRO
                )

                rectangulo = imagen.get_rect(
                    center=(
                        columna * TAM_CASILLA + 50,
                        fila * TAM_CASILLA + 50
                    )
                )

                pantalla.blit(imagen, rectangulo)



def dibujar_seleccion():

    if seleccionada is not None:

        fila, columna = seleccionada

        pygame.draw.rect(
            pantalla,
            AMARILLO,
            (
                columna * TAM_CASILLA,
                fila * TAM_CASILLA,
                TAM_CASILLA,
                TAM_CASILLA
            ),
            5
        )



def dibujar_interfaz():

    pygame.draw.rect(pantalla, GRIS, (0, 800, 800, 100))

    texto_turno = fuente_texto.render(
        "Turno: " + turno,
        True,
        NEGRO
    )

    pantalla.blit(texto_turno, (30, 830))

    
    pygame.draw.rect(pantalla, (80, 140, 220), (400, 820, 160, 55))

    texto_reiniciar = fuente_texto.render(
        "Reiniciar",
        True,
        (255, 255, 255)
    )

    pantalla.blit(texto_reiniciar, (420, 832))

    
    pygame.draw.rect(pantalla, (100, 100, 100), (600, 820, 160, 55))

    texto_deshacer = fuente_texto.render(
        "Deshacer",
        True,
        (255, 255, 255)
    )

    pantalla.blit(texto_deshacer, (620, 832))



def seleccionar_pieza(posicion_mouse):

    global seleccionada

    x, y = posicion_mouse

    columna = x // TAM_CASILLA
    fila = y // TAM_CASILLA

    if 0 <= fila < 8 and 0 <= columna < 8:

        if tablero[fila][columna] is not None:
            seleccionada = (fila, columna)
        else:
            seleccionada = None



def reiniciar():

    global tablero, seleccionada, turno

    tablero = [fila.copy() for fila in tablero_inicial]

    seleccionada = None
    turno = "Blancas"



ejecutando = True

while ejecutando:

    for evento in pygame.event.get():

        if evento.type == pygame.QUIT:
            ejecutando = False

        if evento.type == pygame.MOUSEBUTTONDOWN:

            if evento.button == 1:

                x, y = evento.pos

                
                if 820 <= y <= 875 and 400 <= x <= 560:
                    reiniciar()

                
                elif y < 800:
                    seleccionar_pieza(evento.pos)

    
    pantalla.fill(NEGRO)

    dibujar_tablero()
    dibujar_movimientos()
    dibujar_seleccion()
    dibujar_piezas()
    dibujar_interfaz()

    pygame.display.flip()


pygame.quit()
