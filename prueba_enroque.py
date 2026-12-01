from board import Board
from rules import get_legal_moves

def preparar_tablero():
    board = Board()
    board.grid = [[None for _ in range(8)] for _ in range(8)]

    board.grid[7][4] = "wK"
    board.grid[0][4] = "bK"
    board.grid[7][0] = "wR"
    board.grid[7][7] = "wR"

    board.castling_rights = {
        "wK": True,
        "wQ": True,
        "bK": False,
        "bQ": False
    }

    board.current_turn = "w"
    board.en_passant_target = None
    return board

board = preparar_tablero()
movimientos = get_legal_moves(board, (7, 4))

print("Movimientos legales del rey:", movimientos)
print("¿Enroque corto disponible?:", (7, 6) in movimientos)
print("¿Enroque largo disponible?:", (7, 2) in movimientos)

if (7, 6) in movimientos:
    board.apply_move((7, 4), (7, 6))
    print("\nDespués del enroque corto:")
    print("Rey:", board.get_piece(7, 6))
    print("Torre:", board.get_piece(7, 5))
