# asteroids.py - shoot the rocks, don't get hit
# Left/right: turn   Up: thrust   A: fire   B: back to menu

import time
import math
import random
from common import (W, H, BLACK, WHITE, GREY, YELLOW, ORANGE, CYAN,
                    end_screen)

TURN_SPEED = 0.09      # radians per frame
THRUST = 0.12
FRICTION = 0.99
MAX_SPEED = 4.0
BULLET_SPEED = 5.0
BULLET_LIFE = 40       # frames
MAX_BULLETS = 5
FIRE_COOLDOWN = 180    # ms between shots
SHIP_SIZE = 7
SAFE_TIME = 2000       # ms of safety after respawning

SIZES = {3: 20, 2: 11, 1: 6}     # rock size -> radius
POINTS = {3: 20, 2: 50, 1: 100}


def run(lcd, btn):
    random.seed(time.ticks_us())
    while True:
        score = play(lcd, btn)
        if score is None:
            return
        if not end_screen(lcd, btn, "GAME OVER", "Score: %d" % score):
            return


def wrap(v, size):
    return v % size


def make_rock(x, y, size, speed=1.0):
    angle = random.random() * 2 * math.pi
    spd = (0.4 + random.random() * 0.8) * speed * (4 - size) ** 0.5
    r = SIZES[size]
    # A bumpy outline: 9 points at slightly random distances
    shape = []
    for i in range(9):
        a = i * 2 * math.pi / 9
        d = r * (0.75 + random.random() * 0.4)
        shape.append((math.cos(a) * d, math.sin(a) * d))
    return [x, y, math.cos(angle) * spd, math.sin(angle) * spd, size, shape]


def new_wave(count, ship_x, ship_y):
    rocks = []
    while len(rocks) < count:
        x = random.random() * W
        y = random.random() * H
        if (x - ship_x) ** 2 + (y - ship_y) ** 2 > 70 ** 2:   # not on top of you
            rocks.append(make_rock(x, y, 3))
    return rocks


def draw_poly(lcd, cx, cy, points, colour):
    n = len(points)
    for i in range(n):
        x1, y1 = points[i]
        x2, y2 = points[(i + 1) % n]
        lcd.line(int(cx + x1), int(cy + y1), int(cx + x2), int(cy + y2), colour)


def ship_points(angle):
    nose = (math.cos(angle) * SHIP_SIZE * 1.5, math.sin(angle) * SHIP_SIZE * 1.5)
    left = (math.cos(angle + 2.5) * SHIP_SIZE, math.sin(angle + 2.5) * SHIP_SIZE)
    right = (math.cos(angle - 2.5) * SHIP_SIZE, math.sin(angle - 2.5) * SHIP_SIZE)
    return [nose, left, right]


def play(lcd, btn):
    sx, sy = W / 2, H / 2
    svx = svy = 0.0
    angle = -math.pi / 2           # pointing up
    lives = 3
    score = 0
    wave = 1
    rocks = new_wave(3, sx, sy)
    bullets = []                   # [x, y, vx, vy, life]
    last_shot = 0
    safe_until = time.ticks_add(time.ticks_ms(), SAFE_TIME)

    while True:
        btn.update()
        now = time.ticks_ms()
        if btn.pressed("B"):
            return None

        # Ship controls
        if btn.held("LEFT"):
            angle -= TURN_SPEED
        if btn.held("RIGHT"):
            angle += TURN_SPEED
        thrusting = btn.held("UP")
        if thrusting:
            svx += math.cos(angle) * THRUST
            svy += math.sin(angle) * THRUST
        svx *= FRICTION
        svy *= FRICTION
        speed = math.sqrt(svx * svx + svy * svy)
        if speed > MAX_SPEED:
            svx = svx / speed * MAX_SPEED
            svy = svy / speed * MAX_SPEED
        sx = wrap(sx + svx, W)
        sy = wrap(sy + svy, H)

        # Fire
        if (btn.held("A") and len(bullets) < MAX_BULLETS
                and time.ticks_diff(now, last_shot) >= FIRE_COOLDOWN):
            last_shot = now
            bullets.append([sx + math.cos(angle) * SHIP_SIZE * 1.5,
                            sy + math.sin(angle) * SHIP_SIZE * 1.5,
                            math.cos(angle) * BULLET_SPEED + svx,
                            math.sin(angle) * BULLET_SPEED + svy,
                            BULLET_LIFE])

        # Move bullets
        for b in bullets:
            b[0] = wrap(b[0] + b[2], W)
            b[1] = wrap(b[1] + b[3], H)
            b[4] -= 1
        bullets = [b for b in bullets if b[4] > 0]

        # Move rocks
        for r in rocks:
            r[0] = wrap(r[0] + r[2], W)
            r[1] = wrap(r[1] + r[3], H)

        # Bullets hitting rocks
        new_rocks = []
        for r in rocks:
            radius = SIZES[r[4]]
            hit = None
            for b in bullets:
                if (b[0] - r[0]) ** 2 + (b[1] - r[1]) ** 2 < radius * radius:
                    hit = b
                    break
            if hit is None:
                new_rocks.append(r)
            else:
                bullets.remove(hit)
                score += POINTS[r[4]]
                if r[4] > 1:                       # split into two smaller rocks
                    for _ in range(2):
                        new_rocks.append(make_rock(r[0], r[1], r[4] - 1, 1 + wave * 0.1))
        rocks = new_rocks

        # Rocks hitting the ship
        safe = time.ticks_diff(safe_until, now) > 0
        if not safe:
            for r in rocks:
                reach = SIZES[r[4]] + SHIP_SIZE - 2
                if (sx - r[0]) ** 2 + (sy - r[1]) ** 2 < reach * reach:
                    lives -= 1
                    if lives == 0:
                        return score
                    sx, sy = W / 2, H / 2
                    svx = svy = 0.0
                    angle = -math.pi / 2
                    safe_until = time.ticks_add(now, SAFE_TIME)
                    safe = True
                    break

        # Cleared the wave
        if not rocks:
            wave += 1
            rocks = new_wave(min(2 + wave, 8), sx, sy)
            safe_until = time.ticks_add(now, SAFE_TIME)

        # Draw
        lcd.fill(BLACK)
        for r in rocks:
            draw_poly(lcd, r[0], r[1], r[5], GREY if r[4] == 3 else WHITE)
        for b in bullets:
            lcd.fill_rect(int(b[0]), int(b[1]), 2, 2, YELLOW)

        # Ship flashes while it's safe after respawning
        if not safe or (now // 150) % 2 == 0:
            pts = ship_points(angle)
            draw_poly(lcd, sx, sy, pts, CYAN)
            if thrusting and (now // 60) % 2 == 0:
                tail = (-math.cos(angle) * SHIP_SIZE * 1.6, -math.sin(angle) * SHIP_SIZE * 1.6)
                lcd.line(int(sx + pts[1][0]), int(sy + pts[1][1]),
                         int(sx + tail[0]), int(sy + tail[1]), ORANGE)
                lcd.line(int(sx + pts[2][0]), int(sy + pts[2][1]),
                         int(sx + tail[0]), int(sy + tail[1]), ORANGE)

        lcd.text("%d" % score, 4, 4, WHITE)
        lcd.text("Lives %d" % lives, 170, 4, WHITE)
        lcd.show()
        time.sleep_ms(16)
