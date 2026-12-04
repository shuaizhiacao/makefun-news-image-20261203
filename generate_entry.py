#!/usr/bin/env python3
"""Draw an original Thursday 3 December 2026 newspaper front page.

Build-time only. Pillow is used here and is not imported by main.py.
Flat geometric scenes, no photographs, no network, no third-party art.
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
SERIF_PATH = ROOT / "fonts" / "SourceSerif4[opsz,wght].ttf"
SANS_PATH = ROOT / "fonts" / "SourceSans3[wght].ttf"
OUT = ROOT / "entry.png"

W = H = 1024

# Eight colours for the whole page. A scene uses at most four.
INK = (22, 20, 18)
OX = (128, 28, 26)
SLATE = (72, 78, 86)
STONE = (214, 204, 188)
IVORY = (248, 244, 236)
PAPER = (255, 252, 247)
RULE = (168, 78, 62)
WASH = (232, 222, 208)

_FONT: dict[tuple, ImageFont.FreeTypeFont] = {}


def serif(size: int, weight: int = 650) -> ImageFont.FreeTypeFont:
    opsz = 48 if size >= 28 else max(8, min(48, size))
    key = ("serif", size, weight, opsz)
    face = _FONT.get(key)
    if face is None:
        face = ImageFont.truetype(str(SERIF_PATH), size)
        face.set_variation_by_axes([weight, opsz])
        _FONT[key] = face
    return face


def sans(size: int, weight: int = 560) -> ImageFont.FreeTypeFont:
    key = ("sans", size, weight)
    face = _FONT.get(key)
    if face is None:
        face = ImageFont.truetype(str(SANS_PATH), size)
        face.set_variation_by_axes([weight])
        _FONT[key] = face
    return face


def text_width(face: ImageFont.FreeTypeFont, content: str) -> int:
    return int(round(face.getlength(content)))


def paste(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int],
    content: str,
    face: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int],
    anchor: str = "lt",
) -> None:
    # Solid glyphs. Grey antialiasing dissolves into the paper at 300 px.
    if not content:
        return
    mask = Image.new("L", (1, 1), 0)
    tmp = ImageDraw.Draw(mask)
    bbox = tmp.textbbox((0, 0), content, font=face, anchor=anchor)
    left, top, right, bottom = bbox
    width = max(1, right - left + 2)
    height = max(1, bottom - top + 2)
    mask = Image.new("L", (width, height), 0)
    ImageDraw.Draw(mask).text((2 - left, 2 - top), content, font=face, fill=255, anchor=anchor)
    solid = mask.point(lambda p: 255 if p >= 140 else 0)
    x, y = xy
    origin = (int(x) + left - 2, int(y) + top - 2)
    ink = Image.new("RGB", solid.size, fill)
    draw._image.paste(ink, origin, solid)


def word_gap(face: ImageFont.FreeTypeFont) -> int:
    # Solid glyphs need a real gap. Source Sans spaces collapse at small sizes.
    return max(3, round(face.size * 0.32))


def wrap(content: str, face: ImageFont.FreeTypeFont, limit: int) -> list[str]:
    words = content.split()
    gap = word_gap(face)
    lines: list[str] = []
    current: list[str] = []
    used = 0
    for word in words:
        width = text_width(face, word)
        extra = width if not current else gap + width
        if used + extra <= limit:
            current.append(word)
            used += extra
        else:
            if not current:
                raise SystemExit(f"word too wide: {word} ({width}>{limit})")
            lines.append("\x1f".join(current))
            current = [word]
            used = width
    if current:
        lines.append("\x1f".join(current))
    return lines


def block(
    draw: ImageDraw.ImageDraw,
    text: str,
    face: ImageFont.FreeTypeFont,
    x: int,
    y: int,
    limit: int,
    fill: tuple[int, int, int],
    leading: int,
    max_lines: int | None = None,
) -> int:
    lines = wrap(text, face, limit)
    if max_lines is not None and len(lines) > max_lines:
        raise SystemExit(f"overflow ({len(lines)}>{max_lines}): {text}")
    gap = word_gap(face)
    for line in lines:
        cursor = x
        for word in line.split("\x1f"):
            paste(draw, (cursor, y), word, face, fill)
            cursor += text_width(face, word) + gap
        y += leading
    return y


def hline(draw: ImageDraw.ImageDraw, x0: int, x1: int, y: int, fill, width: int = 1) -> None:
    draw.line((x0, y, x1, y), fill=fill, width=width)


def vline(draw: ImageDraw.ImageDraw, x: int, y0: int, y1: int, fill, width: int = 1) -> None:
    draw.line((x, y0, x, y1), fill=fill, width=width)


# --- small original geometric scenes (at most four colours each) ---

def scene_mall(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    draw.rectangle(box, fill=WASH)
    draw.rectangle((x0, y1 - max(4, h // 8), x1, y1), fill=STONE)
    draw.rectangle((x0 + 4, y0 + h // 3, x0 + w // 3, y1 - 4), fill=IVORY, outline=INK, width=1)
    draw.rectangle((x0 + w // 3 + 4, y0 + h // 4, x1 - 3, y1 - 4), fill=IVORY, outline=INK, width=1)
    draw.polygon(
        [
            (x0 + w // 3 + 4, y0 + h // 4),
            (x0 + w // 2, y0 + 2),
            (x1 - 3, y0 + 2),
            (x1 - 3, y0 + h // 4),
        ],
        fill=OX,
    )
    draw.polygon(
        [
            (x0 + w // 2, y0 + h // 4),
            (x0 + w // 2 + 8, y0 + 4),
            (x0 + w // 2 + 18, y0 + h // 4),
            (x0 + w // 2 + 10, y0 + h // 2),
        ],
        fill=STONE,
        outline=INK,
    )


def scene_climate(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    draw.rectangle(box, fill=WASH)
    base = y1 - 3
    heights = (0.22, 0.32, 0.28, 0.42, 0.55, 0.72, 0.88)
    bar_w = max(3, w // 12)
    gap = max(2, w // 28)
    start = x0 + 4
    for index, frac in enumerate(heights):
        left = start + index * (bar_w + gap)
        if left + bar_w > x1 - 2:
            break
        height = int(h * frac)
        draw.rectangle((left, base - height, left + bar_w, base), fill=OX if index > 4 else INK)
    draw.arc((x1 - w // 3, y0 + 2, x1 - 2, y0 + h // 2), 200, 40, fill=OX, width=2)


def scene_chamber(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    draw.rectangle(box, fill=WASH)
    draw.rectangle((x0 + 3, y0 + 3, x1 - 3, y1 - 3), outline=INK, width=1)
    mid = (x0 + x1) // 2
    for frac in (0.22, 0.38, 0.54):
        radius = int(min(w, h) * frac)
        draw.arc((mid - radius, y1 - 4 - radius, mid + radius, y1 - 4 + radius), 200, 340, fill=INK, width=1)
    draw.rectangle((mid - 5, y0 + 6, mid + 5, y0 + 12), fill=OX)


def scene_tents(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    draw.rectangle(box, fill=WASH)
    water = max(4, h // 5)
    draw.rectangle((x0, y1 - water, x1, y1), fill=SLATE)
    span = max(8, w // 4)
    for i in range(3):
        px = x0 + span // 2 + i * (w // 3)
        draw.polygon(
            [(px, y0 + 3), (px - span // 2, y1 - water), (px + span // 2, y1 - water)],
            fill=IVORY,
            outline=INK,
        )


def scene_house(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    draw.rectangle(box, fill=WASH)
    draw.rectangle((x0, y1 - 4, x1, y1), fill=STONE)
    roof = y0 + h // 2
    draw.polygon([(x0 + 4, roof), (x0 + w // 2, y0 + 3), (x1 - 4, roof)], fill=OX)
    draw.rectangle((x0 + 8, roof, x1 - 8, y1 - 4), fill=IVORY, outline=INK, width=1)
    draw.rectangle((x0 + w // 2 - 4, y1 - h // 3, x0 + w // 2 + 4, y1 - 4), fill=INK)


def scene_register(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    x0, y0, x1, y1 = box
    h = y1 - y0
    draw.rectangle(box, fill=WASH)
    band = max(8, h // 5)
    draw.rectangle((x0, y0, x1, y0 + band), fill=OX)
    if h >= 28:
        paste(draw, (x0 + 2, y0 + 1), "3 DEC", sans(8, 700), IVORY)
    draw.rectangle((x0 + 3, y0 + band + 3, x1 - 3, y1 - 2), fill=IVORY, outline=INK, width=1)
    for row in range(3):
        yy = y0 + band + 8 + row * max(5, (h - band) // 5)
        if yy < y1 - 3:
            draw.line((x0 + 8, yy, x1 - 6, yy), fill=SLATE, width=1)


def scene_ship_quiet(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    """Outline only. A claim, not a confirmed blast."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    draw.rectangle(box, fill=IVORY)
    water = y1 - max(4, h // 5)
    draw.line((x0 + 3, water, x1 - 3, water), fill=SLATE, width=2)
    draw.polygon(
        [
            (x0 + w // 5, water - 2),
            (x0 + w // 3, y0 + h // 3),
            (x1 - w // 5, y0 + h // 3),
            (x1 - w // 6, water - 2),
        ],
        outline=INK,
    )
    draw.rectangle((x0 + w // 2 - 4, y0 + 3, x0 + w // 2 + 6, y0 + h // 3), outline=INK, width=1)


def scene_debris(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    draw.rectangle(box, fill=WASH)
    draw.rectangle((x0 + 6, y0 + h // 2, x1 - 6, y1 - 3), fill=IVORY, outline=INK, width=1)
    draw.polygon([(x0 + w // 4, y0 + 2), (x0 + w // 4 + 5, y0 + 2), (x0 + w // 4 + 2, y0 + h // 3)], fill=OX)
    draw.polygon([(x0 + w // 2, y0 + 4), (x0 + w // 2 + 6, y0 + 6), (x0 + w // 2 + 2, y0 + h // 3)], fill=INK)


def scene_split(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    x0, y0, x1, y1 = box
    mid = (x0 + x1) // 2
    draw.rectangle(box, fill=WASH)
    draw.rectangle((x0 + 3, y0 + 6, mid - 3, y1 - 3), fill=IVORY, outline=INK, width=1)
    draw.rectangle((mid + 3, y0 + 6, x1 - 3, y1 - 3), fill=IVORY, outline=INK, width=1)
    draw.line((mid, y0 + 2, mid, y1 - 2), fill=OX, width=2)


def scene_votes(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    x0, y0, x1, y1 = box
    w = x1 - x0
    draw.rectangle(box, fill=WASH)
    draw.rectangle((x0 + 3, y0 + 8, x1 - 3, y1 - 3), fill=IVORY, outline=INK, width=1)
    draw.rectangle((x0 + 6, y0 + 12, x0 + int(w * 0.62), y1 - 6), fill=OX)
    draw.rectangle((x0 + int(w * 0.66), y0 + 12, x1 - 6, y1 - 6), fill=SLATE)


def scene_shield(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    x0, y0, x1, y1 = box
    mid = (x0 + x1) // 2
    draw.rectangle(box, fill=WASH)
    draw.polygon(
        [(mid, y0 + 3), (x1 - 4, y0 + 10), (x1 - 6, y1 - 8), (mid, y1 - 2), (x0 + 6, y1 - 8), (x0 + 4, y0 + 10)],
        fill=IVORY,
        outline=INK,
    )
    draw.rectangle((mid - 3, y0 + 12, mid + 3, y1 - 8), fill=OX)


def scene_mic(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    x0, y0, x1, y1 = box
    mid = (x0 + x1) // 2
    h = y1 - y0
    draw.rectangle(box, fill=WASH)
    draw.ellipse((mid - 5, y0 + 3, mid + 5, y0 + min(16, h // 2)), fill=OX, outline=INK)
    draw.line((mid, y0 + 14, mid, y1 - 4), fill=INK, width=2)
    draw.rectangle((mid - 8, y1 - 5, mid + 8, y1 - 2), fill=INK)


def scene_car(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    draw.rectangle(box, fill=WASH)
    base = y1 - max(4, h // 5)
    draw.polygon(
        [(x0 + 4, base), (x0 + w // 4, y0 + h // 3), (x0 + w // 2, y0 + h // 4), (x1 - 4, y0 + h // 3), (x1 - 2, base)],
        fill=IVORY,
        outline=INK,
    )
    r = max(3, h // 8)
    draw.ellipse((x0 + w // 4, base - 2, x0 + w // 4 + r, base + r), outline=INK)
    draw.ellipse((x1 - w // 3, base - 2, x1 - w // 3 + r, base + r), outline=INK)


def scene_pay(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=WASH)
    draw.rectangle((x0 + 3, y0 + 4, x1 - 12, y1 - 3), fill=IVORY, outline=INK, width=1)
    draw.rectangle((x1 - 14, y0 + 8, x1 - 3, y1 - 6), fill=OX)
    for i in range(3):
        yy = y0 + 10 + i * max(4, (y1 - y0) // 6)
        if yy < y1 - 5:
            draw.line((x0 + 7, yy, x1 - 18, yy), fill=SLATE, width=1)


def scene_orbit(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    x0, y0, x1, y1 = box
    mid = (x0 + x1) // 2
    cy = (y0 + y1) // 2
    draw.rectangle(box, fill=WASH)
    draw.ellipse((mid - 6, cy - 6, mid + 6, cy + 6), fill=OX)
    draw.arc((x0 + 3, y0 + 3, x1 - 3, y1 - 3), 30, 330, fill=INK, width=1)


def scene_board(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=IVORY)
    cell = max(4, min((x1 - x0) // 5, (y1 - y0) // 5))
    for i in range(4):
        for j in range(4):
            if (i + j) % 2 == 0:
                draw.rectangle((x0 + 2 + i * cell, y0 + 2 + j * cell, x0 + cell + i * cell, y0 + cell + j * cell), fill=STONE)
    draw.ellipse((x0 + 4, y0 + 4, x0 + 10, y0 + 10), fill=OX)


def draw_map(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    """Original block continents. Not a traced atlas. Pins stay inside the box."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    draw.rectangle(box, fill=WASH)

    def pt(fx: float, fy: float) -> tuple[int, int]:
        return (x0 + int(w * fx), y0 + int(h * fy))

    lands = [
        [pt(0.08, 0.22), pt(0.30, 0.16), pt(0.34, 0.42), pt(0.22, 0.48), pt(0.26, 0.82), pt(0.10, 0.86), pt(0.06, 0.50)],
        [pt(0.40, 0.18), pt(0.58, 0.14), pt(0.62, 0.40), pt(0.50, 0.46), pt(0.54, 0.84), pt(0.40, 0.78), pt(0.36, 0.40)],
        [pt(0.66, 0.20), pt(0.92, 0.16), pt(0.96, 0.42), pt(0.80, 0.50), pt(0.68, 0.38)],
    ]
    for poly in lands:
        draw.polygon(poly, fill=STONE, outline=INK)
    for fx, fy, label in (
        (0.18, 0.34, "1"),
        (0.48, 0.28, "2"),
        (0.46, 0.64, "3"),
        (0.78, 0.32, "4"),
        (0.72, 0.44, "5"),
        (0.88, 0.26, "6"),
    ):
        px, py = pt(fx, fy)
        draw.ellipse((px - 5, py - 5, px + 5, py + 5), fill=OX)
        paste(draw, (px, py), label, sans(8, 700), IVORY, anchor="mm")


def status_chip(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    label: str,
    face: ImageFont.FreeTypeFont,
) -> int:
    fill = SLATE if label == "CLAIM" else OX
    # FreeType fonts carry empty space above the ink. Size the chip to the ink.
    left, top, right, bottom = face.getbbox(label)
    pad_x, pad_y = 4, 2
    width = (right - left) + pad_x * 2
    height = (bottom - top) + pad_y * 2
    draw.rectangle((x, y, x + width, y + height), fill=fill)
    paste(draw, (x + pad_x - left, y + pad_y - top), label, face, IVORY)
    return width


def lead_column(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    *,
    kicker: str,
    headline: str,
    facts: list[str],
    source: str,
    status: str,
    scene,
) -> None:
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=PAPER)
    paste(draw, (x0 + 6, y0 + 3), kicker, sans(10, 700), OX)
    scene(draw, (x0 + 6, y0 + 16, x0 + 118, y0 + 62))
    y = block(draw, headline, serif(16, 700), x0 + 124, y0 + 16, x1 - x0 - 130, INK, 18, 3)
    body = sans(11, 560)
    y = max(y + 2, y0 + 66)
    for fact in facts:
        y = block(draw, fact, body, x0 + 6, y, x1 - x0 - 12, INK, 13, 3)
        y += 2
        if y > y1 - 16:
            raise SystemExit(f"lead overflow: {headline} y={y} bot={y1}")
    status_chip(draw, x0 + 6, y1 - 16, status, sans(10, 700))
    paste(draw, (x1 - 6, y1 - 15), source, sans(10, 650), SLATE, anchor="rt")


def module(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    *,
    kicker: str,
    headline: str,
    fact: str,
    source: str,
    status: str,
    scene,
) -> None:
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=PAPER, outline=STONE, width=1)
    paste(draw, (x0 + 4, y0 + 4), kicker, sans(9, 700), OX)
    scene(draw, (x0 + 4, y0 + 16, x0 + 50, y1 - 18))
    hx = x0 + 58
    y = block(draw, headline, serif(14, 700), hx, y0 + 2, x1 - hx - 5, INK, 16, 2)
    room = y1 - 16 - (y + 1)
    max_lines = max(1, room // 12)
    y = block(draw, fact, sans(10, 560), hx, y + 1, x1 - hx - 5, INK, 12, max_lines)
    if y > y1 - 12:
        raise SystemExit(f"module overflow: {headline} y={y} bot={y1}")
    status_chip(draw, x0 + 4, y1 - 14, status, sans(9, 700))
    paste(draw, (x1 - 5, y1 - 14), source, sans(9, 650), SLATE, anchor="rt")


def draw_page() -> Image.Image:
    image = Image.new("RGB", (W, H), IVORY)
    draw = ImageDraw.Draw(image)

    # Masthead, about 0–9%. Date is the largest type on the page.
    draw.rectangle((0, 0, W, 92), fill=OX)
    paste(draw, (16, 4), "DAILY RECORD", sans(12, 700), IVORY)
    count = "26 DATED STORIES  ·  12 REGIONS"
    paste(draw, (1008, 5), count, sans(11, 700), IVORY, anchor="rt")
    paste(draw, (14, 18), "Thursday 3 December 2026", serif(42, 700), PAPER)
    tickers = [
        "KYIV  Obolon mall strike kills five",
        "WMO  strongest El Niño since 1950",
        "INDIA  Rajya Sabha clears seat bills",
    ]
    tx = 16
    ty = 68
    for index, ticker in enumerate(tickers):
        paste(draw, (tx, ty), ticker, sans(11, 650), IVORY)
        tx += text_width(sans(11, 650), ticker) + 16
        if index < 2:
            vline(draw, tx - 9, ty + 1, ty + 12, WASH, 1)

    # Numbers strip.
    draw.rectangle((0, 92, W, 146), fill=PAPER)
    hline(draw, 0, W, 92, INK, 2)
    numbers = [
        ("5", "killed, Obolon mall", "BBC / officials"),
        ("31", "wounded in Kyiv", "mayor said"),
        ("2,800+", "shelters flooded", "UN"),
        ("3,915", "Nepal, declared dead", "authority"),
        ("177–65", "Rajya Sabha", "vote"),
        ("14/28", "states still needed", "ratification"),
    ]
    cell = W // 6
    for index, (figure, label, cue) in enumerate(numbers):
        x = index * cell
        if index:
            vline(draw, x, 108, 158, STONE, 1)
        paste(draw, (x + 6, 94), figure, serif(18, 700), INK)
        paste(draw, (x + 6, 118), label, sans(9, 650), INK)
        paste(draw, (x + 6, 130), cue, sans(8, 600), SLATE)
    hline(draw, 0, W, 146, INK, 1)

    # Timeline. Six verified moments. No invented clocks.
    draw.rectangle((0, 146, W, 192), fill=WASH)
    moments = [
        ("01:59", "Riyadh debris, SPA"),
        ("EARLY", "Nyala suspected, UN"),
        ("MORNING", "Kyiv Obolon, BBC"),
        ("08:43 UTC", "IRGC claim published"),
        ("MORNING", "Jerusalem split, JPost"),
        ("17:48 IST", "Rajya Sabha update"),
    ]
    slot = W // 6
    for index, (when, detail) in enumerate(moments):
        x = 6 + index * slot
        draw.rectangle((x, 150, x + 6, 156), fill=OX)
        if index < 5:
            draw.line((x + 6, 153, x + slot - 4, 153), fill=OX, width=1)
        paste(draw, (x, 158), when, sans(9, 700), INK)
        paste(draw, (x, 172), detail, sans(8, 600), INK)
    hline(draw, 0, W, 192, INK, 1)

    # Three lead columns.
    lead_top = 194
    lead_bot = 430
    col_w = (W - 8) // 3
    leads = [
        dict(
            kicker="KYIV  ·  EUROPE",
            headline="Mall strike kills at least five",
            facts=[
                "Officials said a Thursday morning strike hit an Obolon shopping centre. At least five were killed.",
                "Mayor Klitschko: 31 wounded in Kyiv, in the centre and in Shevchenkivskyi, not all inside the mall.",
                "Germany summoned Russia’s ambassador on Thursday after embassy damage in Wednesday-night strikes.",
            ],
            source="BBC",
            status="CONFIRMED",
            scene=scene_mall,
        ),
        dict(
            kicker="CLIMATE  ·  WMO",
            headline="WMO: strongest El Niño since 1950",
            facts=[
                "Celeste Saulo said the current El Niño is the strongest since 1950, “off our monitoring charts”.",
                "Likely to peak around December or January. Near-100% chance through March 2027; 80% for March–May.",
                "Citing Copernicus: 10 days above 2°C versus the pre-industrial level.",
            ],
            source="WMO",
            status="OFFICIAL",
            scene=scene_climate,
        ),
        dict(
            kicker="INDIA  ·  ASIA",
            headline="Rajya Sabha clears the seat bills",
            facts=[
                "The upper house passed the 132nd Amendment Bill, 177 to 65. None of 242 present abstained. Companion bills also cleared.",
                "Package: about 50% more Lok Sabha and assembly seats, a 33% women’s reserve, and delimitation.",
                "Still needs at least 14 of 28 states before assent. The quota is not in force.",
            ],
            source="Indian Express",
            status="OFFICIAL",
            scene=scene_chamber,
        ),
    ]
    for index, spec in enumerate(leads):
        x0 = 2 + index * col_w
        x1 = x0 + col_w - 4
        lead_column(draw, (x0, lead_top, x1, lead_bot), **spec)
        if index:
            vline(draw, x0 - 2, lead_top, lead_bot, INK, 1)
    hline(draw, 0, W, lead_bot, INK, 2)

    # Map band + two short briefs.
    map_top = 432
    map_bot = 500
    draw.rectangle((0, map_top, W, map_bot), fill=IVORY)
    draw_map(draw, (8, map_top + 4, 118, map_bot - 4))
    legend = ["1 US", "2 Europe", "3 Africa", "4 Gulf", "5 India", "6 E.Asia"]
    for i, item in enumerate(legend):
        paste(draw, (124, map_top + 6 + i * 9), item, sans(8, 650), INK)
    briefs = [
        (
            "FRANCE–DENMARK",
            "OFFICIAL",
            "Macron and Frederiksen agreed a nuclear-deterrence framework beside NATO. No arms stationed in Denmark.",
            "Élysée",
        ),
        (
            "KOSOVO",
            "OFFICIAL",
            "Kosovo declared two UNMIK staff personae non gratae. UN said that doctrine does not apply to its personnel.",
            "UN",
        ),
    ]
    bx = 210
    for title, status, line, source in briefs:
        paste(draw, (bx, map_top + 4), title, sans(10, 700), OX)
        status_chip(draw, bx, map_top + 18, status, sans(8, 700))
        block(draw, line, sans(10, 560), bx + 62, map_top + 18, 310, INK, 12, 3)
        paste(draw, (bx + 300, map_top + 5), source, sans(9, 650), SLATE)
        bx += 404
    hline(draw, 0, W, map_bot, INK, 2)

    # Module grid, 3 x 4. Each cell is tall enough for a full status word.
    grid_top = 502
    grid_bot = 782
    modules = [
        dict(
            kicker="GAZA",
            headline="2,800+ shelters flooded",
            fact="A boy of five reportedly drowned in Al-Qarara. About two thirds live in tents. SG urged Israel to clear aid obstacles.",
            source="UN",
            status="OFFICIAL",
            scene=scene_tents,
        ),
        dict(
            kicker="NYALA",
            headline="Suspected strike, aid house",
            fact="Suspected drone strike on a Nyala guesthouse. Staff reported unharmed. Building badly damaged.",
            source="UN",
            status="OFFICIAL",
            scene=scene_house,
        ),
        dict(
            kicker="NEPAL",
            headline="3 Dec: 3,915 declared dead",
            fact="Thursday register, not a new flood. Toll 5,366, with 623 foreigners. Uprety.",
            source="Hindu / AFP",
            status="OFFICIAL",
            scene=scene_register,
        ),
        dict(
            kicker="HORMUZ",
            headline="IRGC said tanker hit a mine",
            fact="IRGC said an unnamed tanker hit a mine in the eastern Strait and caught fire. A claim, not a confirmed blast.",
            source="Iran Intl",
            status="CLAIM",
            scene=scene_ship_quiet,
        ),
        dict(
            kicker="RIYADH",
            headline="Four hurt by debris, 1:59",
            fact="Civil Defense: debris fell on an office tower after an intercept. Two Saudis, two Egyptian residents injured.",
            source="SPA",
            status="OFFICIAL",
            scene=scene_debris,
        ),
        dict(
            kicker="ISRAEL",
            headline="Six MKs leave Bennett",
            fact="His six MKs in B’Yachad will talk alone with Eisenkot’s Yashar. No government formed.",
            source="JPost",
            status="REPORTED",
            scene=scene_split,
        ),
        dict(
            kicker="UN NEW YORK",
            headline="Assembly adopts 70 texts",
            fact="Military AI 171–4–5, autonomous weapons 168–5–9, outer space 176–2–2.",
            source="UN",
            status="OFFICIAL",
            scene=scene_votes,
        ),
        dict(
            kicker="BRAZIL",
            headline="Alckmin on security PEC",
            fact="Spoke at promulgation: a step to join federal, state and city forces against organised crime.",
            source="Planalto",
            status="OFFICIAL",
            scene=scene_shield,
        ),
        dict(
            kicker="ACCRA",
            headline="WHO backs a health reset",
            fact="From Geneva, he backed the Accra Reset. Intent declared. Memos not yet signed.",
            source="WHO",
            status="OFFICIAL",
            scene=scene_mic,
        ),
        dict(
            kicker="JAPAN",
            headline="Elgrand is Car of the Year",
            fact="Nissan: all-new Elgrand wins 2026–2027 Japan Car of the Year. Seventh title, first since Sakura.",
            source="Nissan",
            status="OFFICIAL",
            scene=scene_car,
        ),
        dict(
            kicker="EURO AREA",
            headline="ECB signs a payments memo",
            fact="Will reuse EPC standards, including QR pay, for online digital-euro work. Not launched.",
            source="ECB",
            status="OFFICIAL",
            scene=scene_pay,
        ),
        dict(
            kicker="UNITED STATES",
            headline="Glaze to leave NASA",
            fact="Lori Glaze retires 31 Dec after 19 years. Montalbano acts from 1 January.",
            source="NASA",
            status="OFFICIAL",
            scene=scene_orbit,
        ),
    ]
    cols = 3
    rows = 4
    gap_x = 3
    gap_y = 3
    mod_w = (W - 8 - gap_x * (cols - 1)) // cols
    mod_h = (grid_bot - grid_top - gap_y * (rows - 1)) // rows
    for index, spec in enumerate(modules):
        col = index % cols
        row = index // cols
        x0 = 4 + col * (mod_w + gap_x)
        y0 = grid_top + row * (mod_h + gap_y)
        module(draw, (x0, y0, x0 + mod_w, y0 + mod_h), **spec)
    hline(draw, 0, W, grid_bot, INK, 2)

    # One-line tail. Four rows, three columns, each item in its own slot.
    tail_top = 784
    tail_bot = 952
    draw.rectangle((0, tail_top, W, tail_bot), fill=PAPER)
    paste(draw, (12, tail_top + 4), "ALSO ON 3 DECEMBER", sans(11, 700), OX)
    tails = [
        "Security Council: SG cites IMO year totals, 150 ship attacks, 26 seafarers killed, 50+ hurt. Not a 3 Dec toll. UN",
        "Geneva Game 8: Gukesh (White) and Sindarov draw in 41 moves. Match 5–3 Sindarov. Game 9 is Friday. FIDE",
        "Delhi court issues a fresh non-bailable warrant for YouTuber Dhruv Rathee in a 2018 defamation case. The Hindu",
        "Delhi Police file two FIRs after homes of DMK MPs Kanimozhi and A. Raja are defaced; two arrested. The Hindu",
        "Supreme Court refuses to bar seven Rajya Sabha MPs who left AAP from voting on the delimitation bills. The Hindu",
        "Commerce ministry: India–US talks during a USTR visit ending 2 December were “positive”. The Hindu",
        "Supreme Court dismisses a plea to suspend the certificate of Ramayana: Rise of a Legend. The Hindu",
        "RJD chief Lalu Prasad seeks details from the Lok Sabha Speaker after reported cross-voting by party MPs. The Hindu",
        "UN marks the International Day of Persons with Disabilities. UN",
        "Eisenkot has until Sunday to say he has a government or to ask 14 more days. None formed yet. JPost",
        "UNMIK learned of the persona non grata notices through social media, the spokesman said. UN",
        "Germany summoned Russia’s ambassador Thursday after embassy damage in Wednesday-night strikes. BBC",
    ]
    # Three columns, ~11–12 px.
    face = sans(12, 560)
    col_count = 3
    col_w_tail = (W - 16) // col_count
    per_col = 4
    for index, line in enumerate(tails):
        col = index // per_col
        row = index % per_col
        x = 8 + col * col_w_tail
        y = tail_top + 20 + row * 36
        block(draw, line, face, x, y, col_w_tail - 12, INK, 14, 2)
    hline(draw, 0, W, tail_bot, INK, 2)

    # 93–100% date check + legend.
    draw.rectangle((0, tail_bot, W, H), fill=INK)
    paste(
        draw,
        (12, 962),
        "DATE CHECK   Every item happened or was first reported on 3 Dec 2026.",
        sans(12, 700),
        PAPER,
    )
    legend_bits = [
        ("OFFICIAL", "institution record"),
        ("CONFIRMED", "checked report"),
        ("REPORTED", "published account"),
        ("CLAIM", "one side’s statement"),
    ]
    lx = 12
    for name, gloss in legend_bits:
        paste(draw, (lx, 984), name, sans(11, 700), WASH)
        lx += text_width(sans(11, 700), name) + 6
        paste(draw, (lx, 984), gloss, sans(11, 500), STONE)
        lx += text_width(sans(11, 500), gloss) + 18
    paste(
        draw,
        (12, 1002),
        "Scenes are editorial artwork, not photographs.",
        sans(11, 650),
        PAPER,
    )
    return image


def main() -> None:
    image = draw_page()
    image.save(OUT, "PNG", optimize=True)
    if image.size != (1024, 1024):
        raise SystemExit(f"bad size {image.size}")
    size = OUT.stat().st_size
    if size > 1_048_576:
        raise SystemExit(f"entry.png exceeds 1 MiB: {size}")
    print(f"wrote {OUT} {size} bytes")


if __name__ == "__main__":
    main()
