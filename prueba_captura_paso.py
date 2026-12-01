from board import Board
from rules import get_legal_moves

board = Board()
board.grid = [[None for _ in range(8)] for _ in range(8)]

# Colocamos los reyes
board.grid[7][4] = "wK"
board.grid[0][4] = "bK"

# Colocamos los peones
board.grid[3][4] = "wP"  # Peón blanco en e5
board.grid[1][3] = "bP"  # Peón negro en d7

board.current_turn = "b"
board.en_passant_target = None

# El peón negro avanza dos casillas: d7-d5
board.apply_move((1, 3), (3, 3))

print("Casilla del peón negro:", board.get_piece(3, 3))
print("Casilla objetivo de captura:", board.en_passant_target)

# Comprobamos los movimientos del peón blanco
movimientos = get_legal_moves(board, (3, 4))

print("Movimientos legales del peón blanco:", movimientos)
print("¿Puede capturar al paso?:", (2, 3) in movimientos)

# Ejecutamos la captura al paso
if (2, 3) in movimientos:
    board.apply_move((3, 4), (2, 3))
    print("Peón blanco después de capturar:", board.get_piece(2, 3))
    print("Casilla del peón negro después de capturar:", board.get_piece(3, 3))

# Deshacemos la captura al paso
board.undo_move()

print("\nDespués de deshacer la captura:")
print("Peón blanco:", board.get_piece(3, 4))
print("Peón negro:", board.get_piece(3, 3))
print("Casilla objetivo:", board.en_passant_target)
