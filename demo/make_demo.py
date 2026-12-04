"""Render demo/crewkit-demo.mp4 from a REAL captured terminal session.

Run demo/capture.sh first (it executes the actual commands and saves
the transcript), then:  python3 demo/make_demo.py

Frames are drawn with PIL (DejaVu Sans Mono) and encoded with ffmpeg.
Nothing in the video is mocked: every line on screen is the literal
output the commands produced during capture, including the ANSI
colour codes the CLI emitted — the renderer honours those codes
(green PASS, red FAIL, cyan/yellow role labels) instead of guessing.

Long lines are wrapped to the frame width, never truncated, and
screens with no visible text are dropped, so the video never shows
a blank stretch. Screen durations scale with how much text a screen
carries; the whole video targets 75–95 seconds.
"""

import re
import subprocess
import sys
import textwrap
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
# Widest run of monospace characters that fits between the margins.
MAX_CHARS = int((W - 2 * MARGIN) / FONT.getlength("0"))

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


def display_lines(raw):
    """Transcript lines -> (text, colour, is_command) rows, wrapped to
    the frame width so nothing is ever cut off at the right edge."""
    rows = []
    for line in raw:
        plain, colour = color_for(line)
        if not plain.strip():
            rows.append(("", colour, False))
            continue
        indent = "  " if plain.startswith(" ") else ""
        wrapped = textwrap.wrap(
            plain,
            width=MAX_CHARS,
            break_long_words=True,
            break_on_hyphens=False,
            subsequent_indent=indent,
        ) or [""]
        for i, chunk in enumerate(wrapped):
            rows.append((chunk, colour, line.startswith("$") and i == 0))
    return rows


def paginate(rows):
    """Group rows into screens: a command starts a new screen when the
    current one is more than half full. Blank-only screens are dropped
    and each screen is trimmed of leading/trailing blank rows."""
    screens, current = [], []
    for row in rows:
        if row[2] and len(current) > LINES_PER_SCREEN // 2:
            screens.append(current)
            current = []
        if len(current) >= LINES_PER_SCREEN:
            screens.append(current)
            current = []
        current.append(row)
    if current:
        screens.append(current)
    cleaned = []
    for screen in screens:
        while screen and not screen[0][0].strip():
            screen = screen[1:]
        while screen and not screen[-1][0].strip():
            screen = screen[:-1]
        if any(text.strip() for text, _, _ in screen):
            cleaned.append(screen)
    return cleaned


def draw_screen(rows, path):
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    y = MARGIN
    for text, colour, _ in rows:
        draw.text((MARGIN, y), text, font=FONT, fill=colour)
        y += LINE_H
    img.save(path)


def draw_card(title, subtitle, path, bright=()):
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    draw.text((MARGIN, H // 2 - 60), title, font=FONT_BIG, fill=FG)
    y = H // 2 + 10
    for i, line in enumerate(subtitle):
        draw.text((MARGIN, y), line, font=FONT,
                  fill=FG if i in bright else DIM)
        y += LINE_H + 4
    img.save(path)


def main():
    if not TRANSCRIPT.exists():
        sys.exit("transcript.txt missing — run demo/capture.sh first")
    raw = TRANSCRIPT.read_text(encoding="utf-8").splitlines()
    screens = paginate(display_lines(raw))

    FRAMES.mkdir(exist_ok=True)
    for old in FRAMES.glob("*.png"):
        old.unlink()

    # Duration budget: title 4s + end card 5s + screens share the
    # rest. A screen's time scales with its non-blank line count;
    # the total is then fitted into the 75–95s window.
    durations = []
    for screen in screens:
        nonblank = sum(1 for text, _, _ in screen if text.strip())
        durations.append(min(12.0, max(5.0, 3.5 + 0.38 * nonblank)))
    total = 4 + sum(durations) + 5
    if total > 95:
        scale = (95 - 9) / sum(durations)
        durations = [max(4.0, d * scale) for d in durations]
    elif total < 80 and durations:
        scale = min(2.2, (84 - 9) / sum(durations))
        durations = [min(17.0, d * scale) for d in durations]

    playlist = []
    draw_card("CrewKit — spec in, checked crew out",
              ["One skeleton, two crews: RepoSentry (git triage) and",
               "QuizCrew (study quizzes) — both checked, end to end.",
               "Demo: the real CLI, real output, no mock-ups."],
              FRAMES / "f000.png")
    playlist.append((FRAMES / "f000.png", 4))
    for i, (screen, dur) in enumerate(zip(screens, durations), start=1):
        path = FRAMES / f"f{i:03d}.png"
        draw_screen(screen, path)
        playlist.append((path, round(dur, 2)))
    draw_card("Every output was checked twice.",
              ["The checker re-derives each result independently —",
               "and when the builder's output was tampered with,",
               "it failed the run. On purpose. On camera.",
               "",
               "github.com/qiqii90/crewkit"],
              FRAMES / "f999.png", bright={4})
    playlist.append((FRAMES / "f999.png", 5))

    # Encode each still as its own fixed-length segment, then join the
    # segments. (The concat demuxer's per-file `duration` directive is
    # unreliable for still images — it silently stretched the closing
    # card and dropped a screen in earlier renders. Segment lengths
    # set with -t are exact.)
    segments = []
    for i, (path, dur) in enumerate(playlist):
        seg = FRAMES / f"seg{i:03d}.mp4"
        subprocess.run(
            ["ffmpeg", "-y", "-loop", "1", "-framerate", "30",
             "-i", str(path), "-t", str(dur),
             "-pix_fmt", "yuv420p", "-c:v", "libx264", "-r", "30",
             str(seg)],
            check=True, capture_output=True, text=True,
        )
        segments.append(seg)
    concat = FRAMES / "concat.txt"
    concat.write_text("".join(f"file '{s.name}'\n" for s in segments))
    subprocess.run(
        ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat),
         "-c", "copy", "-movflags", "+faststart", str(OUT)],
        check=True, capture_output=True, text=True,
    )
    for seg in segments:
        seg.unlink()
    total = sum(d for _, d in playlist)
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes, ~{total:.0f}s, {len(screens)} screens)")


if __name__ == "__main__":
    main()
