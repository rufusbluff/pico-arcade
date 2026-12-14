# Pico Arcade

A pocket-sized games console that I soldered together and programmed in MicroPython. It runs eight games from a menu, all within the small memory of a microcontroller.

![Menu](menu.jpg)

## Games

Snake · Pong · Breakout · Tetris · Asteroids · Space Invaders · Racer · Connect 4

Choose a game with the joystick, press **A** to play and **B** to go back to the menu.

![Tetris](tetris.jpg)

## Hardware

- Raspberry Pi Pico 2 (RP2350)
- Waveshare 1.3" 240×240 IPS LCD for Pico, with a joystick and four buttons (A, B, X, Y)
- Male headers, which I soldered onto the Pico

## Files

| File | Purpose |
| --- | --- |
| `main.py` | Game menu; runs automatically when the Pico powers up |
| `lcd.py` | Driver for the 240×240 screen |
| `common.py` | Shared buttons, colours and text helpers |
| `game.py` | Shared game structure |
| `snake.py`, `pong.py`, `breakout.py`, `tetris.py`, `asteroids.py`, `invaders.py`, `racer.py`, `connect4.py` | The eight games |

To run it, copy every `.py` file onto a Pico 2 running MicroPython.

## How I built it

I wrote the code together with an AI coding assistant. I decided what it should do, worked through the code with the assistant, and tested every version on the real hardware, finding faults and checking the fixes until it worked reliably.

## What it involved

- Soldering the headers and assembling the hardware
- Writing each game's logic in MicroPython
- Reading the joystick and buttons in real time
- Drawing to a 240×240 screen fast enough for smooth play on a microcontroller
