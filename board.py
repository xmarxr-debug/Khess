

import copy

from pieces import (
    WHITE,
    BLACK,
    KING,
    QUEEN,
    ROOK,
    PAWN,
    KNIGHT,
    BISHOP,
    create_piece
)


class Board:

    def __init__(self):
        """
        Inicializa un tablero nuevo.
        """
        self.reset()

    def reset(self):
        """
        Crea el tablero inicial con sus 32 piezas.
        """

   
        self.grid = [[None for _ in range(8)] for _ in range(8)]

    
        self.current_turn = WHITE

  
        self.move_history = []

        self._undo_stack = []

        self.castling_rights = {
            "wK": True,
            "wQ": True,
            "bK": True,
            "bQ": True
        }

        self.en_passant_target = None

        self.halfmove_clock = 0

        self.fullmove_number = 1

        self.position_history = []

        self._setup_pieces()
        self.position_history.append(self.get_position_key())

    def _setup_pieces(self):
        """
        Coloca todas las piezas en sus posiciones iniciales.
        """

        back_row = [
            ROOK, KNIGHT, BISHOP, QUEEN,
            KING, BISHOP, KNIGHT, ROOK
        ]

        for col in range(8):
            self.grid[0][col] = create_piece(BLACK, back_row[col])
            self.grid[1][col] = create_piece(BLACK, PAWN)

        for col in range(8):
            self.grid[6][col] = create_piece(WHITE, PAWN)
            self.grid[7][col] = create_piece(WHITE, back_row[col])

    def get_piece(self, row, col):
        """
        Devuelve la pieza de una casilla.
        Si esta vacia, devuelve None.
        """

        if not self._is_valid_position((row, col)):
            raise ValueError("Posicion fuera del tablero")

        return self.grid[row][col]

    def _is_valid_position(self, position):
        """
        Comprueba que una coordenada pertenezca al tablero.
        """

        if not isinstance(position, (tuple, list)):
            return False

        if len(position) != 2:
            return False

        row, col = position

        return (
            isinstance(row, int)
            and not isinstance(row, bool)
            and isinstance(col, int)
            and not isinstance(col, bool)
            and 0 <= row < 8
            and 0 <= col < 8
        )

    def apply_move(self, start, end, promotion=None):
        """
        Ejecuta un movimiento previamente validado.

        start y end son coordenadas (fila, columna).

        promotion puede ser:
        "Q" = Reina
        "R" = Torre
        "B" = Alfil
        "N" = Caballo
        """

        if not self._is_valid_position(start):
            raise ValueError("Posicion inicial no valida")

        if not self._is_valid_position(end):
            raise ValueError("Posicion final no valida")

        start = tuple(start)
        end = tuple(end)

        if start == end:
            raise ValueError("El movimiento debe cambiar de casilla")

        start_row, start_col = start
        end_row, end_col = end

        piece = self.get_piece(start_row, start_col)

        if piece is None:
            raise ValueError("No hay ninguna pieza en la casilla inicial")

        if piece[0] != self.current_turn:
            raise ValueError("No es el turno de esa pieza")

        target = self.get_piece(end_row, end_col)

        if target is not None and target[0] == piece[0]:
            raise ValueError("No puedes capturar una pieza propia")

        if promotion is not None:
            if promotion not in (QUEEN, ROOK, BISHOP, KNIGHT):
                raise ValueError("Promocion no valida")

        if piece[1] == PAWN:
            promotion_row = 0 if piece[0] == WHITE else 7

            if end_row == promotion_row:
                if promotion is None:
                    promotion = QUEEN
            elif promotion is not None:
                raise ValueError("El peon no puede promocionar aqui")

        elif promotion is not None:
            raise ValueError("Solo los peones pueden promocionar")

        previous_state = {
            "grid": copy.deepcopy(self.grid),
            "current_turn": self.current_turn,
            "castling_rights": self.castling_rights.copy(),
            "en_passant_target": self.en_passant_target,
            "halfmove_clock": self.halfmove_clock,
            "fullmove_number": self.fullmove_number,
            "position_history": self.position_history.copy()
        }

        is_castling = (
            piece[1] == KING
            and start_row == end_row
            and abs(end_col - start_col) == 2
        )

        is_en_passant = (
            piece[1] == PAWN
            and self.en_passant_target == end
            and start_col != end_col
            and target is None
        )

        captured_position = end

        if is_en_passant:
            captured_position = (start_row, end_col)

        captured = self.get_piece(*captured_position)

        move = {
            "start": start,
            "end": end,
            "piece": piece,
            "captured": captured,
            "promotion": None,
            "en_passant": is_en_passant,
            "castling": is_castling,
            "captured_position": captured_position
        }

        self._undo_stack.append(previous_state)

        self.grid[start_row][start_col] = None
        self.grid[end_row][end_col] = piece

        if is_en_passant:
            captured_row, captured_col = captured_position
            self.grid[captured_row][captured_col] = None

        if is_castling:
            if end_col == 6:
                rook_start = (start_row, 7)
                rook_end = (start_row, 5)
            else:
                rook_start = (start_row, 0)
                rook_end = (start_row, 3)

            rook = self.get_piece(*rook_start)

            self.grid[rook_start[0]][rook_start[1]] = None
            self.grid[rook_end[0]][rook_end[1]] = rook

        if promotion is not None:
            self.grid[end_row][end_col] = create_piece(piece[0], promotion)
            move["promotion"] = self.grid[end_row][end_col]

        self._update_castling_rights(start, end, piece, captured, captured_position)

        self.en_passant_target = None

        if piece[1] == PAWN and abs(end_row - start_row) == 2:
            self.en_passant_target = (
                (start_row + end_row) // 2,
                start_col
            )

        if piece[1] == PAWN or captured is not None:
            self.halfmove_clock = 0
        else:
            self.halfmove_clock += 1

        if self.current_turn == BLACK:
            self.fullmove_number += 1

        self.current_turn = BLACK if self.current_turn == WHITE else WHITE

        self.move_history.append(move)
        self.position_history.append(self.get_position_key())

        return move

    def _update_castling_rights(
        self, start, end, piece, captured, captured_position
    ):
        """
        Actualiza los derechos de enroque cuando un rey
        o una torre se mueve, o cuando una torre es capturada.
        """

        if piece == "wK":
            self.castling_rights["wK"] = False
            self.castling_rights["wQ"] = False

        elif piece == "bK":
            self.castling_rights["bK"] = False
            self.castling_rights["bQ"] = False

        if piece == "wR":
            if start == (7, 0):
                self.castling_rights["wQ"] = False
            elif start == (7, 7):
                self.castling_rights["wK"] = False

        elif piece == "bR":
            if start == (0, 0):
                self.castling_rights["bQ"] = False
            elif start == (0, 7):
                self.castling_rights["bK"] = False

        if captured == "wR":
            if captured_position == (7, 0):
                self.castling_rights["wQ"] = False
            elif captured_position == (7, 7):
                self.castling_rights["wK"] = False

        elif captured == "bR":
            if captured_position == (0, 0):
                self.castling_rights["bQ"] = False
            elif captured_position == (0, 7):
                self.castling_rights["bK"] = False

    def get_position_key(self):
        """
        Genera una representacion de la posicion actual.
        Se utilizara posteriormente para detectar repeticiones.
        """

        board_position = tuple(
            tuple(row) for row in self.grid
        )

        castling = tuple(
            sorted(
                key for key, value in self.castling_rights.items()
                if value
            )
        )

        return (
            board_position,
            self.current_turn,
            castling,
            self.en_passant_target
        )

    def undo_move(self):
        """
        Deshace el ultimo movimiento y restaura el estado anterior.
        """

        if not self.move_history:
            return False

        previous_state = self._undo_stack.pop()

        self.grid = previous_state["grid"]
        self.current_turn = previous_state["current_turn"]
        self.castling_rights = previous_state["castling_rights"]
        self.en_passant_target = previous_state["en_passant_target"]
        self.halfmove_clock = previous_state["halfmove_clock"]
        self.fullmove_number = previous_state["fullmove_number"]
        self.position_history = previous_state["position_history"]

        self.move_history.pop()

        return True

    def display(self):
        """
        Muestra el tablero en la terminal.
        """

        print("\n  a  b  c  d  e  f  g  h")

        for row in range(8):
            print(8 - row, end=" ")

            for col in range(8):
                piece = self.grid[row][col]

                if piece is None:
                    print("--", end=" ")
                else:
                    print(piece, end=" ")

            print(8 - row)

        print("  a  b  c  d  e  f  g  h\n")
