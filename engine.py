"""
engine.py
Implements a minimax search with alpha-beta pruning and a simple transposition table.
Evaluation: material + center control + mobility + simple king safety
"""
import math
import time
from board import Board, Move

PIECE_VALUES = {
    'P': 100, 'N': 320, 'B': 330, 'R': 500, 'Q': 900, 'K': 20000,
    'p': -100, 'n': -320, 'b': -330, 'r': -500, 'q': -900, 'k': -20000
}

CENTER_SQUARES = [(3,3),(3,4),(4,3),(4,4)]

class ChessEngine:
    def __init__(self):
        self.transposition = {}
        self.nodes = 0

    def evaluate(self, board: Board):
        # material + center control + mobility + king safety
        material = 0
        center = 0
        for r in range(8):
            for c in range(8):
                piece = board.state[r][c]
                if not piece:
                    continue
                material += PIECE_VALUES.get(piece,0)
                # center control
                if (r,c) in CENTER_SQUARES:
                    center += 10 if piece.isupper() else -10
        # mobility
        my_moves = len(board.generate_pseudo_legal_moves(board.white_to_move))
        # Note: mobility sign relative to side to move; we want from white's perspective
        mobility = my_moves if board.white_to_move else -my_moves

        score = material + center + mobility
        return score

    def find_best_move(self, board: Board, depth=3):
        self.transposition.clear()
        self.nodes = 0
        start = time.time()
        best_move = None
        best_score = -math.inf if board.white_to_move else math.inf
        alpha = -math.inf
        beta = math.inf

        moves = board.generate_legal_moves()
        # move ordering: captures first (simple)
        moves.sort(key=lambda m: 0 if not m.captured else 1, reverse=True)

        for mv in moves:
            board.make_move(mv)
            score = self._alphabeta(board, depth-1, alpha, beta, not board.white_to_move)
            board.undo_move()
            print(f"Considered move {mv} -> score {score}")
            if board.white_to_move:
                # originally white to move: maximize
                if score > best_score:
                    best_score = score
                    best_move = mv
                alpha = max(alpha, score)
            else:
                if score < best_score:
                    best_score = score
                    best_move = mv
                beta = min(beta, score)
        end = time.time()
        print(f"Search nodes: {self.nodes}, time: {end-start:.2f}s")
        return best_move, best_score

    def _alphabeta(self, board: Board, depth, alpha, beta, maximizing_player):
        self.nodes += 1
        key = (board.fen(), depth, maximizing_player)
        if key in self.transposition:
            return self.transposition[key]

        is_over, result = board.game_over()
        if is_over:
            if result[0] == 'checkmate':
                # if side to move is checkmated, that's bad for that side
                val = -99999 if board.white_to_move else 99999
                self.transposition[key] = val
                return val
            else:
                self.transposition[key] = 0
                return 0

        if depth == 0:
            val = self.evaluate(board)
            self.transposition[key] = val
            return val

        moves = board.generate_legal_moves()
        # simple ordering: captures first
        moves.sort(key=lambda m: 0 if not m.captured else 1, reverse=True)

        if maximizing_player:
            value = -math.inf
            for mv in moves:
                board.make_move(mv)
                score = self._alphabeta(board, depth-1, alpha, beta, False)
                board.undo_move()
                value = max(value, score)
                alpha = max(alpha, value)
                if alpha >= beta:
                    break
            self.transposition[key] = value
            return value
        else:
            value = math.inf
            for mv in moves:
                board.make_move(mv)
                score = self._alphabeta(board, depth-1, alpha, beta, True)
                board.undo_move()
                value = min(value, score)
                beta = min(beta, value)
                if alpha >= beta:
                    break
            self.transposition[key] = value
            return value
