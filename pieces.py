

WHITE = "w"
BLACK = "b"

KING = "K"
QUEEN = "Q"
ROOK = "R"
BISHOP = "B"
KNIGHT = "N"
PAWN = "P"

PIECE_TYPES = (
    KING,
    QUEEN,
    ROOK,
    BISHOP,
    KNIGHT,
    PAWN
)


COLORS = (WHITE, BLACK)


def create_piece(color, piece_type):
    """
    Crea el identificador de una pieza.

    Ejemplos:
    create_piece("w", "K") -> "wK"
    create_piece("b", "P") -> "bP"
    """

    if color not in COLORS:
        raise ValueError("Color no valido")

    if piece_type not in PIECE_TYPES:
        raise ValueError("Tipo de pieza no valido")

    return color + piece_type


def is_valid_piece(piece):
    """
    Comprueba si un identificador de pieza es valido.
    """

    if not isinstance(piece, str):
        return False

    if len(piece) != 2:
        return False

    return piece[0] in COLORS and piece[1] in PIECE_TYPES


def get_piece_color(piece):
    """
    Devuelve el color de una pieza.
    """

    if not is_valid_piece(piece):
        raise ValueError("Pieza no valida")

    return piece[0]


def get_piece_type(piece):
    """
    Devuelve el tipo de una pieza.
    """

    if not is_valid_piece(piece):
        raise ValueError("Pieza no valida")

    return piece[1]
