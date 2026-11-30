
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

from movement import (
    get_pseudo_legal_moves,
    is_inside_board
)


def is_square_attacked(board, square, attacking_color):
    """
    Comprueba si una casilla esta amenazada
    por alguna pieza del color indicado.

    Se utiliza para detectar jaques y validar enroques.
    """

    row, col = square

    if not is_inside_board(row, col):
        return False

  

    pawn_direction = -1 if attacking_color == WHITE else 1

    pawn_row = row - pawn_direction

    for pawn_col in (col - 1, col + 1):

        if is_inside_board(pawn_row, pawn_col):

            piece = board.get_piece(pawn_row, pawn_col)

            if piece == attacking_color + PAWN:
                return True


    knight_offsets = [
        (-2, -1), (-2, 1),
        (-1, -2), (-1, 2),
        (1, -2), (1, 2),
        (2, -1), (2, 1)
    ]

    for dr, dc in knight_offsets:

        new_row = row + dr
        new_col = col + dc

        if is_inside_board(new_row, new_col):

            piece = board.get_piece(new_row, new_col)

            if piece == attacking_color + KNIGHT:
                return True


    for dr in (-1, 0, 1):

        for dc in (-1, 0, 1):

            if dr == 0 and dc == 0:
                continue

            new_row = row + dr
            new_col = col + dc

            if is_inside_board(new_row, new_col):

                piece = board.get_piece(new_row, new_col)

                if piece == attacking_color + KING:
                    return True

  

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

    for dr, dc in directions:

        new_row = row + dr
        new_col = col + dc

        distance = 1

        while is_inside_board(new_row, new_col):

            piece = board.get_piece(new_row, new_col)

            if piece is not None:

                if piece[0] == attacking_color:

                    piece_type = piece[1]

                    if dr == 0 or dc == 0:

                        if piece_type in (ROOK, QUEEN):
                            return True

                    else:

                        if piece_type in (BISHOP, QUEEN):
                            return True

                break

            new_row += dr
            new_col += dc
            distance += 1

    return False




def is_in_check(board, color):
    """
    Comprueba si el rey de un color esta en jaque.
    """

    if color not in (WHITE, BLACK):
        raise ValueError("Color no valido")

    king_position = None

    for row in range(8):

        for col in range(8):

            if board.get_piece(row, col) == color + KING:

                king_position = (row, col)
                break

        if king_position is not None:
            break

    if king_position is None:
        return False

  
    enemy_color = BLACK if color == WHITE else WHITE

    return is_square_attacked(
        board,
        king_position,
        enemy_color
    )



def get_castling_moves(board, start):
    """
    Calcula los enroques que puede realizar el rey.

    Comprueba:
    - Que el rey no se haya movido.
    - Que la torre no se haya movido.
    - Que el camino este libre.
    - Que el rey no este en jaque.
    - Que el rey no atraviese una casilla atacada.
    """

    row, col = start

    king = board.get_piece(row, col)

    if king is None or king[1] != KING:
        return []

    color = king[0]

    if col != 4:
        return []

    if color == WHITE:
        if row != 7:
            return {}
        short_right = "wK"
        long_right = "wQ"

    else:
        if row != 0:
            return {}
        short_right = "bK"
        long_right = "bQ"

    moves = []

    enemy_color = BLACK if color == WHITE else WHITE

    if is_in_check(board, color):
        return moves

    castle_options = [
        {
            "right": short_right,
            "rook_col": 7,
            "path": [5, 6],
            "transit": 5,
            "destination": 6
        },
        {
            "right": long_right,
            "rook_col": 0,
            "path": [1, 2, 3],
            "transit": 3,
            "destination": 2
        }
    ]

    for option in castle_options:

        if not board.castling_rights[option["right"]]:
            continue

        rook = board.get_piece(row, option["rook_col"])

        if rook != color + ROOK:
            continue

        path_is_clear = True

        for path_col in option["path"]:

            if board.get_piece(row, path_col) is not None:
                path_is_clear = False
                break

        if not path_is_clear:
            continue

        transit_position = (row, option["transit"])

        board.apply_move(start, transit_position)

        transit_is_safe = not is_in_check(board, color)

        board.undo_move()

        if not transit_is_safe:
            continue

        moves.append((row, option["destination"]))

    return moves



