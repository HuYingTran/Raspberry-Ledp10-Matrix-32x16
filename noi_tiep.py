import RPi.GPIO as GPIO
import time

# --- Mapping HUB75 ---
PIN_R1, PIN_G1, PIN_B1 = 10, 9, 8
PIN_R2, PIN_G2, PIN_B2 = 7, 27, 11
PIN_A, PIN_B, PIN_C, PIN_D = 22, 23, 24, 25
PIN_CLK, PIN_LAT, PIN_OE = 17, 4, 18

WIDTH, HEIGHT = 64, 16

# --- LED index map ---
led_index_map = [
    [127,126,125,124,123,122,121,120, 111,110,109,108,107,106,105,104,
     95,94,93,92,91,90,89,88, 79,78,77,76,75,74,73,72,
     63,62,61,60,59,58,57,56, 47,46,45,44,43,42,41,40,
     31,30,29,28,27,26,25,24, 15,14,13,12,11,10,9,8
     ],

    [127,126,125,124,123,122,121,120, 111,110,109,108,107,106,105,104,
     95,94,93,92,91,90,89,88, 79,78,77,76,75,74,73,72,
     63,62,61,60,59,58,57,56, 47,46,45,44,43,42,41,40,
     31,30,29,28,27,26,25,24, 15,14,13,12,11,10,9,8
     ],

    [127,126,125,124,123,122,121,120, 111,110,109,108,107,106,105,104,
     95,94,93,92,91,90,89,88, 79,78,77,76,75,74,73,72,
     63,62,61,60,59,58,57,56, 47,46,45,44,43,42,41,40,
     31,30,29,28,27,26,25,24, 15,14,13,12,11,10,9,8
     ],

    [127,126,125,124,123,122,121,120, 111,110,109,108,107,106,105,104,
     95,94,93,92,91,90,89,88, 79,78,77,76,75,74,73,72,
     63,62,61,60,59,58,57,56, 47,46,45,44,43,42,41,40,
     31,30,29,28,27,26,25,24, 15,14,13,12,11,10,9,8
     ],

    [112,113,114,115,116,117,118,119, 96,97,98,99,100,101,102,103,
     80,81,82,83,84,85,86,87, 64,65,66,67,68,69,70,71,
     48,49,50,51,52,53,54,55, 32,33,34,35,36,37,38,39,
     16,17,18,19,20,21,22,23, 0,1,2,3,4,5,6,7],

    [112,113,114,115,116,117,118,119, 96,97,98,99,100,101,102,103,
     80,81,82,83,84,85,86,87, 64,65,66,67,68,69,70,71,
     48,49,50,51,52,53,54,55, 32,33,34,35,36,37,38,39,
     16,17,18,19,20,21,22,23, 0,1,2,3,4,5,6,7],

    [112,113,114,115,116,117,118,119, 96,97,98,99,100,101,102,103,
     80,81,82,83,84,85,86,87, 64,65,66,67,68,69,70,71,
     48,49,50,51,52,53,54,55, 32,33,34,35,36,37,38,39,
     16,17,18,19,20,21,22,23, 0,1,2,3,4,5,6,7],

    [112,113,114,115,116,117,118,119, 96,97,98,99,100,101,102,103,
     80,81,82,83,84,85,86,87, 64,65,66,67,68,69,70,71,
     48,49,50,51,52,53,54,55, 32,33,34,35,36,37,38,39,
     16,17,18,19,20,21,22,23, 0,1,2,3,4,5,6,7],
]


row_map = [3,2,1,0,3,2,1,0,3,2,1,0,3,2,1,0]

# --- GPIO init ---
GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)
pins = [PIN_R1,PIN_G1,PIN_B1,PIN_R2,PIN_G2,PIN_B2,
        PIN_A,PIN_B,PIN_C,PIN_D,PIN_CLK,PIN_LAT,PIN_OE]
for p in pins:
    GPIO.setup(p, GPIO.OUT)
    GPIO.output(p, 0)

def choice_row(row):
    GPIO.output(PIN_A, row & 1)
    GPIO.output(PIN_B, (row >> 1) & 1)
    GPIO.output(PIN_C, (row >> 2) & 1)
    GPIO.output(PIN_D, (row >> 3) & 1)

# --- Framebuffer 32x16 ---
framebuffer = [[0 for _ in range(WIDTH)] for _ in range(HEIGHT)]

def set_pixel(x, y, val=1):
    if 0 <= x < WIDTH and 0 <= y < HEIGHT:
        framebuffer[y][x] = val

def clear():
    for y in range(HEIGHT):
        for x in range(WIDTH):
            framebuffer[y][x] = 0
