import pygame
import interface

juego = interface.juego

juego.reset()

# Limpiar el tablero
for fila in range(8):
    for columna in range(8):
        juego.board.grid[fila][columna] = None

# Colocar los dos reyes y un peon blanco
juego.board.grid[7][4] = "wK"
juego.board.grid[0][4] = "bK"
juego.board.grid[1][0] = "wP"

juego.board.current_turn = "w"
juego.board.move_history = []
juego.board._undo_stack = []
juego.board.position_history = [
    juego.board.get_position_key()
]

# Preparar la promocion
interface.promocion_pendiente = (
    (1, 0),
    (0, 0),
    "wP"
)

pygame.display.set_caption("Prueba de promocion")

ejecutando = True

while ejecutando:

    for evento in pygame.event.get():

        if evento.type == pygame.QUIT:
            ejecutando = False

        elif evento.type == pygame.MOUSEBUTTONDOWN:

            if evento.button == 1:
                interface.manejar_clic(evento.pos)

    interface.VENTANA.fill((240, 240, 240))

    interface.dibujar_menu_promocion()

    pygame.display.flip()

pygame.quit()

print("Pieza promocionada:", juego.get_piece(0, 0))
