# connect4.py - you (red) against the computer (yellow)
# Left/right: choose column   A, Down or press joystick: drop   B: back to menu

import time
import random
from common import (W, BLACK, WHITE, GREY, RED, YELLOW, BLUE, CYAN, GREEN,
                    centre_text, end_screen)

COLS = 7
ROWS = 6
CELL = 30
BOARD_X = (W - COLS * CELL) // 2
BOARD_Y = 52
RADIUS = 12

EMPTY, YOU, CPU = 0, 1, 2
COLOURS = {YOU: RED, CPU: YELLOW}
ORDER = [3, 2, 4, 1, 5, 0, 6]       # look at middle columns first: it's faster
LEVELS = [("Easy", 1), ("Medium", 3), ("Hard", 5)]
WIN = 1000000

# Every possible line of four on the board
WINDOWS = []
for r in range(ROWS):
    for c in range(COLS):
        for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):
            cells = [(r + dr * i, c + dc * i) for i in range(4)]
            if all(0 <= rr < ROWS and 0 <= cc < COLS for rr, cc in cells):
                WINDOWS.append(cells)


# ---------------- game rules ----------------

def drop_row(board, col):
    for r in range(ROWS - 1, -1, -1):
        if board[r][col] == EMPTY:
            return r
    return None


def wins_at(board, r, c, who):
    """Did placing at (r, c) just make four in a row?"""
    for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):
        count = 1
        for sign in (1, -1):
            rr, cc = r + dr * sign, c + dc * sign
            while 0 <= rr < ROWS and 0 <= cc < COLS and board[rr][cc] == who:
                count += 1
                rr += dr * sign
                cc += dc * sign
        if count >= 4:
            return True
    return False


def winning_cells(board, who):
    for cells in WINDOWS:
        if all(board[r][c] == who for r, c in cells):
            return cells
    return None


# ---------------- the computer player ----------------

def evaluate(board):
    """Score the board from the computer's point of view."""
    score = 0
    for r in range(ROWS):
        if board[r][3] == CPU:
            score += 3
        elif board[r][3] == YOU:
            score -= 3
    for cells in WINDOWS:
        mine = theirs = 0
        for r, c in cells:
            v = board[r][c]
            if v == CPU:
                mine += 1
            elif v == YOU:
                theirs += 1
        if theirs == 0:
            if mine == 3:
                score += 5
            elif mine == 2:
                score += 2
        elif mine == 0:
            if theirs == 3:
                score -= 4
            elif theirs == 2:
                score -= 1
    return score


def minimax(board, depth, alpha, beta, cpu_turn):
    moves = [c for c in ORDER if board[0][c] == EMPTY]
    if not moves:
        return 0                     # draw
    if depth == 0:
        return evaluate(board)
    who = CPU if cpu_turn else YOU
    best = -WIN * 10 if cpu_turn else WIN * 10
    for c in moves:
        r = drop_row(board, c)
        board[r][c] = who
        if wins_at(board, r, c, who):
            value = (WIN + depth) if cpu_turn else -(WIN + depth)
        else:
            value = minimax(board, depth - 1, alpha, beta, not cpu_turn)
        board[r][c] = EMPTY
        if cpu_turn:
            if value > best:
                best = value
            alpha = max(alpha, best)
        else:
            if value < best:
                best = value
            beta = min(beta, best)
        if alpha >= beta:
            break
    return best


def cpu_move(board, depth):
    moves = [c for c in ORDER if board[0][c] == EMPTY]
    if depth == 1 and random.random() < 0.3:
        return random.choice(moves)              # Easy makes mistakes
    best_col = moves[0]
    best = -WIN * 10
    for c in moves:
        r = drop_row(board, c)
        board[r][c] = CPU
        if wins_at(board, r, c, CPU):
            board[r][c] = EMPTY
            return c
        value = minimax(board, depth - 1, -WIN * 10, WIN * 10, False)
        board[r][c] = EMPTY
        if value > best:
            best = value
            best_col = c
    return best_col


# ---------------- drawing ----------------

