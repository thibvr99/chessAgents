"""
board.py
Board representation and move generation. Simple chess rules sufficient for playing and AI evaluation.
Implements move generation for all pieces, move making/undo, legal move filtering (no leaving king in check), basic check detection.
Note: This is a compact educational implementation and omits en-passant and castling for simplicity.
"""
from copy import deepcopy

class Move:
    def __init__(self, from_row, from_col, to_row, to_col, piece, captured=None, promotion=None):
        self.from_row = from_row
        self.from_col = from_col
        self.to_row = to_row
        self.to_col = to_col
        self.piece = piece
        self.captured = captured
        self.promotion = promotion

    def __repr__(self):
        promo = f"={self.promotion}" if self.promotion else ""
        return f"{self.piece}@({self.from_row},{self.from_col})->({self.to_row},{self.to_col}){promo}"

class Board:
    def __init__(self):
        self.reset()

    def reset(self):
        # 8x8 array, row 0 is top (black's back rank)
        self.state = [
            list('rnbqkbnr'),
            list('pppppppp'),
            [None]*8,
            [None]*8,
            [None]*8,
            [None]*8,
            list('PPPPPPPP'),
            list('RNBQKBNR')
        ]
        self.white_to_move = True
        self.move_stack = []

    def in_bounds(self, r, c):
        return 0 <= r < 8 and 0 <= c < 8

    def is_white(self, piece):
        return piece.isupper() if piece else False

    def piece_at(self, r, c):
        return self.state[r][c]

    def make_move(self, mv: Move):
        # apply move
        fr, fc, tr, tc = mv.from_row, mv.from_col, mv.to_row, mv.to_col
        piece = self.state[fr][fc]
        captured = self.state[tr][tc]
        self.state[tr][tc] = piece
        self.state[fr][fc] = None
        # handle promotion (if pawn reaches last rank)
        if (piece == 'P' and tr == 0) or (piece == 'p' and tr == 7):
            promoted = mv.promotion if mv.promotion else ('Q' if piece == 'P' else 'q')
            self.state[tr][tc] = promoted
            mv.promotion = promoted
        mv.captured = captured
        self.move_stack.append(mv)
        self.white_to_move = not self.white_to_move

    def undo_move(self):
        if not self.move_stack:
            return
        mv = self.move_stack.pop()
        fr, fc, tr, tc = mv.from_row, mv.from_col, mv.to_row, mv.to_col
        self.state[fr][fc] = mv.piece
        self.state[tr][tc] = mv.captured
        self.white_to_move = not self.white_to_move

    def find_king(self, white=True):
        target = 'K' if white else 'k'
        for r in range(8):
            for c in range(8):
                if self.state[r][c] == target:
                    return r, c
        return None

    def is_square_attacked(self, r, c, by_white: bool):
        # simple attack detection: generate enemy pseudo-legal moves and see if they reach (r,c)
        directions_knight = [(2,1),(1,2),(-1,2),(-2,1),(-2,-1),(-1,-2),(1,-2),(2,-1)]
        directions_straight = [(1,0),(-1,0),(0,1),(0,-1)]
        directions_diag = [(1,1),(1,-1),(-1,1),(-1,-1)]

        # pawns
        if by_white:
            for dc in (-1,1):
                rr, cc = r+1, c+dc
                if self.in_bounds(rr, cc) and self.state[rr][cc] == 'P':
                    return True
        else:
            for dc in (-1,1):
                rr, cc = r-1, c+dc
                if self.in_bounds(rr, cc) and self.state[rr][cc] == 'p':
                    return True

        # knights
        for dr, dc in directions_knight:
            rr, cc = r+dr, c+dc
            if self.in_bounds(rr, cc):
                piece = self.state[rr][cc]
                if piece and ((piece.isupper() and by_white) or (piece.islower() and not by_white)) and piece.lower() == 'n':
                    return True

        # rooks/queens (straight)
        for dr, dc in directions_straight:
            rr, cc = r+dr, c+dc
            while self.in_bounds(rr, cc):
                piece = self.state[rr][cc]
                if piece:
                    if ((piece.isupper() and by_white) or (piece.islower() and not by_white)):
                        if piece.lower() in ('r','q'):
                            return True
                    break
                rr += dr; cc += dc

        # bishops/queens (diag)
        for dr, dc in directions_diag:
            rr, cc = r+dr, c+dc
            while self.in_bounds(rr, cc):
                piece = self.state[rr][cc]
                if piece:
                    if ((piece.isupper() and by_white) or (piece.islower() and not by_white)):
                        if piece.lower() in ('b','q'):
                            return True
                    break
                rr += dr; cc += dc

        # king
        for dr in (-1,0,1):
            for dc in (-1,0,1):
                if dr == 0 and dc == 0:
                    continue
                rr, cc = r+dr, c+dc
                if self.in_bounds(rr, cc):
                    piece = self.state[rr][cc]
                    if piece and ((piece.isupper() and by_white) or (piece.islower() and not by_white)) and piece.lower() == 'k':
                        return True
        return False

    def in_check(self, white=True):
        kr = self.find_king(white)
        if not kr:
            return False
        r, c = kr
        return self.is_square_attacked(r, c, by_white=not white if True else False) if True else False

    def generate_pseudo_legal_moves(self, white_to_move=True):
        moves = []
        for r in range(8):
            for c in range(8):
                piece = self.state[r][c]
                if not piece:
                    continue
                if (piece.isupper() and white_to_move) or (piece.islower() and not white_to_move):
                    moves.extend(self.generate_piece_moves(r, c, piece))
        return moves

    def generate_piece_moves(self, r, c, piece):
        moves = []
        is_white = piece.isupper()
        p = piece.lower()
        if p == 'p':
            dir = -1 if is_white else 1
            start_row = 6 if is_white else 1
            # forward
            if self.in_bounds(r+dir, c) and not self.state[r+dir][c]:
                moves.append(Move(r,c,r+dir,c,piece))
                # double
                if r == start_row and self.in_bounds(r+2*dir, c) and not self.state[r+2*dir][c]:
                    moves.append(Move(r,c,r+2*dir,c,piece))
            # captures
            for dc in (-1,1):
                rr, cc = r+dir, c+dc
                if self.in_bounds(rr, cc) and self.state[rr][cc]:
                    if (self.state[rr][cc].isupper() and not is_white) or (self.state[rr][cc].islower() and is_white):
                        moves.append(Move(r,c,rr,cc,piece))
            # promotions handled at make_move

        elif p == 'n':
            for dr, dc in [(2,1),(1,2),(-1,2),(-2,1),(-2,-1),(-1,-2),(1,-2),(2,-1)]:
                rr, cc = r+dr, c+dc
                if not self.in_bounds(rr, cc):
                    continue
                target = self.state[rr][cc]
                if not target or (target.isupper() != is_white):
                    moves.append(Move(r,c,rr,cc,piece))
        elif p in ('b','r','q'):
            directions = []
            if p in ('b','q'):
                directions += [(1,1),(1,-1),(-1,1),(-1,-1)]
            if p in ('r','q'):
                directions += [(1,0),(-1,0),(0,1),(0,-1)]
            for dr, dc in directions:
                rr, cc = r+dr, c+dc
                while self.in_bounds(rr, cc):
                    target = self.state[rr][cc]
                    if not target:
                        moves.append(Move(r,c,rr,cc,piece))
                    else:
                        if target.isupper() != is_white:
                            moves.append(Move(r,c,rr,cc,piece))
                        break
                    rr += dr; cc += dc
        elif p == 'k':
            for dr in (-1,0,1):
                for dc in (-1,0,1):
                    if dr == 0 and dc == 0:
                        continue
                    rr, cc = r+dr, c+dc
                    if not self.in_bounds(rr, cc):
                        continue
                    target = self.state[rr][cc]
                    if not target or (target.isupper() != is_white):
                        moves.append(Move(r,c,rr,cc,piece))
            # castling not implemented
        return moves

    def generate_legal_moves(self):
        pseudo = self.generate_pseudo_legal_moves(self.white_to_move)
        legal = []
        for mv in pseudo:
            # make move, test king safety, undo
            saved = deepcopy(self.state)
            captured = self.state[mv.to_row][mv.to_col]
            self.state[mv.to_row][mv.to_col] = mv.piece
            self.state[mv.from_row][mv.from_col] = None
            in_check = self.is_king_in_check_after_move(not self.white_to_move)
            self.state = saved
            if not in_check:
                legal.append(mv)
        return legal

    def generate_legal_moves_for_square(self, r, c):
        piece = self.state[r][c]
        if not piece:
            return []
        moves = self.generate_piece_moves(r, c, piece)
        legal = []
        for mv in moves:
            saved = deepcopy(self.state)
            self.state[mv.to_row][mv.to_col] = mv.piece
            self.state[mv.from_row][mv.from_col] = None
            # find king color for side that moved
            moved_white = piece.isupper()
            in_check = self.is_king_in_check_after_move(not moved_white)
            self.state = saved
            if not in_check:
                legal.append(mv)
        return legal

    def is_king_in_check_after_move(self, white_king=True):
        # helper used above: check if king of given color is in check
        king_pos = None
        target = 'K' if white_king else 'k'
        for r in range(8):
            for c in range(8):
                if self.state[r][c] == target:
                    king_pos = (r, c)
                    break
            if king_pos:
                break
        if not king_pos:
            return True
        kr, kc = king_pos
        # check if attacked by opponent
        by_white = not white_king
        return self.is_square_attacked(kr, kc, by_white)

    def game_over(self):
        legal = self.generate_legal_moves()
        if legal:
            return False, None
        # no legal moves: check or stalemate
        if self.is_king_in_check_after_move(self.white_to_move):
            return True, ('checkmate', 'black' if self.white_to_move else 'white')
        else:
            return True, ('stalemate', None)

    def fen(self):
        # simple FEN-like string for hashing
        rows = []
        for r in self.state:
            s = ''.join([ch if ch else '.' for ch in r])
            rows.append(s)
        return '/'.join(rows) + (' w' if self.white_to_move else ' b')

    def copy(self):
        b = Board()
        b.state = deepcopy(self.state)
        b.white_to_move = self.white_to_move
        b.move_stack = deepcopy(self.move_stack)
        return b
