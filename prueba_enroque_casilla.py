from board import Board
from rules import get_legal_moves, is_in_check

board = Board()
board.grid = [[None for _ in range(8)] for _ in range(8)]

board.grid[7][4] = "wK"
board.grid[0][0] = "bK"
board.grid[7][0] = "wR"
board.grid[7][7] = "wR"

# Torre negra ataca f1 desde f8
board.grid[0][5] = "bR"

board.castling_rights = {
    "wK": True,
    "wQ": True,
    "bK": False,
    "bQ": False
}

board.current_turn = "w"
board.en_passant_target = None

print("¿El rey blanco está en jaque?:", is_in_check(board, "w"))

movimientos = get_legal_moves(board, (7, 4))

print("Movimientos legales del rey:", movimientos)
print("¿Enroque corto permitido?:", (7, 6) in movimientos)
print("¿Enroque largo permitido?:", (7, 2) in movimientos)
