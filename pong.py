# pong.py - you (left) against the computer (right). First to 5 wins.
# Joystick up/down: move paddle   B: back to menu

import time
import random
from common import (W, H, BLACK, WHITE, GREY, CYAN, MAGENTA,
                    clamp, end_screen)

PADDLE_W = 6
PADDLE_H = 40
BALL = 6
PLAYER_X = 8
CPU_X = W - 8 - PADDLE_W
PLAYER_SPEED = 6
CPU_SPEED = 3.6      # lower = easier
SERVE_SPEED = 4.5    # starting ball speed
MAX_SPEED = 9        # top speed after rallies (keep under 12)
WIN_SCORE = 5


def run(lcd, btn):
    random.seed(time.ticks_us())
    while True:
        result = play(lcd, btn)
        if result is None:
            return
        you, cpu = result
        title = "YOU WIN!" if you > cpu else "CPU WINS"
        if not end_screen(lcd, btn, title, "%d - %d" % (you, cpu)):
            return


def serve(direction):
    """Ball from the middle, heading left (-1) or right (+1)."""
    vy = random.randint(-2, 2)
    if vy == 0:
        vy = 1
    return (W - BALL) / 2, (H - BALL) / 2, SERVE_SPEED * direction, float(vy)


def bounce(ball_y, paddle_y):
    """Where the ball hits the paddle decides the angle."""
    offset = (ball_y + BALL / 2 - (paddle_y + PADDLE_H / 2)) / (PADDLE_H / 2)
    return offset * 4


def play(lcd, btn):
    py = (H - PADDLE_H) / 2
    cy = (H - PADDLE_H) / 2
    bx, by, vx, vy = serve(random.choice([-1, 1]))
    you = cpu = 0

    while True:
        btn.update()
        if btn.pressed("B"):
            return None

        # Your paddle
        if btn.held("UP"):
            py -= PLAYER_SPEED
        if btn.held("DOWN"):
            py += PLAYER_SPEED
        py = clamp(py, 0, H - PADDLE_H)

        # Computer paddle follows the ball, but not perfectly
        target = by + BALL / 2 - PADDLE_H / 2
        if cy < target - 2:
            cy += CPU_SPEED
        elif cy > target + 2:
            cy -= CPU_SPEED
        cy = clamp(cy, 0, H - PADDLE_H)

        # Move the ball
        bx += vx
        by += vy

        # Top and bottom walls
        if by <= 0:
            by = 0
            vy = abs(vy)
        elif by >= H - BALL:
            by = H - BALL
            vy = -abs(vy)

        # Your paddle
        if (vx < 0 and PLAYER_X - BALL <= bx <= PLAYER_X + PADDLE_W
                and by + BALL >= py and by <= py + PADDLE_H):
            bx = PLAYER_X + PADDLE_W
            vx = min(abs(vx) * 1.05, MAX_SPEED)
            vy = bounce(by, py)

        # Computer paddle
        if (vx > 0 and CPU_X - BALL <= bx <= CPU_X + PADDLE_W
                and by + BALL >= cy and by <= cy + PADDLE_H):
            bx = CPU_X - BALL
            vx = -min(abs(vx) * 1.05, MAX_SPEED)
            vy = bounce(by, cy)

        # Someone scored
        if bx < -BALL:
            cpu += 1
            bx, by, vx, vy = serve(-1)
        elif bx > W:
            you += 1
            bx, by, vx, vy = serve(1)

        if you >= WIN_SCORE or cpu >= WIN_SCORE:
            return you, cpu

        # Draw
        lcd.fill(BLACK)
        for y in range(0, H, 16):                  # dashed centre line
            lcd.vline(W // 2, y, 8, GREY)
        lcd.text(str(you), W // 2 - 30, 8, WHITE)
        lcd.text(str(cpu), W // 2 + 24, 8, WHITE)
        lcd.fill_rect(PLAYER_X, int(py), PADDLE_W, PADDLE_H, CYAN)
        lcd.fill_rect(CPU_X, int(cy), PADDLE_W, PADDLE_H, MAGENTA)
        lcd.fill_rect(int(bx), int(by), BALL, BALL, WHITE)
        lcd.show()

        time.sleep_ms(5)
