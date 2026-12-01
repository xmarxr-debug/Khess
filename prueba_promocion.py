from board import Board

board = Board()
board.grid = [[None for _ in range(8)] for _ in range(8)]

# Colocamos los reyes
board.grid[7][4] = "wK"
board.grid[0][4] = "bK"

# Peón blanco a una casilla de promocionar
board.grid[1][0] = "wP"

board.current_turn = "w"

print("Antes del movimiento:", board.get_piece(1, 0))

# El peón avanza de a7 a a8
board.apply_move((1, 0), (0, 0))

print("Después del movimiento:", board.get_piece(0, 0))
print("Turno actual:", board.current_turn)
