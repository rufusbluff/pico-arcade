# snake.py - classic Snake
# Joystick: steer   B: back to menu

import time
import random
from common import (W, BLACK, WHITE, GREY, RED, GREEN, YELLOW,
                    end_screen)

CELL = 12          # size of one grid square in pixels
COLS = 20          # 20 x 12 = 240 pixels wide
ROWS = 18          # 18 x 12 = 216 pixels tall
TOP = 24           # space at the top for the score


def run(lcd, btn):
    random.seed(time.ticks_us())
    while True:
        score = play(lcd, btn)
        if score is None:          # player pressed B
            return
        if not end_screen(lcd, btn, "GAME OVER", "Score: %d" % score):
            return


def place_food(snake):
    while True:
        spot = (random.randint(0, COLS - 1), random.randint(0, ROWS - 1))
        if spot not in snake:
            return spot


def draw(lcd, snake, food, score):
    lcd.fill(BLACK)
    lcd.text("SNAKE   Score: %d" % score, 4, 8, WHITE)
    lcd.hline(0, TOP - 2, W, GREY)
    fx, fy = food
    lcd.fill_rect(fx * CELL + 1, TOP + fy * CELL + 1, CELL - 2, CELL - 2, RED)
    for i, (x, y) in enumerate(snake):
        colour = YELLOW if i == 0 else GREEN
        lcd.fill_rect(x * CELL + 1, TOP + y * CELL + 1, CELL - 2, CELL - 2, colour)
    lcd.show()


def play(lcd, btn):
    snake = [(10, 9), (9, 9), (8, 9)]   # head first
    dx, dy = 1, 0                      # moving right
    next_dx, next_dy = dx, dy
    food = place_food(snake)
    score = 0
    step_ms = 160                      # time between moves - gets faster
    last = time.ticks_ms()
    draw(lcd, snake, food, score)

    while True:
        btn.update()
        if btn.pressed("B"):
            return None

        # Turn - but never straight back into yourself
        if btn.held("UP") and dy == 0:
            next_dx, next_dy = 0, -1
        elif btn.held("DOWN") and dy == 0:
            next_dx, next_dy = 0, 1
        elif btn.held("LEFT") and dx == 0:
            next_dx, next_dy = -1, 0
        elif btn.held("RIGHT") and dx == 0:
            next_dx, next_dy = 1, 0

        now = time.ticks_ms()
        if time.ticks_diff(now, last) >= step_ms:
            last = now
            dx, dy = next_dx, next_dy
            hx, hy = snake[0]
            new_head = (hx + dx, hy + dy)
            nx, ny = new_head

            # Hit a wall?
            if nx < 0 or nx >= COLS or ny < 0 or ny >= ROWS:
                return score

            eating = new_head == food
            body = snake if eating else snake[:-1]   # tail moves away unless growing
            if new_head in body:
                return score

            snake.insert(0, new_head)
            if eating:
                score += 1
                food = place_food(snake)
                step_ms = max(70, step_ms - 5)
            else:
                snake.pop()

            draw(lcd, snake, food, score)

        time.sleep_ms(5)
