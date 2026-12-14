# game.py - steer a square around the screen with the joystick
# Needs lcd.py on the Pico.
# Joystick = move, A = change colour, B = reset to the middle

from machine import Pin
import time
from lcd import LCD, color

lcd = LCD()

BLACK = color(0, 0, 0)
WHITE = color(255, 255, 255)
COLOURS = [
    color(255, 255, 0),   # yellow
    color(255, 0, 0),     # red
    color(0, 255, 0),     # green
    color(0, 128, 255),   # blue
    color(255, 0, 255),   # magenta
]

# Buttons: pressed = 0, released = 1
up = Pin(2, Pin.IN, Pin.PULL_UP)
down = Pin(18, Pin.IN, Pin.PULL_UP)
left = Pin(16, Pin.IN, Pin.PULL_UP)
right = Pin(20, Pin.IN, Pin.PULL_UP)
key_a = Pin(15, Pin.IN, Pin.PULL_UP)
key_b = Pin(17, Pin.IN, Pin.PULL_UP)

SIZE = 20
SPEED = 3
START_X = (240 - SIZE) // 2
START_Y = (240 - SIZE) // 2

x, y = START_X, START_Y
colour_index = 0
a_was_pressed = False

while True:
    # 1. Read the joystick (y gets SMALLER going up, because (0,0) is top-left)
    if up.value() == 0:
        y -= SPEED
    if down.value() == 0:
        y += SPEED
    if left.value() == 0:
        x -= SPEED
    if right.value() == 0:
        x += SPEED

    # 2. Keep the square on the screen
    x = max(0, min(x, 240 - SIZE))
    y = max(0, min(y, 240 - SIZE))

    # 3. A changes colour - only once per press, not every frame it's held
    a_pressed = key_a.value() == 0
    if a_pressed and not a_was_pressed:
        colour_index = (colour_index + 1) % len(COLOURS)
    a_was_pressed = a_pressed

    # B puts the square back in the middle
    if key_b.value() == 0:
        x, y = START_X, START_Y

    # 4. Draw the frame
    lcd.fill(BLACK)
    lcd.text("A: colour  B: reset", 44, 4, WHITE)
    lcd.fill_rect(x, y, SIZE, SIZE, COLOURS[colour_index])
    lcd.show()

    time.sleep_ms(20)
