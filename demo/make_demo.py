#!/usr/bin/env python3
"""Render demo/crewkit-demo.mp4 from a REAL captured terminal session.

Run demo/capture.sh first (it executes the actual commands and saves
the transcript), then:  python3 demo/make_demo.py

Frames are drawn with PIL (DejaVu Sans Mono) and encoded with ffmpeg.
Nothing in the video is mocked: every line on screen is the literal
output the commands produced during capture.
"""

import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
TRANSCRIPT = HERE / "transcript.txt"
FRAMES = HERE / "frames"
OUT = HERE / "crewkit-demo.mp4"

W, H = 1280, 720
BG = (13, 17, 23)
FG = (230, 237, 243)
DIM = (139, 148, 158)
GREEN = (63, 185, 80)
CYAN = (88, 166, 255)
RED = (248, 81, 73)
FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 17)
FONT_BIG = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 30)
LINE_H = 22
MARGIN = 28
LINES_PER_SCREEN = (H - 2 * MARGIN) // LINE_H


def color_for(line: str):
    if line.startswith("$"):
        return CYAN
    if "PASS" in line or "OK" in line and "Ran" not in line:
        return GREEN
    if "FAIL" in line:
        return RED
    if line.startswith("#") or line.startswith("RESULT"):
        return FG
    return DIM if line.startswith("  ") else FG


def draw_screen(lines, path):
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    y = MARGIN
    for line in lines:
        draw.text((MARGIN, y), line[:118], font=FONT, fill=color_for(line))
        y += LINE_H
    img.save(path)


def draw_card(title, subtitle, path):
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    draw.text((MARGIN, H // 2 - 60), title, font=FONT_BIG, fill=FG)
    y = H // 2 + 10
    for line in subtitle:
        draw.text((MARGIN, y), line, font=FONT, fill=DIM)
        y += LINE_H + 4
    img.save(path)


def main():
    if not TRANSCRIPT.exists():
        sys.exit("transcript.txt missing — run demo/capture.sh first")
    raw = TRANSCRIPT.read_text(encoding="utf-8").splitlines()
    # Paginate: start a new screen at each command line when the current
    # screen is more than half full, so commands stay with their output.
    screens, current = [], []
    for line in raw:
        if line.startswith("$") and len(current) > LINES_PER_SCREEN // 2:
            screens.append(current)
            current = []
        if len(current) >= LINES_PER_SCREEN:
            screens.append(current)
            current = []
        current.append(line)
    if current:
        screens.append(current)

    FRAMES.mkdir(exist_ok=True)
    for old in FRAMES.glob("*.png"):
        old.unlink()

    # (image, seconds) playlist
    playlist = []
    draw_card("CrewKit — spec in, checked crew out",
              ["A one-page spec becomes a planner / builder / checker crew.",
               "Demo: the real CLI, real output, no mock-ups."],
              FRAMES / "f000.png")
    playlist.append((FRAMES / "f000.png", 5))
    for i, screen in enumerate(screens, start=1):
        path = FRAMES / f"f{i:03d}.png"
        draw_screen(screen, path)
        playlist.append((path, 14))
    draw_card("Every number in the report was checked twice.",
              ["The checker re-derives each result independently —",
               "and is the only role that can mark a task done.",
               "",
               "github.com/qiqii90/crewkit  (link placeholder)"],
              FRAMES / "f999.png")
    playlist.append((FRAMES / "f999.png", 7))

    concat = FRAMES / "concat.txt"
    concat.write_text(
        "".join(f"file '{p.name}'\nduration {d}\n" for p, d in playlist)
        + f"file '{playlist[-1][0].name}'\n"
    )
    subprocess.run(
        ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat),
         "-vsync", "vfr", "-pix_fmt", "yuv420p", "-c:v", "libx264",
         "-movflags", "+faststart", str(OUT)],
        check=True, capture_output=True, text=True,
    )
    total = sum(d for _, d in playlist)
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes, ~{total}s, {len(screens)} screens)")


if __name__ == "__main__":
    main()
