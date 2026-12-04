#!/usr/bin/env python3
"""Draw the Thursday 3 December 2026 illustrated briefing.

Build-time only. Pillow is required here and is not used by main.py.
The picture is flat geometric artwork: six design colours, no photographs,
no logos, no borrowed characters. Text antialiasing adds edge blends.

Stories 8–10 are left off the page so the date, the number strip, the two
lead headlines, and the badge marks stay legible when the page is narrowed.
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
SERIF_PATH = ROOT / "fonts" / "SourceSerif4[opsz,wght].ttf"
SANS_PATH = ROOT / "fonts" / "SourceSans3[wght].ttf"

W = H = 1024

# Design palette. Seven flat colours, under the eight-colour cap.
INK = (22, 20, 18)
IVORY = (246, 241, 232)
DEEP = (232, 224, 210)
MAROON = (122, 36, 32)
SLATE = (90, 92, 98)
NAVY = (36, 52, 78)
TEAL = (42, 96, 92)

_FONT: dict[tuple, ImageFont.FreeTypeFont] = {}


def serif(size: int, weight: int = 700) -> ImageFont.FreeTypeFont:
    opsz = 60 if size >= 36 else max(8, min(60, size))
    key = ("serif", size, weight, opsz)
    face = _FONT.get(key)
    if face is None:
        face = ImageFont.truetype(str(SERIF_PATH), size)
        face.set_variation_by_axes([weight, opsz])
        _FONT[key] = face
    return face


def sans(size: int, weight: int = 500) -> ImageFont.FreeTypeFont:
    key = ("sans", size, weight)
    face = _FONT.get(key)
    if face is None:
        face = ImageFont.truetype(str(SANS_PATH), size)
        face.set_variation_by_axes([weight])
        _FONT[key] = face
    return face


def tw(face: ImageFont.FreeTypeFont, content: str) -> int:
    return int(round(face.getlength(content)))


def gap_for(face: ImageFont.FreeTypeFont) -> int:
    """Clear pixels between word ink. Source Sans at body size has a space
    of about 3px, and several glyphs overhang their advance, so a font space
    collapses. Body lines keep a fixed clear gap instead.
    """
    return max(5, round(face.size * 0.42))


def ink_box(face: ImageFont.FreeTypeFont, word: str) -> tuple[int, int]:
    left, _top, right, _bottom = face.getbbox(word)
    return left, right


def ink_span(face: ImageFont.FreeTypeFont, words: list[str], gap: int) -> int:
    total = 0
    for index, word in enumerate(words):
        left, right = ink_box(face, word)
        total += right - left
        if index:
            total += gap
    return total


def wrap(content: str, face: ImageFont.FreeTypeFont, max_w: int) -> list[list[str]]:
    words = content.split()
    gap = gap_for(face)
    lines: list[list[str]] = []
    current: list[str] = []
    used = 0
    for word in words:
        left, right = ink_box(face, word)
        word_w = right - left
        extra = word_w if not current else gap + word_w
        if used + extra <= max_w:
            current.append(word)
            used += extra
        else:
            if not current:
                raise SystemExit(f"word wider than column: {word!r} ({word_w} > {max_w})")
            lines.append(current)
            current = [word]
            used = word_w
    if current:
        lines.append(current)
    return lines


def paste(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int],
    content: str,
    face: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int],
    *,
    anchor: str = "lt",
) -> None:
    draw.text(xy, content, font=face, fill=fill, anchor=anchor)


def paint_words(
    draw: ImageDraw.ImageDraw,
    words: list[str],
    face: ImageFont.FreeTypeFont,
    x: int,
    y: int,
    fill: tuple[int, int, int],
    gap: int | None = None,
) -> int:
    """Draw words with a clear pixel gap between ink, not between advances."""
    if gap is None:
        gap = gap_for(face)
    cursor = x
    for word in words:
        left, right = ink_box(face, word)
        paste(draw, (cursor - left, y), word, face, fill)
        cursor += (right - left) + gap
    return cursor - gap


def paint_lines(
    draw: ImageDraw.ImageDraw,
    lines: list[list[str]],
    face: ImageFont.FreeTypeFont,
    x: int,
    y: int,
    fill: tuple[int, int, int],
    leading: int,
    limit: int,
    label: str,
) -> int:
    # Reserve the font's descent, not only the leading step.
    ink = face.getmetrics()[0] + face.getmetrics()[1]
    for words in lines:
        if y + ink > limit:
            raise SystemExit(f"{label} overflows at {y}+{ink} (limit {limit}): {' '.join(words)}")
        paint_words(draw, words, face, x, y, fill)
        y += leading
    return y


def paint_wrapped(
    draw: ImageDraw.ImageDraw,
    content: str,
    face: ImageFont.FreeTypeFont,
    x: int,
    y: int,
    max_w: int,
    fill: tuple[int, int, int],
    leading: int,
    limit: int,
    label: str,
) -> int:
    lines = wrap(content, face, max_w)
    return paint_lines(draw, lines, face, x, y, fill, leading, limit, label)


def require_fit(content: str, face: ImageFont.FreeTypeFont, max_w: int, label: str) -> None:
    got = tw(face, content)
    if got > max_w:
        raise SystemExit(f"{label} is {got}px, column is {max_w}px: {content}")


def center_in(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    content: str,
    face: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int],
) -> None:
    x0, y0, x1, y1 = box
    bb = face.getbbox(content)
    ink_w = bb[2] - bb[0]
    ink_h = bb[3] - bb[1]
    x = x0 + (x1 - x0 - ink_w) / 2 - bb[0]
    y = y0 + (y1 - y0 - ink_h) / 2 - bb[1]
    draw.text((x, y), content, font=face, fill=fill)


# ---------------------------------------------------------------------------
# Scenes. Each uses at most four palette colours.
# ---------------------------------------------------------------------------

def scene_kyiv(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    """Shopping centre, one roof bay gone. Ivory, navy, maroon, ink."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=IVORY)
    w, h = x1 - x0, y1 - y0
    base = y0 + int(h * 0.80)
    draw.rectangle((x0, base, x1, base + 4), fill=INK)
    bx0, bx1 = x0 + int(w * 0.08), x1 - int(w * 0.08)
    by0, by1 = y0 + int(h * 0.36), base
    draw.rectangle((bx0, by0, bx1, by1), fill=NAVY)
    draw.polygon(
        [
            (bx0 - int(w * 0.03), by0 + 1),
            ((bx0 + bx1) // 2, y0 + int(h * 0.06)),
            (bx1 + int(w * 0.03), by0 + 1),
        ],
        fill=MAROON,
    )
    mid = (bx0 + bx1) // 2 + int(w * 0.06)
    notch = max(16, w // 10)
    draw.polygon(
        [
            (mid - notch, by0),
            (mid - notch // 5, y0 + int(h * 0.14)),
            (mid + notch, by0),
        ],
        fill=IVORY,
    )
    draw.rectangle((mid - notch // 2, by0, mid + notch // 2, by0 + int(h * 0.18)), fill=IVORY)
    band = max(7, h // 12)
    gap = max(6, h // 16)
    for row in range(3):
        wy = by0 + int(h * 0.12) + row * (band + gap)
        if wy + band > by1 - 8:
            break
        draw.rectangle((bx0 + 10, wy, mid - notch // 2 - 6, wy + band), fill=IVORY)
        draw.rectangle((mid + notch // 2 + 6, wy, bx1 - 10, wy + band), fill=IVORY)


def scene_climate(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    """Rising bars. Last pair marked as the peak window. Ivory, teal, maroon, ink."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=IVORY)
    w, h = x1 - x0, y1 - y0
    base = y1 - 12
    draw.rectangle((x0 + 8, base, x1 - 8, base + 3), fill=INK)
    fractions = (0.26, 0.36, 0.46, 0.58, 0.78, 0.94)
    n = len(fractions)
    inner = w - 28
    gap = max(6, inner // 22)
    bw = (inner - gap * (n - 1)) // n
    top = y0 + 18
    usable = base - top
    for i, frac in enumerate(fractions):
        bx = x0 + 14 + i * (bw + gap)
        bh = int(usable * frac)
        colour = MAROON if i >= 4 else TEAL
        draw.rectangle((bx, base - bh, bx + bw, base), fill=colour)
    left = x0 + 14 + 4 * (bw + gap)
    right = x0 + 14 + 5 * (bw + gap) + bw
    tick = y0 + 6
    draw.rectangle((left, tick, right, tick + 4), fill=MAROON)


def scene_india(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    """Seat grid, about three quarters filled. Ivory, navy, slate, ink."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=IVORY, outline=INK, width=1)
    w, h = x1 - x0, y1 - y0
    rows, cols = 4, 7
    pad_x, pad_y = 8, 7
    cell_w = (w - pad_x * 2) // cols
    cell_h = (h - pad_y * 2) // rows
    for r in range(rows):
        for c in range(cols):
            sx = x0 + pad_x + c * cell_w
            sy = y0 + pad_y + r * cell_h
            filled = (r * cols + c) % 4 != 3
            rect = (sx + 2, sy + 2, sx + cell_w - 3, sy + cell_h - 3)
            if filled:
                draw.rectangle(rect, fill=NAVY)
            else:
                draw.rectangle(rect, outline=SLATE, width=2)


def scene_gaza(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    """Shelters standing in floodwater. Ivory, teal, navy, ink."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=IVORY)
    w, h = x1 - x0, y1 - y0
    water = y0 + int(h * 0.52)
    draw.rectangle((x0, water, x1, y1), fill=TEAL)
    for frac, scale in ((0.20, 1.0), (0.50, 1.15), (0.78, 0.92)):
        cx = x0 + int(w * frac)
        half = int(w * 0.10 * scale)
        peak = y0 + int(h * 0.10)
        foot = water + int(h * 0.16)
        draw.polygon([(cx, peak), (cx - half, foot), (cx + half, foot)], fill=IVORY, outline=NAVY)
        draw.line((cx, peak + half // 2, cx, foot - 2), fill=NAVY, width=2)


def scene_nyala(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    """Guesthouse with a crack. No blast. Ivory, navy, maroon, ink."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=IVORY)
    w, h = x1 - x0, y1 - y0
    bx0, bx1 = x0 + int(w * 0.22), x1 - int(w * 0.22)
    by0, by1 = y0 + int(h * 0.38), y1 - int(h * 0.12)
    draw.rectangle((bx0, by0, bx1, by1), outline=NAVY, width=3)
    roof_y = y0 + int(h * 0.10)
    draw.line((bx0 - 6, by0, (bx0 + bx1) // 2, roof_y), fill=NAVY, width=3)
    draw.line(((bx0 + bx1) // 2, roof_y, bx1 + 6, by0), fill=NAVY, width=3)
    mid = (bx0 + bx1) // 2 + 8
    draw.line((mid, by0 + 4, mid - 14, (by0 + by1) // 2), fill=MAROON, width=3)
    draw.line((mid - 14, (by0 + by1) // 2, mid + 6, by1 - 2), fill=MAROON, width=3)
    draw.rectangle((bx0 + 10, by1 - int(h * 0.16), bx0 + 22, by1), outline=INK, width=2)


def scene_nepal(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    """Register sheet. Not a flood. Ivory, navy, maroon, ink."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=IVORY, outline=NAVY, width=2)
    w, h = x1 - x0, y1 - y0
    fold = max(12, w // 8)
    draw.polygon(
        [(x1 - fold, y0 + 2), (x1 - 2, y0 + fold), (x1 - fold, y0 + fold)],
        fill=MAROON,
    )
    for i in range(4):
        y = y0 + int(h * 0.28) + i * max(7, h // 8)
        if y < y1 - 8:
            draw.line((x0 + 10, y, x1 - fold - 6, y), fill=INK, width=2)
    stamp = max(14, min(w, h) // 5)
    draw.rectangle((x0 + 10, y1 - stamp - 8, x0 + 10 + stamp, y1 - 8), outline=MAROON, width=3)


def scene_hormuz(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    """Outline tanker and a mine mark below the waterline. No fireball.

    Ivory and slate only, so the claim stays quieter than the official scenes.
    """
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=IVORY, outline=SLATE, width=1)
    w, h = x1 - x0, y1 - y0
    water = y0 + int(h * 0.58)
    draw.line((x0 + 6, water, x1 - 6, water), fill=SLATE, width=2)
    hx0, hx1 = x0 + 10, x1 - 16
    draw.polygon(
        [(hx0 + 6, water - 7), (hx1 - 4, water - 7), (hx1, water), (hx0, water)],
        outline=SLATE,
    )
    cabin = max(10, w // 7)
    draw.rectangle((hx0 + 8, water - 18, hx0 + 8 + cabin, water - 7), outline=SLATE, width=2)
    r = 4
    mx = x1 - 12
    my = min(y1 - 8, water + 12)
    draw.ellipse((mx - r, my - r, mx + r, my + r), outline=SLATE, width=2)


def badge_mark(
    draw: ImageDraw.ImageDraw,
    right: int,
    top: int,
    kind: str,
    size: int = 40,
) -> int:
    """Shape plus letter. Returns the left edge of the spelled word.

    OFFICIAL is a maroon square. CLAIM is a slate circle, so the two marks
    still differ when the page is narrowed and the words drop out.
    """
    word = "OFFICIAL" if kind == "OFFICIAL" else "CLAIM"
    letter = "O" if kind == "OFFICIAL" else "C"
    fill = MAROON if kind == "OFFICIAL" else SLATE
    x0 = right - size
    y1 = top + size
    if kind == "OFFICIAL":
        draw.rectangle((x0, top, right, y1), fill=fill)
    else:
        draw.ellipse((x0, top, right, y1), fill=fill)
    letter_face = sans(size // 2 + 2, 700)
    center_in(draw, (x0, top, right, y1), letter, letter_face, IVORY)
    word_face = sans(12, 700)
    word_w = tw(word_face, word)
    paste(draw, (x0 - 6 - word_w, top + (size - 14) // 2), word, word_face, fill)
    return x0 - 6 - word_w


def vote_chip(draw: ImageDraw.ImageDraw, x: int, y: int) -> int:
    """Vote and the ratification threshold, side by side. Returns bottom y."""
    face = sans(14, 700)
    cap = sans(9, 700)
    left, right = "177–65", "14 OF 28"
    lh = 20
    lw, rw = tw(face, left) + 12, tw(face, right) + 12
    draw.rectangle((x, y, x + lw, y + lh), fill=NAVY)
    center_in(draw, (x, y, x + lw, y + lh), left, face, IVORY)
    draw.rectangle((x + lw + 4, y, x + lw + 4 + rw, y + lh), outline=MAROON, width=2)
    center_in(draw, (x + lw + 4, y, x + lw + 4 + rw, y + lh), right, face, MAROON)
    paint_words(draw, ["VOTE"], cap, x, y + lh + 2, SLATE)
    paint_words(draw, ["STATES", "TO", "RATIFY"], cap, x + lw + 6, y + lh + 2, MAROON)
    return y + lh + 15


def main() -> None:
    image = Image.new("RGB", (W, H), DEEP)
    draw = ImageDraw.Draw(image)

    mast_h = 96
    num_h = 76
    footer_h = 114
    footer_top = H - footer_h
    rule = 5
    body_top = mast_h + num_h + 8
    body_bottom = footer_top - rule - 6
    margin = 12
    gutter = 10
    left_w = 412
    left_x = margin
    right_x = left_x + left_w + gutter
    right_w = W - margin - right_x
    if right_x + right_w != W - margin:
        raise SystemExit("column math does not close")

    # ------------------------------------------------------------------
    # Masthead. The date is the largest type on the page.
    # ------------------------------------------------------------------
    draw.rectangle((0, 0, W, mast_h), fill=INK)
    f_date = serif(46, 700)
    date = "Thursday 3 December 2026"
    require_fit(date, f_date, W - 40, "date")
    paste(draw, ((W - tw(f_date, date)) // 2, 10), date, f_date, IVORY)
    f_kick = sans(14, 600)
    kick_words = ["Sourced", "drawn", "briefing", "·", "scenes", "are", "editorial", "artwork,", "not", "photographs"]
    kick_w = ink_span(f_kick, kick_words, gap_for(f_kick))
    if kick_w > W - 40:
        raise SystemExit(f"kicker too wide: {kick_w}")
    paint_words(draw, kick_words, f_kick, (W - kick_w) // 2, 66, DEEP)

    # ------------------------------------------------------------------
    # Thursday in numbers. Rechecked figures only, each with a source cue.
    # ------------------------------------------------------------------
    draw.rectangle((0, mast_h, W, mast_h + num_h), fill=IVORY)
    draw.rectangle((0, mast_h + num_h - rule, W, mast_h + num_h), fill=MAROON)
    f_strip = sans(11, 700)
    strip_label = "THURSDAY IN NUMBERS"
    paste(draw, (margin, mast_h + 3), strip_label, f_strip, MAROON)

    figures = [
        ("5", "killed, Obolon", "BBC / officials"),
        ("31", "wounded, Kyiv", "Klitschko"),
        ("~100%", "odds to March", "WMO"),
        ("177–65", "Rajya Sabha", "Indian Express"),
        ("14/28", "states to ratify", "Indian Express"),
        ("2,800+", "shelters hit", "UN"),
        ("3,915", "declared dead", "Nepal authority"),
    ]
    slot = W // len(figures)
    f_fig = serif(26, 700)
    f_lab = sans(11, 600)
    f_cue = sans(10, 600)
    for figure, _label, _cue in figures:
        require_fit(figure, f_fig, slot - 8, f"figure {figure}")
        label_w = ink_span(f_lab, _label.split(), gap_for(f_lab))
        cue_w = ink_span(f_cue, _cue.split(), gap_for(f_cue))
        if label_w > slot - 6:
            raise SystemExit(f"label too wide: {_label}")
        if cue_w > slot - 6:
            raise SystemExit(f"cue too wide: {_cue}")
    def centered_words(words: list[str], face: ImageFont.FreeTypeFont, cx: int, y: int, fill: tuple[int, int, int]) -> None:
        total = ink_span(face, words, gap_for(face))
        paint_words(draw, words, face, cx - total // 2, y, fill)

    for i, (figure, label, cue) in enumerate(figures):
        cx = i * slot + slot // 2
        paste(draw, (cx, mast_h + 16), figure, f_fig, INK, anchor="mt")
        centered_words(label.split(), f_lab, cx, mast_h + 44, SLATE)
        centered_words(cue.split(), f_cue, cx, mast_h + 57, MAROON)

    # ------------------------------------------------------------------
    # Left leads.
    # ------------------------------------------------------------------
    lead_gap = 8
    lead_h = (body_bottom - body_top - lead_gap) // 2

    def lead_card(
        x: int,
        y: int,
        w: int,
        h: int,
        region: str,
        headlines: list[tuple[str, int]],
        facts: list[tuple[str, tuple[int, int, int]]],
        source: str,
        scene,
        scene_h: int,
    ) -> None:
        draw.rectangle((x, y, x + w, y + h), fill=IVORY, outline=MAROON, width=2)
        paste(draw, (x + 10, y + 8), region, sans(13, 700), MAROON)
        word_left = badge_mark(draw, x + w - 8, y + 8, "OFFICIAL", 36)
        if tw(sans(13, 700), region) + x + 10 > word_left - 6:
            raise SystemExit(f"region collides with badge: {region}")
        scene_box = (x + 10, y + 50, x + w - 10, y + 50 + scene_h)
        scene(draw, scene_box)
        hy = scene_box[3] + 8
        for line, size in headlines:
            face = serif(size, 700)
            require_fit(line, face, w - 20, f"lead headline {line}")
            paste(draw, (x + 10, hy), line, face, INK)
            hy += size + 4
        hy += 2
        limit = y + h - 22
        for paragraph, colour in facts:
            hy = paint_wrapped(
                draw, paragraph, sans(14, 500), x + 10, hy, w - 20, colour, 17, limit, region
            )
            hy += 3
        paint_words(draw, source.split(), sans(11, 600), x + 10, y + h - 18, SLATE)

    lead_card(
        left_x,
        body_top,
        left_w,
        lead_h,
        "EUROPE  ·  KYIV",
        [("Five killed in an Obolon strike", 24)],
        [
            (
                "Thursday morning a Russian strike hit a shopping centre in Kyiv's Obolon district, the BBC reported. Officials said at least five people were killed.",
                INK,
            ),
            (
                "Mayor Klitschko said 31 were wounded at the centre and in Shevchenkivskyi. Germany summoned Russia's ambassador after Wednesday's embassy blast.",
                INK,
            ),
        ],
        "BBC  ·  Klitschko  ·  officials",
        scene_kyiv,
        132,
    )
    lead_card(
        left_x,
        body_top + lead_h + lead_gap,
        left_w,
        lead_h,
        "GLOBAL  ·  CLIMATE",
        [("WMO: strongest El Niño", 24), ("since 1950", 24)],
        [
            (
                "Saulo: strongest since modern records began in 1950. A peak is likely in December or January.",
                INK,
            ),
            (
                "WMO puts the odds through January–March 2027 near 100 percent, and at about 80 percent for March–May.",
                INK,
            ),
            (
                "Separate: Saulo cited Copernicus — 10 days more than 2°C above pre-industrial.",
                SLATE,
            ),
        ],
        "WMO  ·  Saulo, 3 December",
        scene_climate,
        100,
    )

    # ------------------------------------------------------------------
    # Right grid. Order: India, Gaza, Nyala, Nepal, then a quieter Hormuz.
    # ------------------------------------------------------------------
    grid_gap = 8
    hormuz_h = 116
    grid_bottom = body_bottom - hormuz_h - grid_gap
    cell_w = (right_w - grid_gap) // 2
    cell_h = (grid_bottom - body_top - grid_gap) // 2
    cells = [
        (right_x, body_top),
        (right_x + cell_w + grid_gap, body_top),
        (right_x, body_top + cell_h + grid_gap),
        (right_x + cell_w + grid_gap, body_top + cell_h + grid_gap),
    ]

    def module(
        x: int,
        y: int,
        w: int,
        h: int,
        region: str,
        headlines: list[str],
        facts: list[str],
        source: str,
        scene,
        scene_h: int,
        kind: str = "OFFICIAL",
        after_head=None,
    ) -> None:
        quiet = kind == "CLAIM"
        border = SLATE if quiet else MAROON
        draw.rectangle((x, y, x + w, y + h), fill=IVORY, outline=border, width=2)
        paste(draw, (x + 8, y + 8), region, sans(12, 700), MAROON if not quiet else SLATE)
        word_left = badge_mark(draw, x + w - 6, y + 6, kind, 32)
        if x + 8 + tw(sans(12, 700), region) > word_left - 4:
            raise SystemExit(f"module region collides with badge: {region}")
        scene_box = (x + 8, y + 44, x + w - 8, y + 44 + scene_h)
        scene(draw, scene_box)
        hy = scene_box[3] + 6
        head_face = serif(18, 700)
        for line in headlines:
            require_fit(line, head_face, w - 16, f"module headline {line}")
            paste(draw, (x + 8, hy), line, head_face, INK if not quiet else SLATE)
            hy += 21
        if after_head is not None:
            hy = after_head(draw, x + 8, hy + 2)
            hy += 4
        limit = y + h - 18
        fact_face = sans(13, 500)
        fact_fill = SLATE if quiet else INK
        for paragraph in facts:
            hy = paint_wrapped(
                draw, paragraph, fact_face, x + 8, hy, w - 16, fact_fill, 16, limit, region
            )
            hy += 2
        paint_words(draw, source.split(), sans(11, 600), x + 8, y + h - 16, SLATE)

    module(
        *cells[0],
        cell_w,
        cell_h,
        "ASIA  ·  INDIA",
        ["Rajya Sabha backs", "a larger House"],
        [
            "Seats rise about 50 percent. Women get 33 percent. Delimitation starts. Not yet in force.",
            "242 present, no abstentions. Two companion bills passed by voice vote.",
        ],
        "Indian Express",
        scene_india,
        68,
        after_head=vote_chip,
    )
    module(
        *cells[1],
        cell_w,
        cell_h,
        "MIDEAST  ·  GAZA",
        ["UN: 2,800+ shelters", "hit by storms"],
        [
            "The UN spokesman said a five-year-old boy reportedly drowned in floodwater in Al-Qarara, north of Khan Younis.",
            "Storms flooded or damaged more than 2,800 shelters. He urged Israeli authorities to clear relief obstacles.",
        ],
        "UN spokesman",
        scene_gaza,
        78,
    )
    module(
        *cells[2],
        cell_w,
        cell_h,
        "AFRICA  ·  NYALA",
        ["Suspected strike;", "staff unharmed"],
        [
            "The UN spokesman said a suspected drone strike hit a humanitarian guesthouse in Nyala in the early hours.",
            "Staff included the Deputy Humanitarian Coordinator for Sudan. All reported physically unharmed. Building badly damaged.",
        ],
        "UN spokesman",
        scene_nyala,
        74,
    )

    # Nepal keeps the words "August" and "declared dead on Thursday" in the
    # headline, and a high-contrast date lock under them.
    nx, ny = cells[3]
    draw.rectangle((nx, ny, nx + cell_w, ny + cell_h), fill=IVORY, outline=MAROON, width=2)
    paste(draw, (nx + 8, ny + 8), "ASIA  ·  NEPAL", sans(12, 700), MAROON)
    word_left = badge_mark(draw, nx + cell_w - 6, ny + 6, "OFFICIAL", 32)
    if nx + 8 + tw(sans(12, 700), "ASIA  ·  NEPAL") > word_left - 4:
        raise SystemExit("Nepal region collides with badge")
    hy = ny + 44
    for line in ("August missing", "declared dead", "on Thursday"):
        face = serif(20, 700)
        require_fit(line, face, cell_w - 16, f"Nepal headline {line}")
        paste(draw, (nx + 8, hy), line, face, INK)
        hy += 23
    lock = "AUGUST → 3 DEC"
    lock_face = sans(18, 700)
    require_fit(lock, lock_face, cell_w - 16, "Nepal lock")
    draw.rectangle((nx + 8, hy + 2, nx + cell_w - 8, hy + 26), fill=MAROON)
    center_in(draw, (nx + 8, hy + 2, nx + cell_w - 8, hy + 26), lock, lock_face, IVORY)
    hy += 32
    scene_nepal(draw, (nx + 8, hy, nx + cell_w - 8, hy + 44))
    hy += 48
    nepal_facts = [
        "The authority said 3,915 missing after the August flood were declared dead. Toll now 5,366.",
        "Uprety: 623 were foreigners, from 19 countries. The flood was in August.",
    ]
    limit = ny + cell_h - 18
    for paragraph in nepal_facts:
        hy = paint_wrapped(
            draw, paragraph, sans(12, 500), nx + 8, hy, cell_w - 16, INK, 15, limit, "Nepal"
        )
        hy += 1
    paint_words(draw, ["The", "Hindu", "/", "AFP"], sans(11, 600), nx + 8, ny + cell_h - 16, SLATE)

    # Hormuz stays a claim: slate frame, outline drawing, no fireball.
    hx, hy0 = right_x, grid_bottom + grid_gap
    hw, hh = right_w, body_bottom - hy0
    draw.rectangle((hx, hy0, hx + hw, hy0 + hh), fill=IVORY, outline=SLATE, width=2)
    paste(draw, (hx + 8, hy0 + 8), "GULF  ·  HORMUZ", sans(12, 700), SLATE)
    word_left = badge_mark(draw, hx + hw - 6, hy0 + 6, "CLAIM", 32)
    if hx + 8 + tw(sans(12, 700), "GULF  ·  HORMUZ") > word_left - 4:
        raise SystemExit("Hormuz region collides with badge")
    scene_hormuz(draw, (hx + 8, hy0 + 42, hx + 96, hy0 + hh - 20))
    text_x = hx + 106
    text_w = hx + hw - 8 - text_x
    paste(draw, (text_x, hy0 + 42), "IRGC said a tanker hit a mine", serif(18, 700), SLATE)
    require_fit("IRGC said a tanker hit a mine", serif(18, 700), text_w, "Hormuz headline")
    fact_y = hy0 + 66
    hormuz_facts = [
        "Iran's Revolutionary Guard Navy said a tanker struck a mine in the eastern Strait of Hormuz, with an explosion and a fire. Vessel unnamed. Only this claim is verified.",
    ]
    for paragraph in hormuz_facts:
        fact_y = paint_wrapped(
            draw,
            paragraph,
            sans(12, 500),
            text_x,
            fact_y,
            text_w,
            SLATE,
            15,
            hy0 + hh - 6,
            "Hormuz",
        )
        fact_y += 2
    paint_words(draw, ["Iran", "International"], sans(11, 600), text_x, hy0 + hh - 18, SLATE)

    # ------------------------------------------------------------------
    # Footer: three date-check rows, badge key, cutoff, artwork line.
    # ------------------------------------------------------------------
    draw.rectangle((0, footer_top - rule, W, footer_top), fill=MAROON)
    draw.rectangle((0, footer_top, W, H), fill=INK)
    paste(draw, (margin, footer_top + 6), "DATE CHECK", sans(12, 700), IVORY)
    checks = [
        "Kim met Xi in Beijing on 1 December (Xinhua), not 3 December.",
        "A reported toll of about 224 off Mauritania was already circulating around 1 December.",
        "An unverified November-above-2°C claim is not the WMO/Copernicus 10-day streak.",
    ]
    y = footer_top + 24
    f_check = sans(12, 500)
    for line in checks:
        words = line.split()
        used = ink_span(f_check, words, gap_for(f_check))
        if used > W - margin * 2:
            raise SystemExit(f"date check too wide ({used}): {line}")
        paint_words(draw, words, f_check, margin, y, IVORY)
        y += 15
    # Legend drawn, not only typed, so the square and circle have a key.
    key_y = y + 2
    draw.rectangle((margin, key_y, margin + 12, key_y + 12), fill=MAROON)
    key_face = sans(11, 600)
    paint_words(
        draw,
        ["OFFICIAL", "official", "body", "or", "official-sourced", "report"],
        key_face,
        margin + 16,
        key_y - 1,
        IVORY,
    )
    circle_x = margin + 430
    draw.ellipse((circle_x, key_y, circle_x + 12, key_y + 12), fill=SLATE)
    paint_words(
        draw,
        ["CLAIM", "one", "side's", "account,", "not", "independently", "checked"],
        key_face,
        circle_x + 16,
        key_y - 1,
        DEEP,
    )
    cutoff_face = sans(11, 500)
    cutoff_words = (
        "Verified through 4 December 2026, Asia/Shanghai. "
        "Scenes are drawn editorial artwork, not photographs."
    ).split()
    cutoff_end = paint_words(draw, cutoff_words, cutoff_face, margin, H - 16, IVORY)
    if cutoff_end > W - margin:
        raise SystemExit(f"cutoff too wide, ends at {cutoff_end}")

    out = ROOT / "entry.png"
    image.save(out, "PNG", optimize=True)
    small = image.resize((300, 300), Image.Resampling.LANCZOS)
    small.save("/tmp/entry_300.png", "PNG")

    # L1 probes on the full image, then a coarse check that badge fills exist.
    navy = teal = maroon = 0
    colours = image.getcolors(maxcolors=500000)
    if not colours:
        raise SystemExit("colour count failed")
    for count, colour in colours:
        if colour == NAVY:
            navy = count
        elif colour == TEAL:
            teal = count
        elif colour == MAROON:
            maroon = count
    if navy < 400 or teal < 200 or maroon < 400:
        raise SystemExit(f"scene fills look missing: navy={navy} teal={teal} maroon={maroon}")
    if image.size != (1024, 1024):
        raise SystemExit(f"unexpected size {image.size}")
    nbytes = out.stat().st_size
    if nbytes > 1048576:
        raise SystemExit(f"entry.png is {nbytes} bytes, over 1 MiB")
    print(f"wrote {out} bytes={nbytes} navy={navy} teal={teal} maroon={maroon}")
    print(f"body {body_top}-{body_bottom} lead_h={lead_h} cell={cell_w}x{cell_h} hormuz_h={hh}")


if __name__ == "__main__":
    main()
