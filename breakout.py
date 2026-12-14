# breakout.py - smash all the bricks. 3 lives.
# Joystick left/right: move   A or UP: launch ball   B: back to menu

import time
import random
from common import (W, H, BLACK, WHITE, GREY, RED, ORANGE, YELLOW, GREEN,
                    BLUE, CYAN, clamp, end_screen)

BRICK_COLS = 8
BRICK_ROWS = 5
BRICK_W = 28
BRICK_H = 10
GAP = 2
BRICKS_LEFT = (W - (BRICK_COLS * BRICK_W + (BRICK_COLS - 1) * GAP)) // 2
BRICKS_TOP = 30
ROW_COLOURS = [RED, ORANGE, YELLOW, GREEN, BLUE]

PADDLE_W = 40
PADDLE_H = 6
PADDLE_Y = 225
PADDLE_SPEED = 7
BALL_SPEED_X = 3.0   # starting sideways speed
BALL_SPEED_Y = 4.5   # starting up/down speed
MAX_SPEED_Y = 7.0    # top speed (keep under 10)
BALL = 6
HUD = 16            # top strip for score and lives


def run(lcd, btn):
    random.seed(time.ticks_us())
    while True:
        result = play(lcd, btn)
        if result is None:
            return
        won, score = result
        title = "YOU WIN!" if won else "GAME OVER"
        if not end_screen(lcd, btn, title, "Score: %d" % score):
            return


def play(lcd, btn):
    bricks = [[True] * BRICK_COLS for _ in range(BRICK_ROWS)]
    remaining = BRICK_COLS * BRICK_ROWS
    lives = 3
    score = 0
    px = (W - PADDLE_W) / 2
    bx = by = 0.0
    vx = vy = 0.0
    launched = False

    while True:
        btn.update()
        if btn.pressed("B"):
            return None

        # Paddle
        if btn.held("LEFT"):
            px -= PADDLE_SPEED
        if btn.held("RIGHT"):
            px += PADDLE_SPEED
        px = clamp(px, 0, W - PADDLE_W)

        if not launched:
            # Ball sits on the paddle until you launch it
            bx = px + PADDLE_W / 2 - BALL / 2
            by = PADDLE_Y - BALL
            if btn.pressed("A") or btn.pressed("UP"):
                launched = True
                vx = random.choice([-BALL_SPEED_X, BALL_SPEED_X])
                vy = -BALL_SPEED_Y
        else:
            bx += vx
            by += vy

            # Walls
            if bx <= 0:
                bx = 0
                vx = abs(vx)
            elif bx >= W - BALL:
                bx = W - BALL
                vx = -abs(vx)
            if by <= HUD:
                by = HUD
                vy = abs(vy)

            # Paddle
            if (vy > 0 and PADDLE_Y - BALL <= by <= PADDLE_Y + PADDLE_H
                    and bx + BALL >= px and bx <= px + PADDLE_W):
                by = PADDLE_Y - BALL
                vy = -abs(vy)
                offset = (bx + BALL / 2 - (px + PADDLE_W / 2)) / (PADDLE_W / 2)
                vx = offset * 5
                if abs(vx) < 0.5:
                    vx = 0.5 if vx >= 0 else -0.5

            # Bricks - check which brick the middle of the ball is in
            cx = bx + BALL / 2
            cy = by + BALL / 2
            col = int((cx - BRICKS_LEFT) // (BRICK_W + GAP))
            row = int((cy - BRICKS_TOP) // (BRICK_H + GAP))
            if 0 <= col < BRICK_COLS and 0 <= row < BRICK_ROWS and bricks[row][col]:
                left = BRICKS_LEFT + col * (BRICK_W + GAP)
                top = BRICKS_TOP + row * (BRICK_H + GAP)
                if left <= cx <= left + BRICK_W and top <= cy <= top + BRICK_H:
                    bricks[row][col] = False
                    remaining -= 1
                    score += 10 * (BRICK_ROWS - row)   # higher rows score more
                    vy = -vy
                    # speed up a little with every brick
                    vy = max(-MAX_SPEED_Y, min(vy * 1.02, MAX_SPEED_Y))
                    if remaining == 0:
                        return True, score

            # Missed the ball
            if by > H:
                lives -= 1
                if lives == 0:
                    return False, score
                launched = False

        # Draw
        lcd.fill(BLACK)
        lcd.text("Score: %d" % score, 4, 4, WHITE)
        lcd.text("Lives: %d" % lives, 160, 4, WHITE)
        lcd.hline(0, HUD - 2, W, GREY)
        for r in range(BRICK_ROWS):
            for c in range(BRICK_COLS):
                if bricks[r][c]:
                    lcd.fill_rect(BRICKS_LEFT + c * (BRICK_W + GAP),
                                  BRICKS_TOP + r * (BRICK_H + GAP),
                                  BRICK_W, BRICK_H, ROW_COLOURS[r])
        lcd.fill_rect(int(px), PADDLE_Y, PADDLE_W, PADDLE_H, CYAN)
        lcd.fill_rect(int(bx), int(by), BALL, BALL, WHITE)
        if not launched:
            lcd.text("Press A", 92, 150, GREY)
        lcd.show()

        time.sleep_ms(5)
