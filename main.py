"""
main.py
Graphical interface using pygame. Handles user input, draws the board, buttons, and communicates with engine and board modules.
Run: python main.py
"""
import pygame
import sys
import threading
import time
from engine import ChessEngine
from board import Board, Move

# --- Configuration ---
WIDTH, HEIGHT = 800, 720
BOARD_SIZE = 640  # pixels for the board (square)
MARGIN = 20
SQUARE = BOARD_SIZE // 8
FPS = 30
WHITE_COLOR = (240, 217, 181)
BLACK_COLOR = (181, 136, 99)
HIGHLIGHT_COLOR = (186, 202, 68)
MOVE_COLOR = (72, 160, 255)

# Unicode chess pieces for drawing text (no external images required)
UNICODE_PIECES = {
    'P': '\u2659', 'N': '\u2658', 'B': '\u2657', 'R': '\u2656', 'Q': '\u2655', 'K': '\u2654',
    'p': '\u265F', 'n': '\u265E', 'b': '\u265D', 'r': '\u265C', 'q': '\u265B', 'k': '\u265A'
}

class ChessGUI:
    def __init__(self, ai_depth=3):
        pygame.init()
        pygame.display.set_caption("Chess - Minimax AI")
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont('dejavusans', SQUARE - 8)
        self.small_font = pygame.font.SysFont('dejavusans', 18)

        self.board = Board()
        self.engine = ChessEngine()
        self.ai_depth = ai_depth

        self.selected = None  # (r,c)
        self.legal_moves = []  # list of Move objects
        self.move_history = []

        self.ai_thinking = False
        self.human_is_white = True
        self.pvp_mode = False

        # Buttons areas
        self.new_game_rect = pygame.Rect(680, 40, 100, 30)
        self.undo_rect = pygame.Rect(680, 80, 100, 30)
        self.toggle_color_rect = pygame.Rect(680, 120, 100, 30)
        self.toggle_mode_rect = pygame.Rect(680, 160, 100, 30)
        self.depth_up_rect = pygame.Rect(680, 220, 30, 30)
        self.depth_down_rect = pygame.Rect(750, 220, 30, 30)

    def coord_to_square(self, x, y):
        # returns board indices (r,c) from screen coords
        bx = MARGIN
        by = MARGIN
        if x < bx or x >= bx + BOARD_SIZE or y < by or y >= by + BOARD_SIZE:
            return None
        col = (x - bx) // SQUARE
        row = (y - by) // SQUARE
        return int(row), int(col)

    def draw(self):
        self.screen.fill((30, 30, 30))
        # draw board
        bx = MARGIN
        by = MARGIN
        for r in range(8):
            for c in range(8):
                color = WHITE_COLOR if (r + c) % 2 == 0 else BLACK_COLOR
                rect = pygame.Rect(bx + c * SQUARE, by + r * SQUARE, SQUARE, SQUARE)
                pygame.draw.rect(self.screen, color, rect)

        # highlight selected
        if self.selected:
            sr, sc = self.selected
            rect = pygame.Rect(bx + sc * SQUARE, by + sr * SQUARE, SQUARE, SQUARE)
            pygame.draw.rect(self.screen, HIGHLIGHT_COLOR, rect)

        # highlight legal moves
        for mv in self.legal_moves:
            tr, tc = mv.to_row, mv.to_col
            rect = pygame.Rect(bx + tc * SQUARE, by + tr * SQUARE, SQUARE, SQUARE)
            pygame.draw.rect(self.screen, MOVE_COLOR, rect, 4)

        # draw pieces (unicode)
        for r in range(8):
            for c in range(8):
                piece = self.board.state[r][c]
                if piece:
                    ch = UNICODE_PIECES.get(piece, '?')
                    text = self.font.render(ch, True, (0, 0, 0) if piece.isupper() else (240,240,240))
                    tw, th = text.get_size()
                    x = bx + c * SQUARE + (SQUARE - tw) // 2
                    y = by + r * SQUARE + (SQUARE - th) // 2 - 6
                    self.screen.blit(text, (x, y))

        # UI panel
        pygame.draw.rect(self.screen, (50, 50, 50), (680, 20, 100, 320))
        # Buttons
        pygame.draw.rect(self.screen, (100, 100, 100), self.new_game_rect)
        pygame.draw.rect(self.screen, (100, 100, 100), self.undo_rect)
        pygame.draw.rect(self.screen, (100, 100, 100), self.toggle_color_rect)
        pygame.draw.rect(self.screen, (100, 100, 100), self.toggle_mode_rect)
        pygame.draw.rect(self.screen, (120, 120, 120), self.depth_up_rect)
        pygame.draw.rect(self.screen, (120, 120, 120), self.depth_down_rect)

        self.screen.blit(self.small_font.render('New Game', True, (0,0,0)), (682, 44))
        self.screen.blit(self.small_font.render('Undo', True, (0,0,0)), (692, 84))
        self.screen.blit(self.small_font.render('AI as White' if not self.human_is_white else 'AI as Black', True, (0,0,0)), (682, 124))
        self.screen.blit(self.small_font.render('PvP' if self.pvp_mode else 'PvAI', True, (0,0,0)), (692, 164))
        self.screen.blit(self.small_font.render('+', True, (0,0,0)), (692, 218))
        self.screen.blit(self.small_font.render('-', True, (0,0,0)), (762, 218))
        self.screen.blit(self.small_font.render(f'Depth: {self.ai_depth}', True, (255,255,255)), (682, 260))

        # Status
        status = 'White to move' if self.board.white_to_move else 'Black to move'
        thinking = ' (AI thinking...)' if self.ai_thinking else ''
        self.screen.blit(self.small_font.render(status + thinking, True, (255,255,255)), (20, 680))

        pygame.display.flip()

    def handle_click(self, pos):
        if self.new_game_rect.collidepoint(pos):
            self.board.reset()
            self.selected = None
            self.legal_moves = []
            return
        if self.undo_rect.collidepoint(pos):
            self.board.undo_move()
            self.selected = None
            self.legal_moves = []
            return
        if self.toggle_color_rect.collidepoint(pos):
            self.human_is_white = not self.human_is_white
            return
        if self.toggle_mode_rect.collidepoint(pos):
            self.pvp_mode = not self.pvp_mode
            return
        if self.depth_up_rect.collidepoint(pos):
            self.ai_depth = min(5, self.ai_depth + 1)
            return
        if self.depth_down_rect.collidepoint(pos):
            self.ai_depth = max(1, self.ai_depth - 1)
            return

        sq = self.coord_to_square(*pos)
        if not sq:
            return
        r, c = sq
        piece = self.board.state[r][c]
        # If piece selected and click on legal move, make move
        if self.selected and any((mv.to_row, mv.to_col) == (r,c) for mv in self.legal_moves):
            # find the move object
            mv = next(m for m in self.legal_moves if (m.to_row, m.to_col) == (r,c))
            self.board.make_move(mv)
            print(f"Player move: {mv} | Eval after move: {self.engine.evaluate(self.board)}")
            self.selected = None
            self.legal_moves = []
            # If playing vs AI and not PvP, trigger AI move
            if not self.pvp_mode and ((not self.human_is_white and not self.board.white_to_move) or (self.human_is_white and self.board.white_to_move)):
                # AI plays as the side to move
                threading.Thread(target=self.ai_move_thread, daemon=True).start()
            return

        # Otherwise, if clicked on a piece of side to move (and either PvP or player's color), select and show legal moves
        if piece and ((self.board.white_to_move and piece.isupper()) or (not self.board.white_to_move and piece.islower())):
            # In PvAI mode, only allow human moves for their color
            if not self.pvp_mode:
                if (self.board.white_to_move and not self.human_is_white) or (not self.board.white_to_move and self.human_is_white):
                    return
            self.selected = (r, c)
            self.legal_moves = self.board.generate_legal_moves_for_square(r, c)

    def ai_move_thread(self):
        if self.ai_thinking:
            return
        self.ai_thinking = True
        # run engine search
        side = 'white' if self.board.white_to_move else 'black'
        print(f"AI ({side}) thinking with depth {self.ai_depth}...")
        start = time.time()
        mv, score = self.engine.find_best_move(self.board, self.ai_depth)
        end = time.time()
        print(f"AI chose move {mv} (score {score}) in {end-start:.2f}s")
        if mv:
            self.board.make_move(mv)
        self.ai_thinking = False

    def run(self):
        # If AI should play first, trigger it
        if (not self.pvp_mode) and ((not self.human_is_white and self.board.white_to_move) or (self.human_is_white and not self.board.white_to_move)):
            threading.Thread(target=self.ai_move_thread, daemon=True).start()

        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    self.handle_click(event.pos)
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_u:
                        self.board.undo_move()

            self.draw()
            self.clock.tick(FPS)


if __name__ == '__main__':
    gui = ChessGUI(ai_depth=3)
    gui.run()