def cell_centre(r, c):
    return (BOARD_X + c * CELL + CELL // 2, BOARD_Y + r * CELL + CELL // 2)


def draw(lcd, board, cursor, turn, message, falling=None, highlight=None):
    lcd.fill(BLACK)
    centre_text(lcd, message, 6, WHITE)

    # Disc waiting above the board
    if turn == YOU and cursor is not None:
        x, _ = cell_centre(0, cursor)
        lcd.ellipse(x, BOARD_Y - 18, RADIUS, RADIUS, RED, True)

    lcd.fill_rect(BOARD_X - 4, BOARD_Y - 4, COLS * CELL + 8, ROWS * CELL + 8, BLUE)
    for r in range(ROWS):
        for c in range(COLS):
            x, y = cell_centre(r, c)
            v = board[r][c]
            lcd.ellipse(x, y, RADIUS, RADIUS, COLOURS[v] if v else BLACK, True)

    if falling is not None:
        c, y, who = falling
        x, _ = cell_centre(0, c)
        lcd.ellipse(x, int(y), RADIUS, RADIUS, COLOURS[who], True)

    if highlight:
        for r, c in highlight:
            x, y = cell_centre(r, c)
            lcd.ellipse(x, y, RADIUS + 2, RADIUS + 2, WHITE, False)
            lcd.ellipse(x, y, RADIUS + 1, RADIUS + 1, WHITE, False)
    lcd.show()


def animate_drop(lcd, board, col, row, who, message):
    _, target = cell_centre(row, col)
    y = float(BOARD_Y - 18)
    speed = 2.0
    while y < target:
        draw(lcd, board, None, None, message, falling=(col, y, who))
        y += speed
        speed += 1.5
    board[row][col] = who


# ---------------- menus and the game ----------------

def choose_level(lcd, btn):
    selected = 1
    time.sleep_ms(200)
    btn.update()
    while True:
        btn.update()
        if btn.pressed("B"):
            return None
        if btn.pressed("UP"):
            selected = (selected - 1) % len(LEVELS)
        if btn.pressed("DOWN"):
            selected = (selected + 1) % len(LEVELS)
        if btn.pressed("A") or btn.pressed("PRESS"):
            return LEVELS[selected][1]
        lcd.fill(BLACK)
        centre_text(lcd, "CONNECT 4", 40, YELLOW)
        centre_text(lcd, "Choose difficulty", 70, WHITE)
        for i, (name, _) in enumerate(LEVELS):
            y = 110 + i * 28
            if i == selected:
                lcd.fill_rect(60, y - 7, 120, 22, CYAN)
                centre_text(lcd, name, y, BLACK)
            else:
                centre_text(lcd, name, y, WHITE)
        centre_text(lcd, "A: start  B: menu", 215, GREY)
        lcd.show()
        time.sleep_ms(20)


def run(lcd, btn):
    random.seed(time.ticks_us())
    depth = choose_level(lcd, btn)
    if depth is None:
        return
    you_wins = cpu_wins = 0
    first = YOU
    while True:
        result = play(lcd, btn, depth, first)
        if result is None:
            return
        if result == YOU:
            you_wins += 1
            title = "YOU WIN!"
        elif result == CPU:
            cpu_wins += 1
            title = "CPU WINS"
        else:
            title = "DRAW"
        first = CPU if first == YOU else YOU      # take turns going first
        if not end_screen(lcd, btn, title, "You %d - %d CPU" % (you_wins, cpu_wins)):
            return


def play(lcd, btn, depth, first):
    board = [[EMPTY] * COLS for _ in range(ROWS)]
    cursor = 3
    turn = first
    moves = 0

    while True:
        if turn == CPU:
            draw(lcd, board, None, CPU, "Thinking...")
            col = cpu_move(board, depth)
            row = drop_row(board, col)
            animate_drop(lcd, board, col, row, CPU, "Thinking...")
            last = (row, col, CPU)
        else:
            btn.update()
            if btn.pressed("B"):
                return None
            if btn.pressed("LEFT"):
                cursor = (cursor - 1) % COLS
            if btn.pressed("RIGHT"):
                cursor = (cursor + 1) % COLS
            dropped = btn.pressed("A") or btn.pressed("DOWN") or btn.pressed("PRESS")
            row = drop_row(board, cursor) if dropped else None
            if row is None:
                draw(lcd, board, cursor, YOU, "Your turn")
                time.sleep_ms(20)
                continue
            animate_drop(lcd, board, cursor, row, YOU, "Your turn")
            last = (row, cursor, YOU)

        moves += 1
        r, c, who = last
        if wins_at(board, r, c, who):
            draw(lcd, board, None, None,
                 "You win!" if who == YOU else "CPU wins",
                 highlight=winning_cells(board, who))
            time.sleep_ms(2000)
            return who
        if moves == ROWS * COLS:
            draw(lcd, board, None, None, "Draw")
            time.sleep_ms(1500)
            return EMPTY
        turn = CPU if turn == YOU else YOU
