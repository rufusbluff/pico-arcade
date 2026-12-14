# invaders.py - Space Invaders
# Left/right: move   A: fire   B: back to menu

import time
import random
import framebuf
from common import (W, H, BLACK, WHITE, GREY, RED, GREEN, CYAN, MAGENTA,
                    YELLOW, ORANGE, end_screen)

SCALE = 2
COLS = 8
ROWS = 5
SPACE_X = 22          # distance between aliens, side to side
SPACE_Y = 16          # distance between rows
ALIEN_W = 16
ALIEN_H = 12
STEP = 4              # pixels the formation moves each step
DROP = 8              # pixels it drops at the edge

PLAYER_Y = 224
PLAYER_W = 15
PLAYER_SPEED = 3
BULLET_SPEED = 6
ALIEN_BULLET_SPEED = 3

SHIELD_Y = 196
SHIELD_X = [36, 104, 172]
SHIELD_CELL = 4
SHIELD_COLS = 8
SHIELD_ROWS = 4

# Two animation frames for each alien type ('#' = lit pixel)
SQUID = (["...##...", "..####..", ".##..##.", "########", "..#..#..", ".#.##.#."],
         ["...##...", "..####..", ".##..##.", "########", ".#.##.#.", "#......#"])
CRAB = (["..#..#..", "...##...", ".######.", "##.##.##", "########", "#.#..#.#"],
        ["..#..#..", "#..##..#", "#######.", "##.##.##", "########", ".#....#."])
OCTO = ([".######.", "########", "##.##.##", "########", ".##..##.", "##....##"],
        [".######.", "########", "##.##.##", "########", "..#..#..", ".#.##.#."])

ROW_TYPES = [(SQUID, MAGENTA, 30), (CRAB, CYAN, 20), (CRAB, CYAN, 20),
             (OCTO, GREEN, 10), (OCTO, GREEN, 10)]


def make_sprite(rows, colour):
    w = len(rows[0]) * SCALE
    h = len(rows) * SCALE
    buf = bytearray(w * h * 2)
    fb = framebuf.FrameBuffer(buf, w, h, framebuf.RGB565)
    fb.fill(BLACK)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == "#":
                fb.fill_rect(x * SCALE, y * SCALE, SCALE, SCALE, colour)
    return (fb, buf)        # keep buf so it isn't thrown away


def build_sprites():
    sprites = []
    for (frames, colour, _) in ROW_TYPES:
        sprites.append([make_sprite(frames[0], colour), make_sprite(frames[1], colour)])
    return sprites


def run(lcd, btn):
    random.seed(time.ticks_us())
    sprites = build_sprites()
    while True:
        score = play(lcd, btn, sprites)
        if score is None:
            return
        if not end_screen(lcd, btn, "GAME OVER", "Score: %d" % score):
            return


def new_shields():
    shields = []
    for _ in SHIELD_X:
        cells = [[True] * SHIELD_COLS for _ in range(SHIELD_ROWS)]
        cells[0][0] = cells[0][SHIELD_COLS - 1] = False      # rounded top corners
        cells[3][3] = cells[3][4] = False                    # arch underneath
        shields.append(cells)
    return shields


