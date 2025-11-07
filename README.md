# Chess AI (Minimax + Pygame)

This project implements a simple chess game with a minimax AI (alpha-beta pruning) and a graphical interface using pygame.

Run with:

```bash
python main.py
```

Requirements:
- Python 3.8+
- pygame

Install requirements:

```bash
pip install -r requirements.txt
```

Files:
- `main.py` - pygame UI and interaction
- `board.py` - board representation and move generation
- `engine.py` - AI engine (minimax + alpha-beta)

Features:
- Minimax AI with adjustable search depth
- Simple evaluation: material + center + mobility
- Highlight legal moves and allow click-to-move
- Buttons: New Game, Undo, toggle AI color, toggle PvP/PvAI

Notes & Limitations:
- This implementation omits some advanced rules (castling, en-passant) for brevity.
- Promotions automatically to queen.
- Use small depths (2-4) for reasonable speed. Depth 5 will be slow.

Enjoy and feel free to extend with castling, en-passant, better move ordering and iterative deepening!
