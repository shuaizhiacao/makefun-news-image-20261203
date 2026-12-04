#!/usr/bin/env python3
"""Draw an original Thursday 3 December 2026 newspaper front page.

Build-time only. Pillow is used here and is not imported by main.py.
Flat geometric scenes, standard-library drawing, no photographs, no network.
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
SERIF_PATH = ROOT / "fonts" / "SourceSerif4[opsz,wght].ttf"
SANS_PATH = ROOT / "fonts" / "SourceSans3[wght].ttf"
OUT = ROOT / "entry.png"

W = H = 1024

# Eight flat colours. Scenes use at most four of them.
STONE = (232, 220, 204)
OX = (122, 32, 30)
IVORY = (250, 245, 236)
INK = (28, 24, 22)
SLATE = (86, 90, 96)
RULE = (176, 92, 72)
WASH = (214, 196, 176)
PAPER = (255, 252, 247)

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
    draw.text(xy, content, font=face, fill=fill, anchor=anchor)


def word_gap(face: ImageFont.FreeTypeFont) -> int:
    # Source Sans at small sizes has a space of about 3px. Paint a wider gap.
    return max(4, round(face.size * 0.34))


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


def pill(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    label: str,
    fill: tuple[int, int, int],
    ink: tuple[int, int, int],
    face: ImageFont.FreeTypeFont,
) -> int:
    width = text_width(face, label) + 12
    draw.rounded_rectangle((x, y, x + width, y + 15), radius=2, fill=fill)
    paste(draw, (x + 6, y + 1), label, face, ink)
    return width


def scene_mall(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=WASH)
    draw.rectangle((x0, y1 - 16, x1, y1), fill=STONE)
    # Two retail blocks and a torn roof bay.
    draw.rectangle((x0 + 8, y0 + 28, x0 + 52, y1 - 16), fill=IVORY, outline=INK, width=2)
    draw.rectangle((x0 + 58, y0 + 18, x1 - 8, y1 - 16), fill=IVORY, outline=INK, width=2)
    draw.polygon(
        [(x0 + 58, y0 + 18), (x0 + 92, y0 + 6), (x1 - 8, y0 + 6), (x1 - 8, y0 + 18)],
        fill=OX,
    )
    # Broken opening in the roof plane.
    draw.polygon(
        [(x0 + 78, y0 + 18), (x0 + 96, y0 + 8), (x0 + 118, y0 + 18), (x0 + 104, y0 + 34)],
        fill=STONE,
        outline=INK,
    )
    for i, gx in enumerate((14, 28, 66, 86, 106, 126)):
        gy = y0 + 40 + (i % 2) * 22
        draw.rectangle((x0 + gx, gy, x0 + gx + 12, gy + 14), outline=INK, width=1)
    draw.rectangle((x0 + 22, y1 - 38, x0 + 38, y1 - 16), fill=OX)
    draw.line((x0 + 70, y1 - 16, x0 + 108, y1 - 28), fill=INK, width=2)


def scene_climate(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=WASH)
    # Rising temperature bars and a warm band.
    base = y1 - 14
    heights = (18, 26, 22, 34, 42, 56, 70)
    gap = 8
    bar_w = 10
    start = x0 + 10
    for index, height in enumerate(heights):
        left = start + index * (bar_w + gap)
        draw.rectangle((left, base - height, left + bar_w, base), fill=OX if index > 4 else INK)
    draw.arc((x1 - 46, y0 + 8, x1 - 10, y0 + 44), 200, 40, fill=OX, width=3)
    draw.rectangle((x0 + 8, y0 + 10, x0 + 46, y0 + 22), fill=IVORY, outline=INK)
    draw.line((x0 + 12, y0 + 16, x0 + 42, y0 + 16), fill=OX, width=2)


def scene_chamber(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=WASH)
    draw.rectangle((x0 + 8, y0 + 10, x1 - 8, y1 - 8), outline=INK, width=2)
    # Seating arcs as a chamber, not a portrait.
    mid = (x0 + x1) // 2
    for radius, span in ((28, 70), (46, 58), (64, 48)):
        draw.arc(
            (mid - radius, y1 - 18 - radius, mid + radius, y1 - 18 + radius),
            200,
            340,
            fill=INK,
            width=2,
        )
    draw.rectangle((mid - 10, y0 + 16, mid + 10, y0 + 28), fill=OX)
    draw.polygon(
        [(x0 + 16, y1 - 22), (x0 + 28, y0 + 36), (x0 + 40, y1 - 22)],
        outline=OX,
    )


def scene_tents(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=WASH)
    draw.rectangle((x0, y1 - 18, x1, y1), fill=STONE)
    # Standing water as a flat band, then three tents.
    draw.rectangle((x0 + 6, y1 - 30, x1 - 6, y1 - 16), fill=SLATE)
    peaks = (x0 + 28, x0 + 72, x0 + 116)
    for peak in peaks:
        draw.polygon(
            [(peak, y0 + 22), (peak - 20, y1 - 30), (peak + 20, y1 - 30)],
            fill=IVORY,
            outline=INK,
        )
        draw.line((peak, y0 + 22, peak, y1 - 30), fill=OX, width=2)
    draw.rectangle((x0 + 8, y0 + 8, x0 + 34, y0 + 16), fill=OX)


def scene_house(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=WASH)
    draw.rectangle((x0, y1 - 14, x1, y1), fill=STONE)
    draw.polygon(
        [(x0 + 18, y0 + 36), (x0 + 70, y0 + 10), (x1 - 16, y0 + 36)],
        fill=OX,
    )
    draw.rectangle((x0 + 26, y0 + 36, x1 - 24, y1 - 14), fill=IVORY, outline=INK, width=2)
    # A broken roof tile, not a blast.
    draw.polygon(
        [(x0 + 78, y0 + 28), (x0 + 96, y0 + 18), (x0 + 108, y0 + 34), (x0 + 88, y0 + 40)],
        fill=STONE,
        outline=INK,
    )
    draw.rectangle((x0 + 40, y1 - 36, x0 + 58, y1 - 14), fill=INK)
    draw.rectangle((x0 + 78, y0 + 48, x0 + 98, y0 + 64), outline=INK, width=2)
    draw.line((x0 + 30, y1 - 14, x0 + 52, y1 - 22), fill=SLATE, width=2)


def scene_register(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=WASH)
    # Date lock sits in the scene so it survives a 300px shrink.
    draw.rectangle((x0, y0, x1, y0 + 18), fill=OX)
    paste(draw, (x0 + 6, y0 + 2), "AUGUST → 3 DEC", sans(13, 700), IVORY)
    draw.rectangle((x0 + 8, y0 + 26, x1 - 8, y1 - 6), fill=IVORY, outline=INK, width=2)
    draw.rectangle((x0 + 8, y0 + 26, x0 + 20, y1 - 6), fill=OX)
    for row in range(4):
        yy = y0 + 38 + row * 10
        draw.line((x0 + 28, yy, x1 - 16, yy), fill=SLATE, width=1)
        draw.rectangle((x0 + 28, yy - 5, x0 + 34, yy - 1), fill=INK)


def scene_debris(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=WASH)
    draw.rectangle((x0 + 18, y0 + 34, x1 - 18, y1 - 10), fill=IVORY, outline=INK, width=2)
    draw.rectangle((x0 + 28, y0 + 46, x0 + 48, y0 + 62), outline=SLATE)
    draw.rectangle((x0 + 56, y0 + 46, x0 + 78, y0 + 62), outline=SLATE)
    # Three falling shards, no explosion.
    draw.polygon([(x0 + 40, y0 + 8), (x0 + 48, y0 + 8), (x0 + 44, y0 + 24)], fill=OX)
    draw.polygon([(x0 + 70, y0 + 12), (x0 + 82, y0 + 16), (x0 + 74, y0 + 28)], fill=INK)
    draw.polygon([(x0 + 96, y0 + 6), (x0 + 104, y0 + 10), (x0 + 98, y0 + 22)], fill=OX)


def scene_ship(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=IVORY)
    # Quiet outline only: hull, water line, no fire.
    draw.line((x0 + 8, y1 - 28, x1 - 8, y1 - 28), fill=SLATE, width=2)
    draw.line((x0 + 8, y1 - 22, x1 - 18, y1 - 22), fill=SLATE, width=1)
    draw.polygon(
        [
            (x0 + 22, y1 - 34),
            (x0 + 40, y1 - 48),
            (x1 - 28, y1 - 48),
            (x1 - 14, y1 - 34),
        ],
        outline=INK,
    )
    draw.rectangle((x0 + 58, y0 + 18, x0 + 92, y1 - 48), outline=INK, width=2)
    draw.line((x0 + 75, y0 + 8, x0 + 75, y0 + 18), fill=INK, width=2)
    draw.line((x0 + 75, y0 + 12, x0 + 96, y0 + 20), fill=SLATE, width=1)


def card(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    *,
    region: str,
    headline: str,
    lines: list[str],
    badge: str,
    source: str,
    scene,
    claim: bool = False,
    scene_h: int = 72,
) -> None:
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=IVORY)
    if claim:
        # Quieter than the official oxblood rule: a slate dashed frame.
        for x in range(x0 + 2, x1 - 2, 8):
            draw.rectangle((x, y0 + 1, min(x + 4, x1 - 2), y0 + 3), fill=SLATE)
            draw.rectangle((x, y1 - 3, min(x + 4, x1 - 2), y1 - 1), fill=SLATE)
        for y in range(y0 + 2, y1 - 2, 8):
            draw.rectangle((x0 + 1, y, x0 + 3, min(y + 4, y1 - 2)), fill=SLATE)
            draw.rectangle((x1 - 3, y, x1 - 1, min(y + 4, y1 - 2)), fill=SLATE)
    else:
        draw.rectangle(box, outline=OX, width=2)

    paste(draw, (x0 + 8, y0 + 4), region, sans(12, 700), OX)
    scene(draw, (x0 + 8, y0 + 20, x1 - 8, y0 + 20 + scene_h))
    badge_fill = SLATE if claim else OX
    pill(draw, x0 + 8, y0 + 24 + scene_h, badge, badge_fill, IVORY, sans(10, 700))
    y = y0 + 44 + scene_h
    y = block(draw, headline, serif(15, 700), x0 + 8, y, x1 - x0 - 16, INK, 17, 3)
    body = sans(13, 560)
    for line in lines:
        y = block(draw, line, body, x0 + 8, y + 1, x1 - x0 - 16, INK, 15, 6)
        if y > y1 - 18:
            raise SystemExit(f"card overflow: {headline}")
    paste(draw, (x0 + 8, y1 - 16), source, sans(11, 650), SLATE)


def draw_page() -> Image.Image:
    image = Image.new("RGB", (W, H), STONE)
    draw = ImageDraw.Draw(image)

    # Masthead: oxblood band, date as the largest type.
    draw.rectangle((0, 0, W, 118), fill=OX)
    paste(draw, (24, 8), "THE BRICK GAZETTE", sans(15, 700), IVORY)
    paste(draw, (24, 28), "Thursday 3 December 2026", serif(46, 700), PAPER)
    paste(
        draw,
        (24, 84),
        "A sourced drawn front page. Scenes are editorial drawings, not photographs.",
        sans(15, 560),
        IVORY,
    )
    paste(draw, (24, 104), "Verified for Thursday only", sans(12, 500), WASH)

    # Number strip. Each chip is a figure still tied to a card below.
    chips = [
        ("5", "killed, Obolon mall", "BBC"),
        ("31", "wounded, mayor said", "BBC"),
        ("177–65", "Rajya Sabha vote", "Express"),
        ("2,800+", "shelters, UN said", "UN"),
        ("3,915", "August missing, now dead", "NDRRMA"),
        ("~100%", "El Niño to March", "WMO"),
    ]
    strip_y = 132
    draw.rectangle((16, strip_y, 1008, strip_y + 54), fill=IVORY, outline=OX, width=2)
    paste(draw, (24, strip_y + 4), "THURSDAY", sans(11, 700), OX)
    paste(draw, (24, strip_y + 18), "IN NUMBERS", sans(11, 700), OX)
    chip_x = 118
    for figure, caption, source in chips:
        paste(draw, (chip_x, strip_y + 2), figure, serif(18, 700), INK)
        paste(draw, (chip_x, strip_y + 24), caption, sans(11, 620), INK)
        paste(draw, (chip_x, strip_y + 38), source, sans(10, 600), SLATE)
        chip_x += 148

    # Two rows of four scene cards.
    cards = [
        dict(
            region="KYIV · EUROPE",
            headline="Mall strike kills at least five",
            lines=[
                "Officials said a Thursday morning strike hit an Obolon shopping centre. Mayor Klitschko said 31 were wounded there and in Shevchenkivskyi.",
                "Germany summoned Russia’s ambassador on Thursday after Wednesday-night embassy damage. That wider toll is not the mall figure.",
            ],
            badge="CONFIRMED",
            source="BBC",
            scene=scene_mall,
        ),
        dict(
            region="GLOBAL · CLIMATE",
            headline="WMO: strongest El Niño since 1950",
            lines=[
                "WMO said it should peak in December or January. Near 100% likely through January–March 2027. About 80% through March–May.",
                "Celeste Saulo cited Copernicus: 10 days above 2°C versus the pre-industrial level.",
            ],
            badge="OFFICIAL",
            source="WMO",
            scene=scene_climate,
        ),
        dict(
            region="INDIA · ASIA",
            headline="Upper house clears seat bill",
            lines=[
                "Rajya Sabha: 177 for, 65 against, of 242 present. None abstained. Companion bills passed by voice.",
                "About 50% more seats. A 33% women’s quota. Delimitation. Needs 14 of 28 states. Quota not in force.",
            ],
            badge="OFFICIAL",
            source="Express / vote",
            scene=scene_chamber,
        ),
        dict(
            region="GAZA · MIDDLE EAST",
            headline="UN: 2,800+ shelters flooded",
            lines=[
                "A UN spokesman said on 3 December the latest storm flooded or damaged more than 2,800 shelters in Gaza.",
                "A five-year-old reportedly drowned in Al-Qarara, north of Khan Younis. About two thirds live in tents. The Secretary-General urged Israel to lift aid impediments.",
            ],
            badge="OFFICIAL",
            source="UN",
            scene=scene_tents,
        ),
        dict(
            region="NYALA · AFRICA",
            headline="Suspected strike on aid house",
            lines=[
                "A UN spokesman said a suspected drone strike hit a Nyala guesthouse that morning. South Darfur.",
                "Aid staff were present, including the Deputy Humanitarian Coordinator. All reported physically unharmed. Building badly damaged. No attacker named.",
            ],
            badge="OFFICIAL · SUSPECTED",
            source="UN",
            scene=scene_house,
        ),
        dict(
            region="NEPAL · ASIA",
            headline="August missing declared dead Thursday",
            lines=[
                "Authorities declared dead 3,915 people missing from the August flood. Toll rose to 5,366.",
                "Includes 623 foreigners from 19 countries, counted separately. A register, not a same-day flood.",
            ],
            badge="OFFICIAL",
            source="NDRRMA / Hindu-AFP",
            scene=scene_register,
        ),
        dict(
            region="HORMUZ · MIDDLE EAST",
            headline="IRGC said a tanker hit a mine",
            lines=[
                "Iran’s Revolutionary Guard said an unnamed tanker hit a mine in the eastern Strait of Hormuz, with an explosion and a fire.",
                "IRGC said it tried a southern route called unauthorised, under US aircraft protection. Only the claim is verified.",
            ],
            badge="CLAIM",
            source="Iran Intl, reporting IRGC",
            scene=scene_ship,
            claim=True,
        ),
        dict(
            region="RIYADH · GULF",
            headline="Four hurt by missile debris",
            lines=[
                "Saudi Civil Defense said debris from an intercepted missile fell in the early hours of 3 December.",
                "Four injured: two Saudi citizens and two Egyptian residents.",
            ],
            badge="OFFICIAL",
            source="Civil Defense / SPA",
            scene=scene_debris,
        ),
    ]

    margin = 16
    gap = 8
    card_w = (W - margin * 2 - gap * 3) // 4
    card_h = 300
    top = 196
    for index, spec in enumerate(cards):
        col = index % 4
        row = index // 4
        x = margin + col * (card_w + gap)
        y = top + row * (card_h + gap)
        card(draw, (x, y, x + card_w, y + card_h), **spec)

    brief_y = top + 2 * card_h + gap + 10
    draw.rectangle((16, brief_y, 1008, brief_y + 46), fill=IVORY, outline=OX, width=1)
    paste(draw, (24, brief_y + 3), "TEXT BRIEFS", sans(11, 700), OX)
    briefs = [
        (
            "FRANCE · DENMARK",
            "OFFICIAL",
            "Élysée and Denmark’s prime minister’s office announced a nuclear-deterrence framework. It supplements NATO. It does not station weapons in Denmark.",
        ),
        (
            "ISRAEL",
            "REPORTED",
            "Six B’Yachad lawmakers said they split from Benny Bennett to talk with Eisenkot’s Yashar party alone. No government is formed. Sunday deadline.",
        ),
    ]
    bx = 130
    for region, badge, line in briefs:
        paste(draw, (bx, brief_y + 4), region, sans(12, 700), OX)
        pill(draw, bx + 148, brief_y + 4, badge, OX if badge == "OFFICIAL" else SLATE, IVORY, sans(10, 700))
        block(draw, line, sans(12, 560), bx, brief_y + 22, 420, INK, 14, 2)
        bx += 440

    # Date-check footer, ruled and unlike the news cards.
    foot = brief_y + 50
    draw.rectangle((16, foot, 1008, 1012), fill=(214, 210, 206), outline=SLATE, width=2)
    paste(draw, (26, foot + 4), "EDITOR’S NOTE  ·  DATE CHECK", sans(12, 700), OX)
    notes = [
        "Kim Jong Un met Xi Jinping in Beijing on 1 December, not as 3 December news.",
        "A Mauritanian official death figure of 224 already appeared around 1 December.",
        "A claimed first November monthly mean above 2°C is not the WMO/Copernicus 10-day streak.",
    ]
    ny = foot + 20
    for note in notes:
        paste(draw, (26, ny), note, sans(12, 520), SLATE)
        ny += 14
    key_face = sans(11, 560)
    keys = [
        ("OFFICIAL", "institution record"),
        ("CONFIRMED", "checked report"),
        ("REPORTED", "published account"),
        ("CLAIM", "one side’s statement"),
    ]
    kx = 26
    for name, gloss in keys:
        paste(draw, (kx, foot + 64), name, sans(11, 700), OX)
        kx += text_width(sans(11, 700), name) + 6
        paste(draw, (kx, foot + 64), gloss, key_face, SLATE)
        kx += text_width(key_face, gloss) + 16
    paste(
        draw,
        (26, foot + 80),
        "Checked 4 Dec 2026, 08:40 Asia/Shanghai (00:40 UTC).",
        sans(12, 650),
        INK,
    )
    paste(
        draw,
        (430, foot + 80),
        "Scenes are drawn editorial artwork, not photographs.",
        sans(12, 650),
        INK,
    )
    return image


def main() -> None:
    image = draw_page()
    image.save(OUT, "PNG", optimize=True)
    if OUT.stat().st_size > 1_048_576:
        raise SystemExit(f"entry.png exceeds 1 MiB: {OUT.stat().st_size}")


if __name__ == "__main__":
    main()