color = [0,0,0]
# --- Scan display ---
def scan_display():
    for row_logic in range(4):
        shift_data = [0]*128   # bây giờ có 128 bit cho 64 cột
        for y in range(HEIGHT):
            if row_map[y] == row_logic:
                for x in range(WIDTH):
                    if framebuffer[y][x]:
                        if y < 8:
                            shift_data[led_index_map[y%8][x]] = 1
                        else:
                            shift_data[led_index_map[y%8][x]] = 2

        GPIO.output(PIN_OE, 1)
        choice_row(row_logic)

        prev_r1 = prev_g1 = prev_b1 = prev_r2 = prev_g2 = prev_b2 = -1

        for col in range(128):
            if shift_data[col] == 1:
                r1, g1, b1 = color
                r2, g2, b2 = 0, 0, 0
            elif shift_data[col] == 2:
                r1, g1, b1 = 0, 0, 0
                r2, g2, b2 = color
            else:
                r1 = g1 = b1 = r2 = g2 = b2 = 0

            if r1 != prev_r1: GPIO.output(PIN_R1, r1); prev_r1 = r1
            if g1 != prev_g1: GPIO.output(PIN_G1, g1); prev_g1 = g1
            if b1 != prev_b1: GPIO.output(PIN_B1, b1); prev_b1 = b1
            if r2 != prev_r2: GPIO.output(PIN_R2, r2); prev_r2 = r2
            if g2 != prev_g2: GPIO.output(PIN_G2, g2); prev_g2 = g2
            if b2 != prev_b2: GPIO.output(PIN_B2, b2); prev_b2 = b2

            GPIO.output(PIN_CLK, 1)
            GPIO.output(PIN_CLK, 0)

        GPIO.output(PIN_LAT, 1)
        GPIO.output(PIN_LAT, 0)
        GPIO.output(PIN_OE, 0)
        time.sleep(0.001)
        GPIO.output(PIN_OE, 1)


# --- Font 5x7 ---
# Lưu ý: Font đã được sửa lại để cao 7 pixel cho đúng với vòng lặp
font5x7 = {
    'H':[0b1000100, 0b1000100, 0b1111100, 0b1000100, 0b1000100],
    'E':[0b1111100, 0b1000000, 0b1111000, 0b1000000, 0b1111100],
    'L':[0b1000000, 0b1000000, 0b1000000, 0b1000000, 0b1111100],
    'O':[0b0111000, 0b1000100, 0b1000100, 0b1000100, 0b0111000],
    ' ':[0b0000000, 0b0000000, 0b0000000, 0b0000000, 0b0000000]
}

def draw_char(x, y, ch):
    ch = ch.upper()
    if ch not in font5x7:
        ch = ' '
    for col, bits in enumerate(font5x7[ch]):
        for row in range(7):
            if (bits >> 7-row) & 1:
                # Hoàn nguyên về trạng thái ban đầu
                set_pixel(x + row, y + col, 1)
                
def draw_text(x, y, text):
    for i, ch in enumerate(text):
        draw_char(x + i*6, y, ch)

try:
    text = "HELLO"
    text_width = len(text) * 6
    scroll_x = WIDTH
    text_height = 7
    scroll_y = HEIGHT

    horizontal_count = 0
    vertical_count = 0
    scrolling_horizontal = True

    # Bảng màu
    colors = [
        [1,0,0], # đỏ
        [0,1,0], # xanh lá
        [0,0,1], # xanh dương
        [1,1,0], # vàng
        [1,0,1], # tím
        [0,1,1], # cyan
        [1,1,1], # trắng
    ]
    color_index = 0
    color = colors[color_index]

    while True:
        if scrolling_horizontal:
            # --- Cuộn ngang ---
            clear()
            draw_text(scroll_x, 3, text)
            for _ in range(4):
                scan_display()

            scroll_x -= 1
            if scroll_x < -text_width:
                scroll_x = WIDTH
                horizontal_count += 1

                if horizontal_count >= 2:
                    horizontal_count = 0
                    scrolling_horizontal = False
                    scroll_y = HEIGHT

        else:
            # --- Cuộn dọc ---
            clear()
            draw_text(0, scroll_y, text)
            for _ in range(10):
                scan_display()

            scroll_y -= 1
            if scroll_y < -text_height:
                scroll_y = HEIGHT
                vertical_count += 1

                if vertical_count >= 2:
                    vertical_count = 0
                    scrolling_horizontal = True
                    scroll_x = WIDTH

                    # --- Đứng im đổi màu 7 lần ---
                    for i in range(7):
                        start = time.time()
                        while time.time() - start < 2:  # giữ yên 2 giây
                            clear()
                            draw_text(0, 3, text)
                            for _ in range(50):
                                scan_display()
                        # đổi màu
                        color_index = (color_index + 1) % len(colors)
                        color = colors[color_index]

except KeyboardInterrupt:
    print("\nĐang thoát chương trình...")
    GPIO.cleanup()

