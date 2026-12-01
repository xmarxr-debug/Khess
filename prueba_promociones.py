from board import Board

for pieza in ["Q", "R", "B", "N"]:
    board = Board()
    board.grid = [[None for _ in range(8)] for _ in range(8)]

    board.grid[7][4] = "wK"
    board.grid[0][4] = "bK"
    board.grid[1][0] = "wP"
    board.current_turn = "w"

    board.apply_move((1, 0), (0, 0), promotion=pieza)

    print("Promoción solicitada:", pieza)
    print("Resultado:", board.get_piece(0, 0))
    print("---")
