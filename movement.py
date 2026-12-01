
from pieces import (
    WHITE,
    BLACK,
    KING,
    QUEEN,
    ROOK,
    BISHOP,
    KNIGHT,
    PAWN
)


def is_inside_board(row, col):
    """
    Comprueba si una posicion esta dentro del tablero.
    """

    return 0 <= row < 8 and 0 <= col < 8


def get_pseudo_legal_moves(board, start):
    """
    Obtiene los movimientos posibles de una pieza.

    No comprueba si el movimiento deja al rey en jaque.
    Esa comprobacion corresponde a rules.py.
    """

    row, col = start

    if not is_inside_board(row, col):
        return []

    piece = board.get_piece(row, col)

    if piece is None:
        return []

    color = piece[0]
    piece_type = piece[1]

    if color not in (WHITE, BLACK):
        return []

    if piece_type == PAWN:
        return get_pawn_moves(board, start)

    elif piece_type == KNIGHT:
        return get_knight_moves(board, start)

    elif piece_type == KING:
        return get_king_moves(board, start)

    elif piece_type == ROOK:
        return get_rook_moves(board, start)

    elif piece_type == BISHOP:
        return get_bishop_moves(board, start)

    elif piece_type == QUEEN:
        return get_queen_moves(board, start)

    return []


def get_pawn_moves(board, start):
    """
    Calcula los movimientos posibles de un peon.
    """

    row, col = start
    piece = board.get_piece(row, col)

    color = piece[0]

    direction = -1 if color == WHITE else 1
    initial_row = 6 if color == WHITE else 1

    moves = []

    next_row = row + direction

    if is_inside_board(next_row, col):

        if board.get_piece(next_row, col) is None:

            moves.append((next_row, col))

            double_row = row + (2 * direction)

            if row == initial_row:
                if board.get_piece(double_row, col) is None:
                    moves.append((double_row, col))

    for col_offset in (-1, 1):

        new_row = row + direction
        new_col = col + col_offset

        if is_inside_board(new_row, new_col):

            target = board.get_piece(new_row, new_col)

            if target is not None and target[0] != color:
                moves.append((new_row, new_col))

    en_passant_target = board.en_passant_target

    if en_passant_target is not None:

        target_row, target_col = en_passant_target

        if (
            target_row == row + direction
            and abs(target_col - col) == 1
        ):

            captured_pawn = board.get_piece(row, target_col)

            if (
                captured_pawn is not None
                and captured_pawn[0] != color
                and captured_pawn[1] == PAWN
            ):
                moves.append(en_passant_target)

    return moves


def get_knight_moves(board, start):
    """
    Calcula los movimientos posibles del caballo.
    """

    row, col = start
    piece = board.get_piece(row, col)

    color = piece[0]

    offsets = [
        (-2, -1),
        (-2, 1),
        (-1, -2),
        (-1, 2),
        (1, -2),
        (1, 2),
        (2, -1),
        (2, 1)
    ]

    moves = []

    for row_offset, col_offset in offsets:

        new_row = row + row_offset
        new_col = col + col_offset

        if is_inside_board(new_row, new_col):

            target = board.get_piece(new_row, new_col)

            if target is None or target[0] != color:
                moves.append((new_row, new_col))

    return moves


def get_king_moves(board, start):
    """
    Calcula los movimientos posibles del rey.
    """

    row, col = start
    piece = board.get_piece(row, col)

    color = piece[0]

    moves = []

    for row_offset in (-1, 0, 1):

        for col_offset in (-1, 0, 1):

            if row_offset == 0 and col_offset == 0:
                continue

            new_row = row + row_offset
            new_col = col + col_offset

            if is_inside_board(new_row, new_col):

                target = board.get_piece(new_row, new_col)

                if target is None or target[0] != color:
                    moves.append((new_row, new_col))

    return moves


