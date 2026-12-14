# tetris.py - falling blocks
# Left/right: move   Down: drop faster   Up or A: rotate
# Press the joystick: drop straight down   B: back to menu

import time
import random
from common import (BLACK, WHITE, GREY, RED, ORANGE, YELLOW, GREEN,
                    CYAN, BLUE, MAGENTA, end_screen)

COLS = 10
ROWS = 20
CELL = 11
BOARD_X = 8
BOARD_Y = 10
PANEL_X = BOARD_X + COLS * CELL + 14

# Each piece: its squares in its starting position, the size of the box it
# turns in, and its colour
PIECES = [
    ([(0, 1), (1, 1), (2, 1), (3, 1)], 4, CYAN),     # I
    ([(0, 0), (1, 0), (0, 1), (1, 1)], 2, YELLOW),   # O
    ([(1, 0), (0, 1), (1, 1), (2, 1)], 3, MAGENTA),  # T
    ([(1, 0), (2, 0), (0, 1), (1, 1)], 3, GREEN),    # S
    ([(0, 0), (1, 0), (1, 1), (2, 1)], 3, RED),      # Z
    ([(0, 0), (0, 1), (1, 1), (2, 1)], 3, BLUE),     # J
    ([(2, 0), (0, 1), (1, 1), (2, 1)], 3, ORANGE),   # L
]

LINE_SCORES = [0, 40, 100, 300, 1200]
REPEAT_DELAY = 170   # ms before a held left/right starts repeating
REPEAT_RATE = 60     # ms between repeats


def run(lcd, btn):
    random.seed(time.ticks_us())
    while True:
        result = play(lcd, btn)
        if result is None:
            return
        score, lines = result
        if not end_screen(lcd, btn, "GAME OVER",
                          "Score %d  Lines %d" % (score, lines)):
            return


def rotate(cells, size):
    """Turn the piece a quarter-turn clockwise inside its box."""
    return [(size - 1 - y, x) for x, y in cells]


class Piece:
    def __init__(self, kind):
        self.kind = kind
        cells, self.size, self.colour = PIECES[kind]
        self.cells = list(cells)
        self.x = (COLS - self.size) // 2
        self.y = 0

    def squares(self, dx=0, dy=0, cells=None):
        cells = self.cells if cells is None else cells
        return [(self.x + cx + dx, self.y + cy + dy) for cx, cy in cells]


def fits(board, squares):
    for x, y in squares:
        if x < 0 or x >= COLS or y >= ROWS:
            return False
        if y >= 0 and board[y][x] is not None:
            return False
    return True


def draw_cell(lcd, x, y, colour):
    lcd.fill_rect(BOARD_X + x * CELL, BOARD_Y + y * CELL, CELL - 1, CELL - 1, colour)


def draw(lcd, board, piece, next_kind, score, lines, level):
    lcd.fill(BLACK)
    # Board outline
    lcd.rect(BOARD_X - 2, BOARD_Y - 2, COLS * CELL + 3, ROWS * CELL + 3, GREY)

    # Locked squares
    for y in range(ROWS):
        row = board[y]
        for x in range(COLS):
            if row[x] is not None:
                draw_cell(lcd, x, y, row[x])

    # Ghost: outline where the piece would land
    drop = 0
    while fits(board, piece.squares(0, drop + 1)):
        drop += 1
    for x, y in piece.squares(0, drop):
        if y >= 0:
            lcd.rect(BOARD_X + x * CELL, BOARD_Y + y * CELL, CELL - 1, CELL - 1, GREY)

    # Falling piece
    for x, y in piece.squares():
        if y >= 0:
            draw_cell(lcd, x, y, piece.colour)

    # Side panel
    lcd.text("NEXT", PANEL_X, 12, WHITE)
    cells, _, colour = PIECES[next_kind]
    for cx, cy in cells:
        lcd.fill_rect(PANEL_X + cx * 9, 28 + cy * 9, 8, 8, colour)
    lcd.text("SCORE", PANEL_X, 70, WHITE)
    lcd.text(str(score), PANEL_X, 82, YELLOW)
    lcd.text("LINES", PANEL_X, 104, WHITE)
    lcd.text(str(lines), PANEL_X, 116, YELLOW)
    lcd.text("LEVEL", PANEL_X, 138, WHITE)
    lcd.text(str(level), PANEL_X, 150, YELLOW)
    lcd.text("A:turn", PANEL_X, 190, GREY)
    lcd.text("B:menu", PANEL_X, 204, GREY)
    lcd.show()


def play(lcd, btn):
    board = [[None] * COLS for _ in range(ROWS)]
    piece = Piece(random.randint(0, 6))
    next_kind = random.randint(0, 6)
    score = lines = level = 0
    last_fall = time.ticks_ms()
    side_timer = 0
    side_dir = 0

    while True:
        btn.update()
        now = time.ticks_ms()
        if btn.pressed("B"):
            return None

        # Left / right with auto-repeat when held
        direction = -1 if btn.held("LEFT") else (1 if btn.held("RIGHT") else 0)
        move = False
        if direction != side_dir:
            side_dir = direction
            side_timer = time.ticks_add(now, REPEAT_DELAY)
            move = direction != 0
        elif direction != 0 and time.ticks_diff(now, side_timer) >= 0:
            side_timer = time.ticks_add(now, REPEAT_RATE)
            move = True
        if move and fits(board, piece.squares(direction, 0)):
            piece.x += direction

        # Rotate, nudging sideways if it's against a wall
        if btn.pressed("A") or btn.pressed("UP"):
            turned = rotate(piece.cells, piece.size)
            for kick in (0, -1, 1, -2, 2):
                if fits(board, piece.squares(kick, 0, turned)):
                    piece.cells = turned
                    piece.x += kick
                    break

        # How fast it falls
        fall_ms = max(80, 600 - level * 50)
        if btn.held("DOWN"):
            fall_ms = 40

        landed = False
        if btn.pressed("PRESS"):
            # Hard drop
            while fits(board, piece.squares(0, 1)):
                piece.y += 1
            landed = True
        elif time.ticks_diff(now, last_fall) >= fall_ms:
            last_fall = now
            if fits(board, piece.squares(0, 1)):
                piece.y += 1
            else:
                landed = True

        if landed:
            # Lock the piece into the board
            for x, y in piece.squares():
                if y < 0:
                    return score, lines      # stacked off the top
                board[y][x] = piece.colour

            # Clear full rows
            full = [y for y in range(ROWS) if all(c is not None for c in board[y])]
            for y in full:
                del board[y]
                board.insert(0, [None] * COLS)
            if full:
                lines += len(full)
                score += LINE_SCORES[len(full)] * (level + 1)
                level = lines // 10

            # Next piece
            piece = Piece(next_kind)
            next_kind = random.randint(0, 6)
            last_fall = time.ticks_ms()
            if not fits(board, piece.squares()):
                return score, lines

        draw(lcd, board, piece, next_kind, score, lines, level)
        time.sleep_ms(10)
