# lcd.py - driver for the Waveshare Pico-LCD-1.3 (240x240 ST7789, SPI)
# Save this file ON THE PICO as lcd.py
# Pins from the Waveshare wiki: DIN=GP11, CLK=GP10, CS=GP9, DC=GP8, RST=GP12, BL=GP13

from machine import Pin, SPI
import framebuf
import time

PIN_MOSI = 11
PIN_SCK = 10
PIN_CS = 9
PIN_DC = 8
PIN_RST = 12
PIN_BL = 13


def color(r, g, b):
    """Turn normal 0-255 red/green/blue into the colour number the screen expects."""
    c = ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)
    # The screen wants the two bytes the other way round from framebuf, so swap them
    return ((c & 0xFF) << 8) | (c >> 8)


class LCD(framebuf.FrameBuffer):
    def __init__(self):
        self.width = 240
        self.height = 240

        self.cs = Pin(PIN_CS, Pin.OUT, value=1)
        self.dc = Pin(PIN_DC, Pin.OUT, value=1)
        self.rst = Pin(PIN_RST, Pin.OUT, value=1)
        self.bl = Pin(PIN_BL, Pin.OUT, value=1)  # backlight on

        self.spi = SPI(1, baudrate=62_500_000, polarity=0, phase=0,
                       sck=Pin(PIN_SCK), mosi=Pin(PIN_MOSI), miso=None)

        # One 16-bit colour per pixel: 240 x 240 x 2 bytes
        self.buffer = bytearray(self.width * self.height * 2)
        super().__init__(self.buffer, self.width, self.height, framebuf.RGB565)

        self._init_display()

    # --- low-level helpers ---
    def _cmd(self, cmd, data=None):
        self.cs(0)
        self.dc(0)                    # 0 = command
        self.spi.write(bytearray([cmd]))
        if data is not None:
            self.dc(1)                # 1 = data
            self.spi.write(bytearray(data))
        self.cs(1)

    def _init_display(self):
        # Hardware reset
        self.rst(1)
        time.sleep_ms(10)
        self.rst(0)
        time.sleep_ms(10)
        self.rst(1)
        time.sleep_ms(120)

        self._cmd(0x36, [0x70])                    # orientation (matches Waveshare demo)
        self._cmd(0x3A, [0x05])                    # 16-bit colour
        self._cmd(0xB2, [0x0C, 0x0C, 0x00, 0x33, 0x33])
        self._cmd(0xB7, [0x35])
        self._cmd(0xBB, [0x19])
        self._cmd(0xC0, [0x2C])
        self._cmd(0xC2, [0x01])
        self._cmd(0xC3, [0x12])
        self._cmd(0xC4, [0x20])
        self._cmd(0xC6, [0x0F])
        self._cmd(0xD0, [0xA4, 0xA1])
        self._cmd(0x21)                            # colour inversion on (needed for IPS panels)
        self._cmd(0x11)                            # wake up
        time.sleep_ms(120)
        self._cmd(0x29)                            # display on

    # --- the one you call every frame ---
    def show(self):
        """Send the whole drawing buffer to the screen."""
        self._cmd(0x2A, [0x00, 0x00, 0x00, 0xEF])  # columns 0-239
        self._cmd(0x2B, [0x00, 0x00, 0x00, 0xEF])  # rows 0-239
        self.cs(0)
        self.dc(0)
        self.spi.write(bytearray([0x2C]))          # "write memory"
        self.dc(1)
        self.spi.write(self.buffer)
        self.cs(1)
