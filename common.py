# common.py - shared colours, buttons and helpers for the games
# Needs lcd.py on the Pico.

from machine import Pin
import time
from lcd import color

W = 240
H = 240

BLACK = color(0, 0, 0)
WHITE = color(255, 255, 255)
GREY = color(100, 100, 100)
RED = color(255, 0, 0)
ORANGE = color(255, 140, 0)
YELLOW = color(255, 255, 0)
GREEN = color(0, 220, 0)
CYAN = color(0, 220, 255)
BLUE = color(0, 100, 255)
MAGENTA = color(255, 0, 255)

# GPIO pins from the Waveshare Pico-LCD-1.3 wiki
PINS = {
    "A": 15, "B": 17, "X": 19, "Y": 21,
    "UP": 2, "DOWN": 18, "LEFT": 16, "RIGHT": 20, "PRESS": 3,
}


class Buttons:
    """Call update() once per frame, then use held() or pressed()."""

    def __init__(self):
        self.pins = {}
        self.now = {}
        self.before = {}
        for name, gp in PINS.items():
            self.pins[name] = Pin(gp, Pin.IN, Pin.PULL_UP)
            self.now[name] = False
            self.before[name] = False

    def update(self):
        for name, pin in self.pins.items():
            self.before[name] = self.now[name]
            self.now[name] = pin.value() == 0   # pressed reads 0

    def held(self, name):
        """True the whole time the button is down."""
        return self.now[name]

    def pressed(self, name):
        """True only on the frame the button goes down."""
        return self.now[name] and not self.before[name]


def centre_text(lcd, text, y, colour):
    # The built-in font is 8 pixels wide per letter
    lcd.text(text, (W - len(text) * 8) // 2, y, colour)


def clamp(value, low, high):
    return max(low, min(value, high))


def end_screen(lcd, btn, title, line2):
    """Show a game-over style screen. Returns True for 'play again', False for 'menu'."""
    lcd.fill(BLACK)
    centre_text(lcd, title, 80, YELLOW)
    centre_text(lcd, line2, 105, WHITE)
    centre_text(lcd, "A: play again", 150, GREEN)
    centre_text(lcd, "B: menu", 170, CYAN)
    lcd.show()
    time.sleep_ms(400)   # so a button still held from the game doesn't skip this
    btn.update()
    while True:
        btn.update()
        if btn.pressed("A"):
            return True
        if btn.pressed("B"):
            return False
        time.sleep_ms(20)