def get_sliding_moves(board, start, directions):
    """
    Calcula los movimientos de piezas que se desplazan
    en linea recta hasta encontrar un obstaculo.

    Se utiliza para torres, alfiles y reinas.
    """

    row, col = start
    piece = board.get_piece(row, col)

    if piece is None:
        return []

    color = piece[0]
    moves = []

    for row_direction, col_direction in directions:

        new_row = row + row_direction
        new_col = col + col_direction

        while is_inside_board(new_row, new_col):

            target = board.get_piece(new_row, new_col)

            if target is None:

                moves.append((new_row, new_col))

            else:

                if target[0] != color:
                    moves.append((new_row, new_col))

                break

            new_row += row_direction
            new_col += col_direction

    return moves


def get_sliding_attacks(board, start, directions):
    """
    Calcula las casillas atacadas por torres,
    alfiles y reinas.

    Incluye la primera casilla ocupada, incluso
    cuando contiene una pieza del mismo color.
    """

    row, col = start
    piece = board.get_piece(row, col)

    if piece is None:
        return []

    attacks = []

    for row_direction, col_direction in directions:

        new_row = row + row_direction
        new_col = col + col_direction

        while is_inside_board(new_row, new_col):

            attacks.append((new_row, new_col))

            target = board.get_piece(new_row, new_col)

            if target is not None:
                break

            new_row += row_direction
            new_col += col_direction

    return attacks


def get_rook_moves(board, start):
    """
    Calcula los movimientos de la torre.
    """

    directions = [
        (-1, 0),
        (1, 0),
        (0, -1),
        (0, 1)
    ]

    return get_sliding_moves(board, start, directions)


def get_bishop_moves(board, start):
    """
    Calcula los movimientos del alfil.
    """

    directions = [
        (-1, -1),
        (-1, 1),
        (1, -1),
        (1, 1)
    ]

    return get_sliding_moves(board, start, directions)


def get_queen_moves(board, start):
    """
    Calcula los movimientos de la reina.
    """

    directions = [
        (-1, 0),
        (1, 0),
        (0, -1),
        (0, 1),
        (-1, -1),
        (-1, 1),
        (1, -1),
        (1, 1)
    ]

    return get_sliding_moves(board, start, directions)


def get_piece_attacks(board, start):
    """
    Devuelve las casillas atacadas por una pieza.

    Es diferente de los movimientos posibles:
    los peones atacan en diagonal incluso cuando
    esas casillas estan vacias.

    Las piezas deslizantes tambien atacan la primera
    casilla ocupada por una pieza propia o enemiga.
    """

    row, col = start

    if not is_inside_board(row, col):
        return []

    piece = board.get_piece(row, col)

    if piece is None:
        return []

    piece_type = piece[1]

    if piece_type == PAWN:

        color = piece[0]
        direction = -1 if color == WHITE else 1

        attacks = []

        for col_offset in (-1, 1):

            new_row = row + direction
            new_col = col + col_offset

            if is_inside_board(new_row, new_col):
                attacks.append((new_row, new_col))

        return attacks

    if piece_type == KNIGHT:

        offsets = [
            (-2, -1),
            (-2, 1),
            (-1, -2),
            (-1, 2),
            (1, -2),
            (1, 2),
            (2, -1),
            (2, 1)
        ]

        return [
            (row + dr, col + dc)
            for dr, dc in offsets
            if is_inside_board(row + dr, col + dc)
        ]

    if piece_type == KING:

        attacks = []

        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):

                if dr == 0 and dc == 0:
                    continue

                new_row = row + dr
                new_col = col + dc

                if is_inside_board(new_row, new_col):
                    attacks.append((new_row, new_col))

        return attacks

    if piece_type == ROOK:

        directions = [
            (-1, 0),
            (1, 0),
            (0, -1),
            (0, 1)
        ]

        return get_sliding_attacks(board, start, directions)

    if piece_type == BISHOP:

        directions = [
            (-1, -1),
            (-1, 1),
            (1, -1),
            (1, 1)
        ]

        return get_sliding_attacks(board, start, directions)

    if piece_type == QUEEN:

        directions = [
            (-1, 0),
            (1, 0),
            (0, -1),
            (0, 1),
            (-1, -1),
            (-1, 1),
            (1, -1),
            (1, 1)
        ]

        return get_sliding_attacks(board, start, directions)

    return []
