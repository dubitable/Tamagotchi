import board, displayio, terminalio  # type: ignore
from adafruit_display_text import label  # type: ignore
from fourwire import FourWire  # type: ignore
import adafruit_st7735r  # type: ignore

import analogio, time, random
from board import A2


class Screen:
    def __init__(
        self,
        spi=board.SPI(),
        tft_cs=board.D9,
        tft_dc=board.D10,
        reset=board.D6,
        width=128,
        height=128,
        rotation=180,
        colstart=2,
        rowstart=3,
    ):
        displayio.release_displays()

        self.spi = spi
        self.tft_cs = tft_cs
        self.tft_dc = tft_dc
        self.reset = reset

        self.width = width
        self.height = height

        self.display_bus = FourWire(
            spi, command=tft_dc, chip_select=tft_cs, reset=reset
        )

        self.display = adafruit_st7735r.ST7735R(
            self.display_bus,
            width=width,
            height=height,
            rotation=rotation,
            colstart=colstart,
            rowstart=rowstart,
        )

        self.splash = displayio.Group()
        self.display.root_group = self.splash

    def draw_rect(self, x, y, w, h, color):
        color_bitmap = displayio.Bitmap(w, h, 1)
        color_palette = displayio.Palette(1)
        color_palette[0] = color

        sprite = displayio.TileGrid(color_bitmap, pixel_shader=color_palette, x=x, y=y)

        self.splash.append(sprite)

    def draw_text(self, text, x, y, scale=1, color=0xFFFF00):
        text_group = displayio.Group(scale=scale, x=x, y=y)
        text_area = label.Label(terminalio.FONT, text=text, color=color)

        text_group.append(text_area)
        self.splash.append(text_group)

    def erase(self):
        self.draw_rect(0, 0, self.width, self.height, 0xFFFFFF)

    @staticmethod
    def measure_text(text, scale=1):
        text_area = label.Label(terminalio.FONT, text=text, color=0xFFFFFF)
        _, _, w, h = text_area.bounding_box
        return w * scale, h * scale


class Sprite:
    def __init__(self, tilegrid, x, y, scale):
        self.tilegrid = tilegrid
        self.group = displayio.Group(scale=scale, x=x, y=y)
        self.group.append(self.tilegrid)

    @staticmethod
    def from_file(tilesheet, tile_width, tile_height):
        bitmap = displayio.OnDiskBitmap(tilesheet)
        tilegrid = displayio.TileGrid(
            bitmap,
            pixel_shader=bitmap.pixel_shader,
            tile_width=tile_width,
            tile_height=tile_height,
            width=1,
            height=1,
        )
        return tilegrid


def normalize(value):
    return value / 65535


class Tamagotchi(Sprite):
    GENERAL_1 = 0
    GENERAL_2 = 1
    BADLY_BEHAVED = 2
    HAPPY = 3
    BACK_TURNED = 4
    SAD = 5
    EYES_CLOSED = 6
    BEGGING = 7
    TUG_OF_WAR = 8
    KISSING = 9
    SITTING_1 = 10
    SITTING_2 = 11
    NO = 12
    EATING_1 = 13
    EATING_2 = 14
    ANGRY = 15
    RUNNING_1 = 16
    RUNNING_2 = 17
    RUNNING_3 = 18
    HORRIBLE_FOOD = 19
    UNPLEASANTLY_SURPRISED_1 = 20
    UNPLEASANTLY_SURPRISED_2 = 21
    UNPLEASANTLY_SURPRISED_2 = 22
    BOOTS = 23
    BED_1 = 24
    BED_2 = 25
    TOOTHBRUSH_1 = 26
    TOOTHBRUSH_2 = 27
    BATH_1 = 28
    BATH_2 = 29
    BACKPACK_1 = 30
    BACKPACK_2 = 31
    APPROACHING = 32
    CLOSE_1 = 33
    CLOSE_2 = 34
    WRITING_1 = 35
    WRITING_2 = 36
    THANK_YOU = 37
    BOW_1 = 38
    BOW_2 = 39
    BOWTIE_1 = 40
    BOWTIE_2 = 41
    BUBBLES_1 = 42
    BUBBLES_2 = 43
    HAT_1 = 44
    HAT_2 = 45
    CAPE_1 = 46
    CAPE_2 = 47
    COMPUTER_1 = 48
    COMPUTER_2 = 49
    DARTS_1 = 50
    DARTS_2 = 51
    DRUMS_1 = 52
    DRUMS_2 = 53
    SHAMPOO_1 = 54
    SHAMPOO_2 = 55
    GLASSES = 56
    ROLLER_SKATES_1 = 57
    ROLLER_SKATES_2 = 58
    ROLLER_SKATES_3 = 59
    MARACAS = 60
    GAS_1 = 61
    GAS_2 = 62
    THRONE = 63
    SKATEBOARDER_1 = 64
    SKATEBOARDER_2 = 65
    SUNGLASSES_1 = 66
    SUNGLASSES_2 = 67
    TRUMPET_1 = 68
    TRUMPET_2 = 69
    WEIGHTS_1 = 70
    WEIGHTS_2 = 71
    UFO = 72
    WIG_1 = 73
    WIG_2 = 74
    WINGS_1 = 75
    WINGS_2 = 76

    last = 0

    def __init__(self):
        tilegrid = Sprite.from_file("/data/tilesheet.bmp", 42, 42)
        super().__init__(tilegrid, 0, 0, 3)

    def idle(self, frame):
        frame_count = 12
        if frame % frame_count > frame_count / 2:
            self.tilegrid[0] = self.GENERAL_1
        else:
            self.tilegrid[0] = self.GENERAL_2

    def maracas(self, frame, value, change_score):
        self.tilegrid[0] = self.MARACAS
        if normalize(value) > 0.5:
            self.tilegrid.flip_x = True
            if self.last == 0:
                self.last = 1
                change_score(1)
        else:
            self.tilegrid.flip_x = False
            if self.last == 1:
                self.last = 0
                change_score(1)

    def toothbrush(self, frame, value, change_score):
        if normalize(value) > 0.5:
            self.tilegrid[0] = self.TOOTHBRUSH_2
            if self.last == 0:
                self.last = 1
                change_score(1)
        else:
            self.tilegrid[0] = self.TOOTHBRUSH_1
            if self.last == 1:
                self.last = 0
                change_score(1)

    def bubbles(self, frame, value, change_score):
        if normalize(value) > 0.5:
            self.tilegrid[0] = self.BUBBLES_2
            if self.last == 0:
                self.last = 1
                change_score(1)
        else:
            self.tilegrid[0] = self.BUBBLES_1
            if self.last == 1:
                self.last = 0
                change_score(1)