def get_legal_moves(board, start):
    """
    Devuelve los movimientos legales de una pieza.

    Descarta los movimientos que dejan al propio
    rey en jaque.
    """

    row, col = start

    if not is_inside_board(row, col):
        return []

    piece = board.get_piece(row, col)

    if piece is None:
        return []

    color = piece[0]

    if color != board.current_turn:
        return []

    possible_moves = get_pseudo_legal_moves(board, start)

    if piece[1] == KING:
        possible_moves.extend(get_castling_moves(board, start))

    legal_moves = []

    for destination in possible_moves:

        target = board.get_piece(*destination)

        if target is not None and target[1] == KING:
            continue

        board.apply_move(start, destination)

        king_is_safe = not is_in_check(board, color)

        board.undo_move()

        if king_is_safe:
            legal_moves.append(destination)

    return legal_moves




def has_legal_moves(board, color):
    """
    Comprueba si un jugador tiene al menos
    un movimiento legal.
    """

    if board.current_turn != color:
        return False

    for row in range(8):

        for col in range(8):

            piece = board.get_piece(row, col)

            if piece is not None and piece[0] == color:

                if get_legal_moves(board, (row, col)):
                    return True

    return False




def is_insufficient_material(board):
    """
    Detecta algunas posiciones en las que
    no es posible conseguir jaque mate.

    Casos contemplados:
    - Rey contra rey.
    - Rey y alfil contra rey.
    - Rey y caballo contra rey.
    - Rey y alfil contra rey y alfil
      con alfiles en casillas del mismo color.
    """

    pieces = []

    for row in range(8):

        for col in range(8):

            piece = board.get_piece(row, col)

            if piece is not None and piece[1] != KING:
                pieces.append((piece, row, col))

    if len(pieces) == 0:
        return True

    if len(pieces) == 1:

        if pieces[0][0][1] in (BISHOP, KNIGHT):
            return True

        return False

   
    if len(pieces) == 2:

        if all(piece[0][1] == BISHOP for piece in pieces):

            square_colors = [
                (row + col) % 2
                for piece, row, col in pieces
            ]

            if square_colors[0] == square_colors[1]:
                return True

    return False



def get_claimable_draws(board):
    """
    Devuelve las condiciones de tablas
    que un jugador puede reclamar.

    No significa que la partida termine automaticamente.
    """

    claims = []

    if board.halfmove_clock >= 100:
        claims.append("fifty_move_rule")

    current_position = board.get_position_key()

    repetitions = board.position_history.count(current_position)

    if repetitions >= 3:
        claims.append("threefold_repetition")

    return claims


def get_automatic_draw_reason(board):
    """
    Detecta condiciones de tablas automaticas.
    """

    if board.halfmove_clock >= 150:
        return "seventy_five_move_rule"

    current_position = board.get_position_key()

    repetitions = board.position_history.count(current_position)

    if repetitions >= 5:
        return "fivefold_repetition"

    if is_insufficient_material(board):
        return "insufficient_material"

    return None




def get_game_status(board):
    """
    Determina el estado actual de la partida.

    Estados:
    playing
    check
    checkmate
    stalemate
    draw
    """

    current_color = board.current_turn

    in_check = is_in_check(board, current_color)

    has_moves = has_legal_moves(board, current_color)

    if in_check and not has_moves:

        winner = BLACK if current_color == WHITE else WHITE

        return {
            "status": "checkmate",
            "winner": winner,
            "in_check": True,
            "draw_reason": None,
            "claimable_draws": []
        }

    if not in_check and not has_moves:

        return {
            "status": "stalemate",
            "winner": None,
            "in_check": False,
            "draw_reason": "stalemate",
            "claimable_draws": []
        }

    draw_reason = get_automatic_draw_reason(board)

    if draw_reason is not None:

        return {
            "status": "draw",
            "winner": None,
            "in_check": in_check,
            "draw_reason": draw_reason,
            "claimable_draws": []
        }

    claimable_draws = get_claimable_draws(board)

    if in_check:
        status = "check"
    else:
        status = "playing"

    return {
        "status": status,
        "winner": None,
        "in_check": in_check,
        "draw_reason": None,
        "claimable_draws": claimable_draws
    }
