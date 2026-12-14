# main.py - game menu. Runs automatically when the Pico powers up.
# Joystick up/down: choose   A (or press the joystick): play
# Needs on the Pico: lcd.py, common.py and every game file listed below

import time
from lcd import LCD
from common import (Buttons, centre_text, BLACK, WHITE, GREY, YELLOW, CYAN)

GAMES = [
    ("Snake", "snake"),
    ("Pong", "pong"),
    ("Breakout", "breakout"),
    ("Tetris", "tetris"),
    ("Asteroids", "asteroids"),
    ("Space Invaders", "invaders"),
    ("Racer", "racer"),
    ("Connect 4", "connect4"),
]

lcd = LCD()
btn = Buttons()
selected = 0

while True:
    btn.update()
    if btn.pressed("UP"):
        selected = (selected - 1) % len(GAMES)
    if btn.pressed("DOWN"):
        selected = (selected + 1) % len(GAMES)
    if btn.pressed("A") or btn.pressed("PRESS"):
        game = __import__(GAMES[selected][1])
        game.run(lcd, btn)
        time.sleep_ms(200)
        btn.update()

    lcd.fill(BLACK)
    centre_text(lcd, "PICO ARCADE", 16, YELLOW)
    for i, (name, _) in enumerate(GAMES):
        y = 44 + i * 21
        if i == selected:
            lcd.fill_rect(40, y - 6, 160, 19, CYAN)
            centre_text(lcd, name, y, BLACK)
        else:
            centre_text(lcd, name, y, WHITE)
    centre_text(lcd, "A: play   B: back", 224, GREY)
    lcd.show()
    time.sleep_ms(20)