class ASUFratLeader(Sprite):
    def __init__(self):
        tilegrid = Sprite.from_file("/data/fratleader.bmp", 80, 80)
        super().__init__(tilegrid, 40, 128 - 90, 1)


class Game:
    def __init__(self):
        self.screen = Screen()
        self.screen.erase()

        self.events = ["IDLE", "TOOTHBRUSH", "BUBBLES", "MARACAS", "ASU"]
        # self.events = ["IDLE", "ASU"]
        self.event = self.events[0]

        self.sprite = Tamagotchi()
        self.screen.erase()
        self.screen.splash.append(self.sprite.group)

        self.score = 0
        self.delay = 50

        self.score_group = displayio.Group(scale=2, x=5, y=10)
        score_area = label.Label(terminalio.FONT, text=f"{self.score}", color=0x06402B)
        self.score_group.append(score_area)
        self.screen.splash.append(self.score_group)

        self.timer_group = displayio.Group(scale=2, x=100, y=10)
        timer_area = label.Label(terminalio.FONT, text=f"{self.delay}", color=0x000000)
        self.timer_group.append(timer_area)
        self.screen.splash.append(self.timer_group)

        self.fratleader = ASUFratLeader()
        self.fratleader.group.x = 20
        self.screen.splash.append(self.fratleader.group)

        self.fratleader.group.hidden = True

        self.adc = analogio.AnalogIn(A2)

    def change_score(self, add):
        self.score += add
        self.score_group[0] = label.Label(
            terminalio.FONT, text=f"{self.score}", color=0x000000
        )

    def change_timer(self, frame):
        self.timer_group[0] = label.Label(
            terminalio.FONT, text=f"{int((self.delay - frame) / 5)}", color=0x000000
        )

    def handle_event(self, frame):
        if self.event == "IDLE":
            self.sprite.idle(frame)

        if self.event == "TOOTHBRUSH":
            self.sprite.toothbrush(frame, self.adc.value, self.change_score)

        if self.event == "BUBBLES":
            self.sprite.bubbles(frame, self.adc.value, self.change_score)

        if self.event == "MARACAS":
            self.sprite.maracas(frame, self.adc.value, self.change_score)

        if self.event == "ASU":
            if self.fratleader.group.hidden:
                self.fratleader.group.hidden = False

    def change_event(self):
        self.fratleader.group.hidden = True
        self.sprite.tilegrid.flip_x = False
        if self.event == "IDLE":
            others = [event for event in self.events if event != self.event]
            self.event = random.choice(others)
        else:
            self.event = "IDLE"

        if self.event == "IDLE":
            self.delay = 50
        else:
            self.delay = 100

    def start(self):
        frame = 0

        while True:
            self.handle_event(frame)
            frame = frame + 1

            if frame >= self.delay:
                self.change_event()
                frame = 0

            self.change_timer(frame)
            time.sleep(0.016)
