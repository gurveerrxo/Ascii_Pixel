import sys
from pathlib import Path
import cv2
import pygame

# Settings
BASE_DIR = Path(__file__).resolve().parent
# create folder "media" and place and rename your video as "vid.mov"
VIDEO_PATH = str(BASE_DIR / "media" / "vid.mov")
COLS = 220
ASCII_CHARS = " .:-=+*#%@"

# Initialize pygame
pygame.init()

font = pygame.font.SysFont("Courier New", 4, bold=True)
CELL_W = font.size("A")[0]
CELL_H = font.get_linesize()

# Open video
cap = cv2.VideoCapture(VIDEO_PATH)

if not cap.isOpened():
    print("Cannot open video!")
    sys.exit()

fps = cap.get(cv2.CAP_PROP_FPS)
if fps <= 0:
    fps = 30

# Read first frame
ret, frame = cap.read()

if not ret:
    print("No video frames!")
    sys.exit()

h, w = frame.shape[:2]
video_ratio = w / h

ROWS = max(int(COLS * h / w * CELL_W / CELL_H), 1)

info = pygame.display.Info()
init_w = min(COLS * CELL_W, info.current_w) if info.current_w > 0 else COLS * CELL_W
init_h = min(ROWS * CELL_H, info.current_h) if info.current_h > 0 else ROWS * CELL_H

screen = pygame.display.set_mode(
    (init_w, init_h),
    pygame.RESIZABLE,
)

pygame.display.set_caption("Colorful ASCII Video")

clock = pygame.time.Clock()
max_index = len(ASCII_CHARS) - 1

running = True

while running:

    for event in pygame.event.get():
        if event.type == pygame.VIDEORESIZE:
            win_w = max(event.w, CELL_W * 20)
            win_h = max(event.h, CELL_H * 10)
            screen = pygame.display.set_mode((win_w, win_h), pygame.RESIZABLE)

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False

    if not ret:
        break

    win_w, win_h = screen.get_size()
    max_cols = max(win_w // CELL_W, 1)
    max_rows = max(win_h // CELL_H, 1)

    grid_ratio_at_max_cols = (max_cols * CELL_W) / (max_rows * CELL_H)
    if grid_ratio_at_max_cols > video_ratio:
        rows = max_rows
        cols = max(int(round(rows * video_ratio * (CELL_H / CELL_W))), 1)
    else:
        cols = max_cols
        rows = max(int(round(cols / video_ratio * (CELL_W / CELL_H))), 1)

    offset_x = (win_w - cols * CELL_W) // 2
    offset_y = (win_h - rows * CELL_H) // 2

    # Resize frame
    small = cv2.resize(
        frame, (cols, rows),
        interpolation=cv2.INTER_AREA
    )

    # Convert to RGB
    rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)

    # Grayscale for character selection
    gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)

    rows, cols = gray.shape

    screen.fill((0, 0, 0))

    for y in range(rows):
        py = offset_y + y * CELL_H
        gray_row = gray[y]
        rgb_row = rgb[y]
        for x in range(cols):
            brightness = int(gray_row[x])
            index = brightness * max_index // 255
            char = ASCII_CHARS[index]

            if char != " ":
                r, g, b = rgb_row[x]
                text = font.render(
                    char, True, (int(r), int(g), int(b))
                )
                screen.blit(
                    text,
                    (offset_x + x * CELL_W, py)
                )

    pygame.display.flip()

    clock.tick(fps)

    ret, frame = cap.read()
    if not ret:
        cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
        ret, frame = cap.read()


cap.release()
pygame.quit()
