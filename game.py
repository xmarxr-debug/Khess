
from board import Board
from rules import get_legal_moves, get_game_status


class Game:
    """
    Controla el desarrollo de una partida de ajedrez.
    """

    def __init__(self):
        self.board = Board()

    def get_piece(self, row, col):
        """
        Devuelve la pieza que se encuentra en una casilla.
        """
        return self.board.get_piece(row, col)

    def get_legal_moves(self, start):
        """
        Devuelve los movimientos legales de una pieza.
        """
        return get_legal_moves(self.board, start)

    def make_move(self, start, end, promotion=None):
        """
        Realiza un movimiento si es legal.
        """

        legal_moves = self.get_legal_moves(start)

        if end not in legal_moves:
            return False

        self.board.apply_move(start, end, promotion)

        return True

    def undo(self):
        """
        Deshace el último movimiento.
        """
        return self.board.undo_move()

    def reset(self):
        """
        Reinicia la partida.
        """
        self.board.reset()

    def get_status(self):
        """
        Devuelve el estado actual de la partida.
        """
        return get_game_status(self.board)

    def get_turn(self):
        """
        Devuelve el color al que le toca jugar.
        """
        return self.board.current_turn

    def get_history(self):
        """
        Devuelve el historial de movimientos.
        """
        return self.board.move_history
