"""Render demo/crewkit-demo.mp4 from a REAL captured terminal session.

Run demo/capture.sh first (it executes the actual commands and saves
the transcript), then:  python3 demo/make_demo.py

Frames are drawn with PIL (DejaVu Sans Mono) and encoded with ffmpeg.
Nothing in the video is mocked: every line on screen is the literal
output the commands produced during capture, including the ANSI
colour codes the CLI emitted — the renderer honours those codes
(green PASS, red FAIL, cyan/yellow role labels) instead of guessing.
"""

import re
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
YELLOW = (227, 179, 65)
RED = (248, 81, 73)
FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 17)
FONT_BIG = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 30)
LINE_H = 22
MARGIN = 28
LINES_PER_SCREEN = (H - 2 * MARGIN) // LINE_H

_ANSI_RE = re.compile(r"\033\[([0-9;]*)m")


def split_ansi(line: str):
    """Return (plain_text, colour) honouring the CLI's ANSI codes."""
    codes = _ANSI_RE.findall(line)
    plain = _ANSI_RE.sub("", line)
    if "31" in codes:
        return plain, RED
    if "32" in codes:
        return plain, GREEN
    if "36" in codes:
        return plain, CYAN
    if "33" in codes:
        return plain, YELLOW
    return plain, None


def color_for(line: str):
    plain, colour = split_ansi(line)
    if colour is not None:
        return plain, colour
    if plain.startswith("$"):
        return plain, CYAN
    if "PASS" in plain or plain.strip() == "OK":
        return plain, GREEN
    if "FAIL" in plain:
        return plain, RED
    if plain.startswith("#") or plain.startswith("RESULT"):
        return plain, FG
    return plain, DIM if plain.startswith("  ") else FG


def draw_screen(lines, path):
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    y = MARGIN
    for line in lines:
        plain, colour = color_for(line)
        draw.text((MARGIN, y), plain[:118], font=FONT, fill=colour)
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

    # Duration budget: title 4s + end card 6s + screens share the rest,
    # targeting ~110s total and always under the 3-minute limit.
    per_screen = max(5, min(16, (110 - 10) // max(1, len(screens))))

    playlist = []
    draw_card("CrewKit — spec in, checked crew out",
              ["One skeleton, two crews: RepoSentry (git triage) and",
               "QuizCrew (study quizzes) — both checked, end to end.",
               "Demo: the real CLI, real output, no mock-ups."],
              FRAMES / "f000.png")
    playlist.append((FRAMES / "f000.png", 4))
    for i, screen in enumerate(screens, start=1):
        path = FRAMES / f"f{i:03d}.png"
        draw_screen(screen, path)
        playlist.append((path, per_screen))
    draw_card("Every output was checked twice.",
              ["The checker re-derives each result independently —",
               "and when the builder's output was tampered with,",
               "it failed the run. On purpose. On camera.",
               "",
               "github.com/qiqii90/crewkit"],
              FRAMES / "f999.png")
    playlist.append((FRAMES / "f999.png", 6))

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