def hit_shield(shields, x, y):
    """If (x, y) is inside a shield block, destroy it and return True."""
    if not (SHIELD_Y <= y < SHIELD_Y + SHIELD_ROWS * SHIELD_CELL):
        return False
    for i, left in enumerate(SHIELD_X):
        if left <= x < left + SHIELD_COLS * SHIELD_CELL:
            col = int((x - left) // SHIELD_CELL)
            row = int((y - SHIELD_Y) // SHIELD_CELL)
            if shields[i][row][col]:
                shields[i][row][col] = False
                return True
    return False


def draw_player(lcd, px):
    lcd.fill_rect(px + 6, PLAYER_Y, 3, 2, GREEN)
    lcd.fill_rect(px + 1, PLAYER_Y + 2, 13, 3, GREEN)
    lcd.fill_rect(px, PLAYER_Y + 5, PLAYER_W, 4, GREEN)


def play(lcd, btn, sprites):
    score = 0
    lives = 3
    wave = 1
    px = (W - PLAYER_W) // 2
    shields = new_shields()

    def start_wave(w):
        return ([[True] * COLS for _ in range(ROWS)],
                20.0, 36 + min(w - 1, 4) * 8)

    alive, fx, fy = start_wave(wave)
    direction = 1
    anim = 0
    last_step = time.ticks_ms()
    bullet = None                 # your shot: [x, y]
    alien_bullets = []            # [[x, y], ...]
    ufo = None                    # [x, dx]
    boom = None                   # [x, y, until_ms]

    while True:
        btn.update()
        now = time.ticks_ms()
        if btn.pressed("B"):
            return None

        # --- you ---
        if btn.held("LEFT"):
            px -= PLAYER_SPEED
        if btn.held("RIGHT"):
            px += PLAYER_SPEED
        px = max(0, min(px, W - PLAYER_W))
        if btn.pressed("A") and bullet is None:
            bullet = [px + PLAYER_W // 2, PLAYER_Y - 2]

        count = sum(row.count(True) for row in alive)

        # --- the formation steps sideways, faster as it shrinks ---
        step_ms = max(25, 20 + count * 12 - (wave - 1) * 40)
        if time.ticks_diff(now, last_step) >= step_ms:
            last_step = now
            anim ^= 1
            cols_alive = [c for c in range(COLS) if any(alive[r][c] for r in range(ROWS))]
            left_edge = fx + cols_alive[0] * SPACE_X
            right_edge = fx + cols_alive[-1] * SPACE_X + ALIEN_W
            if (direction > 0 and right_edge + STEP > W - 2) or \
               (direction < 0 and left_edge - STEP < 2):
                fy += DROP
                direction = -direction
            else:
                fx += STEP * direction

            # Has the lowest alien reached the shields?
            rows_alive = [r for r in range(ROWS) if any(alive[r])]
            if fy + rows_alive[-1] * SPACE_Y + ALIEN_H >= SHIELD_Y:
                return score

        # --- aliens shoot back ---
        if len(alien_bullets) < 3 and random.random() < 0.02 + wave * 0.005:
            cols_alive = [c for c in range(COLS) if any(alive[r][c] for r in range(ROWS))]
            c = random.choice(cols_alive)
            r = max(r for r in range(ROWS) if alive[r][c])     # lowest in that column
            alien_bullets.append([fx + c * SPACE_X + ALIEN_W // 2,
                                  fy + r * SPACE_Y + ALIEN_H])

        # --- mystery ship ---
        if ufo is None and random.random() < 0.002:
            ufo = [-24.0, 1.5] if random.random() < 0.5 else [float(W), -1.5]
        if ufo is not None:
            ufo[0] += ufo[1]
            if ufo[0] < -30 or ufo[0] > W + 6:
                ufo = None

        # --- your bullet ---
        if bullet is not None:
            bullet[1] -= BULLET_SPEED
            bx, by = bullet
            if by < 16:
                bullet = None
            elif hit_shield(shields, bx, by):
                bullet = None
            elif ufo is not None and ufo[0] <= bx <= ufo[0] + 24 and 18 <= by <= 26:
                score += 100
                boom = [int(ufo[0]) + 8, 18, time.ticks_add(now, 300)]
                ufo = None
                bullet = None
            else:
                c = int((bx - fx) // SPACE_X)
                r = int((by - fy) // SPACE_Y)
                if (0 <= c < COLS and 0 <= r < ROWS and alive[r][c]
                        and bx - fx - c * SPACE_X < ALIEN_W
                        and by - fy - r * SPACE_Y < ALIEN_H):
                    alive[r][c] = False
                    score += ROW_TYPES[r][2]
                    boom = [int(fx + c * SPACE_X), int(fy + r * SPACE_Y),
                            time.ticks_add(now, 150)]
                    bullet = None
                    if count - 1 == 0:          # wave cleared
                        wave += 1
                        alive, fx, fy = start_wave(wave)
                        direction = 1
                        alien_bullets = []

        # --- alien bullets ---
        hit_you = False
        for b in alien_bullets:
            b[1] += ALIEN_BULLET_SPEED
        kept = []
        for b in alien_bullets:
            if b[1] > H or hit_shield(shields, b[0], b[1]):
                continue
            if px <= b[0] <= px + PLAYER_W and PLAYER_Y <= b[1] <= PLAYER_Y + 9:
                hit_you = True
                continue
            kept.append(b)
        alien_bullets = kept

        if hit_you:
            lives -= 1
            alien_bullets = []
            bullet = None
            # Flash the ship to show the hit
            for i in range(6):
                lcd.fill_rect(0, PLAYER_Y, W, 10, BLACK)
                if i % 2 == 0:
                    lcd.fill_rect(px, PLAYER_Y, PLAYER_W, 9, RED)
                lcd.show()
                time.sleep_ms(120)
            if lives == 0:
                return score
            last_step = time.ticks_ms()
            continue

        # --- draw ---
        lcd.fill(BLACK)
        lcd.text("Score %d" % score, 4, 4, WHITE)
        lcd.text("Lives %d" % lives, 170, 4, WHITE)

        if ufo is not None:
            ux = int(ufo[0])
            lcd.fill_rect(ux + 6, 18, 12, 3, RED)
            lcd.fill_rect(ux, 21, 24, 4, RED)
            lcd.fill_rect(ux + 4, 25, 16, 2, RED)

        for r in range(ROWS):
            fb = sprites[r][anim][0]
            y = int(fy + r * SPACE_Y)
            for c in range(COLS):
                if alive[r][c]:
                    lcd.blit(fb, int(fx + c * SPACE_X), y, BLACK)

        if boom is not None:
            if time.ticks_diff(boom[2], now) > 0:
                x, y = boom[0], boom[1]
                lcd.fill_rect(x + 6, y, 4, 12, ORANGE)
                lcd.fill_rect(x, y + 4, 16, 4, ORANGE)
            else:
                boom = None

        for i, left in enumerate(SHIELD_X):
            for row in range(SHIELD_ROWS):
                for col in range(SHIELD_COLS):
                    if shields[i][row][col]:
                        lcd.fill_rect(left + col * SHIELD_CELL, SHIELD_Y + row * SHIELD_CELL,
                                      SHIELD_CELL, SHIELD_CELL, GREEN)

        draw_player(lcd, px)
        if bullet is not None:
            lcd.fill_rect(int(bullet[0]), int(bullet[1]), 2, 6, WHITE)
        for b in alien_bullets:
            lcd.fill_rect(int(b[0]), int(b[1]), 2, 6, YELLOW)
        lcd.hline(0, H - 4, W, GREY)
        lcd.show()

        time.sleep_ms(8)
