# racer.py - top-down racer: dodge the traffic, go as far as you can
# Left/right: steer   Up: accelerate   Down: brake   B: back to menu

import time
import random
from common import (W, H, BLACK, WHITE, RED, YELLOW, BLUE, CYAN, MAGENTA,
                    ORANGE, end_screen)
from lcd import color

ROAD_L = 40
ROAD_R = 200
LANES = 4
LANE_W = (ROAD_R - ROAD_L) // LANES
CAR_W = 20
CAR_H = 32
PLAYER_Y = 196
STEER = 4
MIN_SPEED = 2.0
MAX_SPEED = 10.0
ACCEL = 0.08
BRAKE = 0.2

GRASS = color(0, 110, 0)
TREE = color(0, 60, 0)
ROAD = color(60, 60, 60)
GLASS = color(20, 30, 60)
TYRE = color(15, 15, 15)
TRAFFIC_COLOURS = [BLUE, YELLOW, CYAN, MAGENTA, ORANGE, WHITE]


def run(lcd, btn):
    random.seed(time.ticks_us())
    while True:
        score = play(lcd, btn)
        if score is None:
            return
        if not end_screen(lcd, btn, "CRASH!", "Distance: %d" % score):
            return


def draw_car(lcd, x, y, colour):
    x = int(x)
    y = int(y)
    lcd.fill_rect(x - 2, y + 4, 2, 8, TYRE)            # wheels
    lcd.fill_rect(x + CAR_W, y + 4, 2, 8, TYRE)
    lcd.fill_rect(x - 2, y + 21, 2, 8, TYRE)
    lcd.fill_rect(x + CAR_W, y + 21, 2, 8, TYRE)
    lcd.fill_rect(x, y, CAR_W, CAR_H, colour)          # body
    lcd.fill_rect(x + 3, y + 7, CAR_W - 6, 6, GLASS)   # windscreen
    lcd.fill_rect(x + 3, y + 23, CAR_W - 6, 4, GLASS)  # rear window


def overlaps(ax, ay, bx, by):
    m = 3   # a little forgiveness
    return (ax + m < bx + CAR_W and bx + m < ax + CAR_W and
            ay + m < by + CAR_H and by + m < ay + CAR_H)


def play(lcd, btn):
    px = (W - CAR_W) / 2
    speed = 4.0
    distance = 0.0
    scroll = 0.0
    cars = []          # [x, y, own_speed, colour, lane]

    while True:
        btn.update()
        if btn.pressed("B"):
            return None

        # --- you ---
        if btn.held("LEFT"):
            px -= STEER
        if btn.held("RIGHT"):
            px += STEER
        px = max(ROAD_L + 2, min(px, ROAD_R - CAR_W - 2))
        if btn.held("UP"):
            speed = min(MAX_SPEED, speed + ACCEL)
        if btn.held("DOWN"):
            speed = max(MIN_SPEED, speed - BRAKE)

        distance += speed
        scroll = (scroll + speed) % 60
        score = int(distance / 10)

        # --- new traffic: more of it the further you go ---
        chance = min(0.06, 0.015 + distance / 400000)
        if len(cars) < 6 and random.random() < chance:
            lane = random.randint(0, LANES - 1)
            if all(not (c[4] == lane and c[1] < 40) for c in cars):
                x = ROAD_L + lane * LANE_W + (LANE_W - CAR_W) // 2
                cars.append([x, -CAR_H - 4.0, 1.5 + random.random() * 2.5,
                             random.choice(TRAFFIC_COLOURS), lane])

        # Cars in the same lane can't drive through each other
        for lane in range(LANES):
            in_lane = sorted([c for c in cars if c[4] == lane], key=lambda c: -c[1])
            for front, behind in zip(in_lane, in_lane[1:]):
                if front[1] - behind[1] < CAR_H + 12:
                    behind[2] = front[2]

        # Move traffic relative to you
        for c in cars:
            c[1] += speed - c[2]
        cars = [c for c in cars if -150 < c[1] < H + 10]

        # --- crash? ---
        for c in cars:
            if overlaps(px, PLAYER_Y, c[0], c[1]):
                draw_scene(lcd, px, cars, scroll, score, speed, crashed=True)
                time.sleep_ms(1000)
                return score

        draw_scene(lcd, px, cars, scroll, score, speed)
        time.sleep_ms(8)


def draw_scene(lcd, px, cars, scroll, score, speed, crashed=False):
    s = int(scroll)
    lcd.fill(GRASS)
    lcd.fill_rect(ROAD_L, 0, ROAD_R - ROAD_L, H, ROAD)

    # Trees on the grass
    for y in range(-60 + s, H, 60):
        lcd.fill_rect(10, y, 14, 14, TREE)
        lcd.fill_rect(W - 24, y + 30, 14, 14, TREE)

    # Road edges and lane lines
    lcd.fill_rect(ROAD_L, 0, 3, H, WHITE)
    lcd.fill_rect(ROAD_R - 3, 0, 3, H, WHITE)
    for lane in range(1, LANES):
        x = ROAD_L + lane * LANE_W - 1
        for y in range(-60 + s, H, 30):
            lcd.fill_rect(x, y, 2, 15, WHITE)

    for c in cars:
        draw_car(lcd, c[0], c[1], c[3])
    draw_car(lcd, px, PLAYER_Y, RED)
    if crashed:
        lcd.fill_rect(int(px) - 4, PLAYER_Y + 10, CAR_W + 8, 10, ORANGE)

    # Speed and distance
    lcd.fill_rect(0, 0, W, 12, BLACK)
    lcd.text("%d" % score, 4, 2, WHITE)
    lcd.text("%d mph" % int(speed * 12), 170, 2, WHITE)
    lcd.show()
