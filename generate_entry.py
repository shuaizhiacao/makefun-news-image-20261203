#!/usr/bin/env python3
"""Draw an original Thursday 3 December 2026 front page.

Build-time only. Pillow draws flat geometric scenes here.
main.py does not import this file; it only copies entry.png.
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
SERIF_PATH = ROOT / "fonts" / "SourceSerif4[opsz,wght].ttf"
SANS_PATH = ROOT / "fonts" / "SourceSans3[wght].ttf"
OUT = ROOT / "entry.png"

W = H = 1024

INK = (18, 16, 14)
PAPER = (255, 252, 247)
IVORY = (248, 244, 236)
CREAM = (236, 228, 214)
STONE = (186, 174, 156)
SLATE = (52, 58, 66)
OX = (132, 28, 24)

# Lead bars, then ten module bars. Dark enough for white type.
LEAD_BARS = (
    (108, 22, 26),
    (16, 58, 112),
    (112, 64, 10),
)
MODULE_BARS = (
    (20, 44, 112),    # France–Denmark navy
    (124, 32, 46),    # Kosovo crimson
    (12, 92, 70),     # Gaza green
    (112, 56, 10),    # Nyala brown
    (96, 28, 100),    # Nepal purple
    (12, 84, 108),    # Hormuz cyan
    (116, 46, 16),    # Riyadh rust
    (14, 84, 96),     # Israel teal
    (64, 36, 118),    # UN violet
    (22, 92, 46),     # Brazil forest
)

_FONT: dict[tuple, ImageFont.FreeTypeFont] = {}
_USED_SIZES: list[tuple[int, str]] = []


def serif(size: int, weight: int = 700) -> ImageFont.FreeTypeFont:
    opsz = 48 if size >= 28 else max(8, min(48, size))
    key = ("serif", size, weight, opsz)
    face = _FONT.get(key)
    if face is None:
        face = ImageFont.truetype(str(SERIF_PATH), size)
        face.set_variation_by_axes([weight, opsz])
        _FONT[key] = face
    return face


def sans(size: int, weight: int = 650) -> ImageFont.FreeTypeFont:
    key = ("sans", size, weight)
    face = _FONT.get(key)
    if face is None:
        face = ImageFont.truetype(str(SANS_PATH), size)
        face.set_variation_by_axes([weight])
        _FONT[key] = face
    return face


def text_width(face: ImageFont.FreeTypeFont, content: str) -> int:
    return int(round(face.getlength(content)))


def word_gap(face: ImageFont.FreeTypeFont) -> int:
    # Source Sans spaces collapse once the glyphs are forced solid.
    return max(3, round(face.size * 0.30))


def paste(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int],
    content: str,
    face: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int],
) -> None:
    if not content:
        return
    probe = ImageDraw.Draw(Image.new("L", (1, 1), 0))
    left, top, right, bottom = probe.textbbox((0, 0), content, font=face, anchor="lt")
    width = max(1, right - left + 2)
    height = max(1, bottom - top + 2)
    mask = Image.new("L", (width, height), 0)
    ImageDraw.Draw(mask).text((2 - left, 2 - top), content, font=face, fill=255, anchor="lt")
    solid = mask.point(lambda p: 255 if p >= 128 else 0)
    x, y = xy
    origin = (int(x) + left - 2, int(y) + top - 2)
    ink = Image.new("RGB", solid.size, fill)
    draw._image.paste(ink, origin, solid)


def line(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int],
    content: str,
    face: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int],
    anchor: str = "lt",
) -> int:
    """Paint one line with a real gap between words. Returns the width used."""
    words = content.split()
    if not words:
        return 0
    gap = word_gap(face)
    width = sum(text_width(face, word) for word in words) + gap * (len(words) - 1)
    x, y = xy
    if anchor == "rt":
        x -= width
    elif anchor != "lt":
        raise SystemExit(f"bad anchor {anchor}")
    for word in words:
        paste(draw, (x, y), word, face, fill)
        x += text_width(face, word) + gap
    _USED_SIZES.append((face.size, content))
    return width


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
    max_lines: int,
) -> int:
    lines = wrap(text, face, limit)
    if len(lines) > max_lines:
        raise SystemExit(f"overflow ({len(lines)}>{max_lines}): {text}")
    _USED_SIZES.append((face.size, text))
    gap = word_gap(face)
    for row in lines:
        cursor = x
        for word in row.split("\x1f"):
            paste(draw, (cursor, y), word, face, fill)
            cursor += text_width(face, word) + gap
        y += leading
    return y


def chip_box(label: str, face: ImageFont.FreeTypeFont) -> tuple[int, int]:
    left, top, right, bottom = face.getbbox(label)
    return (right - left) + 10, (bottom - top) + 6


def status_chip(
    draw: ImageDraw.ImageDraw,
    right: int,
    y: int,
    label: str,
    face: ImageFont.FreeTypeFont,
) -> int:
    if label == "CLAIM":
        fill, ink = OX, IVORY
    elif label == "REPORTED":
        fill, ink = SLATE, IVORY
    else:
        fill, ink = IVORY, INK
    left, top, right_b, bottom = face.getbbox(label)
    pad_x, pad_y = 5, 3
    width = (right_b - left) + pad_x * 2
    height = (bottom - top) + pad_y * 2
    x = right - width
    draw.rectangle((x, y, x + width, y + height), fill=fill)
    paste(draw, (x + pad_x - left, y + pad_y - top), label, face, ink)
    _USED_SIZES.append((face.size, label))
    return width


# --- lead scenes: original geometry, four colours at most ---

def scene_mall(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    draw.rectangle(box, fill=CREAM)
    draw.rectangle((x0, y1 - max(4, h // 7), x1, y1), fill=STONE)
    draw.rectangle((x0 + 3, y0 + h // 3, x0 + w // 3, y1 - 3), fill=IVORY, outline=INK, width=1)
    draw.rectangle((x0 + w // 3 + 4, y0 + h // 4, x1 - 3, y1 - 3), fill=IVORY, outline=INK, width=1)
    draw.polygon(
        [
            (x0 + w // 3 + 4, y0 + h // 4),
            (x0 + int(w * 0.55), y0 + 2),
            (x1 - 3, y0 + 2),
            (x1 - 3, y0 + h // 4),
        ],
        fill=OX,
    )


def scene_climate(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    draw.rectangle(box, fill=CREAM)
    base = y1 - 3
    heights = (0.28, 0.40, 0.36, 0.52, 0.66, 0.84)
    bar_w = max(4, w // 10)
    gap = max(2, w // 22)
    start = x0 + 4
    for index, frac in enumerate(heights):
        left = start + index * (bar_w + gap)
        if left + bar_w > x1 - 2:
            break
        height = int((h - 6) * frac)
        draw.rectangle((left, base - height, left + bar_w, base), fill=OX if index >= 4 else INK)


def scene_chamber(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    draw.rectangle(box, fill=CREAM)
    draw.rectangle((x0 + 2, y0 + 2, x1 - 2, y1 - 2), outline=INK, width=1)
    mid = (x0 + x1) // 2
    for frac in (0.28, 0.48, 0.68):
        radius = int(min(w, h) * frac)
        draw.arc((mid - radius, y1 - 3 - radius, mid + radius, y1 - 3 + radius), 200, 340, fill=INK, width=1)
    draw.rectangle((mid - 5, y0 + 5, mid + 5, y0 + 11), fill=OX)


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
    bar: tuple[int, int, int],
) -> None:
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=PAPER)
    draw.rectangle((x0, y0, x1, y0 + 22), fill=bar)
    line(draw, (x0 + 8, y0 + 5), kicker, sans(12, 700), IVORY)
    chip = sans(11, 700)
    chip_w = status_chip(draw, x1 - 6, y0 + 4, status, chip)
    line(draw, (x1 - chip_w - 14, y0 + 5), source, sans(10, 700), CREAM, anchor="rt")
    scene(draw, (x0 + 8, y0 + 28, x0 + 78, y0 + 74))
    block(draw, headline, sans(20, 750), x0 + 86, y0 + 30, x1 - x0 - 94, INK, 22, 2)
    body = sans(12, 650)
    y = y0 + 80
    for fact in facts:
        y = block(draw, fact, body, x0 + 8, y, x1 - x0 - 16, INK, 15, 2)
        y += 2
        if y > y1 - 2:
            raise SystemExit(f"lead overflow: {kicker} y={y} bot={y1}")


def module(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    *,
    place: str,
    headline: str,
    body: str,
    source: str,
    status: str,
    bar: tuple[int, int, int],
) -> None:
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=PAPER)
    draw.rectangle((x0, y0, x1, y0 + 22), fill=bar)
    line(draw, (x0 + 8, y0 + 4), place, sans(13, 700), IVORY)
    chip = sans(11, 700)
    chip_w = status_chip(draw, x1 - 6, y0 + 3, status, chip)
    line(draw, (x1 - chip_w - 12, y0 + 5), source, sans(10, 700), CREAM, anchor="rt")
    y = block(draw, headline, sans(23, 750), x0 + 8, y0 + 28, x1 - x0 - 16, INK, 25, 1)
    y = block(draw, body, sans(12, 650), x0 + 8, y + 2, x1 - x0 - 16, INK, 14, 3)
    if y > y1 - 2:
        raise SystemExit(f"module overflow: {place} y={y} bot={y1}")


def draw_page() -> Image.Image:
    leads = (
        dict(
            place="Kyiv",
            kicker="KYIV · EUROPE",
            headline="Mall strike kills at least five",
            facts=[
                "A Thursday morning strike hit an Obolon shopping centre. Officials said at least five were killed.",
                "Mayor Klitschko said 31 were wounded in Kyiv, in the centre and Shevchenkivskyi, not all inside the mall.",
                "Germany summoned Russia\u2019s ambassador on Thursday. Embassy damage the BBC noted was Wednesday night.",
            ],
            source="BBC",
            status="CONFIRMED",
            scene=scene_mall,
        ),
        dict(
            place="WMO",
            kicker="WMO · GLOBAL",
            headline="WMO: strongest El Ni\u00f1o since 1950",
            facts=[
                "Celeste Saulo said it is the strongest since modern measurements began in 1950, \u201coff our monitoring charts\u201d.",
                "A peak is likely around December or January. Near-100% likelihood through March 2027; 80% for March\u2013May.",
                "Citing Copernicus: 10 days of global average temperature more than 2\u00b0C above the pre-industrial level.",
            ],
            source="WMO",
            status="OFFICIAL",
            scene=scene_climate,
        ),
        dict(
            place="India",
            kicker="INDIA · ASIA",
            headline="Rajya Sabha passes seat bills",
            facts=[
                "The 132nd Amendment Bill passed 177 to 65. None of 242 present abstained. Companion bills also cleared.",
                "About 50% more Lok Sabha and assembly seats, a 33% reservation for women, and delimitation.",
                "It still needs at least 14 of 28 states before presidential assent. The quota is not in force.",
            ],
            source="Indian Express",
            status="OFFICIAL",
            scene=scene_chamber,
        ),
    )
    modules = (
        dict(
            place="FRANCE\u2013DENMARK",
            label="Fr\u2013Dk",
            headline="Nuclear deterrence pact agreed",
            body="Macron and Frederiksen agreed a nuclear-deterrence framework complementary to NATO. It respects French independence and Denmark\u2019s existing nuclear-weapons policy.",
            source="\u00c9lys\u00e9e",
            status="OFFICIAL",
        ),
        dict(
            place="KOSOVO",
            label="Kosovo",
            headline="Two UNMIK staff declared barred",
            body="Kosovo declared two UNMIK staff personae non gratae. The UN said that doctrine does not apply to its personnel. UNMIK learned of the notices through social media.",
            source="UN",
            status="OFFICIAL",
        ),
        dict(
            place="GAZA",
            label="Gaza",
            headline="Storms damage 2,800 shelters",
            body="Storms have flooded or damaged more than 2,800 shelters. A five-year-old reportedly drowned in Al-Qarara, north of Khan Younis. The Secretary-General urged Israel to clear obstacles to relief.",
            source="UN",
            status="OFFICIAL",
        ),
        dict(
            place="NYALA",
            label="Nyala",
            headline="Suspected strike hits aid house",
            body="A suspected drone strike hit a guesthouse in Nyala, South Darfur, in the early hours. Staff, including the Deputy Humanitarian Coordinator, were reported unharmed. The building was badly damaged.",
            source="UN",
            status="OFFICIAL",
        ),
        dict(
            place="NEPAL",
            label="Nepal",
            headline="3 Dec: 3,915 declared dead",
            body="Nepal on Thursday declared dead 3,915 people missing after the August glacial flood. Uprety: 5,366 killed, including 623 foreigners from 19 countries. Not a new flood.",
            source="The Hindu / AFP",
            status="OFFICIAL",
        ),
        dict(
            place="HORMUZ",
            label="Hormuz",
            headline="IRGC said tanker struck a mine",
            body="The IRGC said an unnamed oil tanker struck a naval mine in the eastern Strait of Hormuz and caught fire. Iran International published that claim at 08:43 UTC. Not a confirmed blast.",
            source="Iran International",
            status="CLAIM",
        ),
        dict(
            place="RIYADH",
            label="Riyadh",
            headline="Debris injures four after intercept",
            body="Civil Defense said that at 1:59 a.m. Thursday, debris fell on an office tower after an intercept. Two Saudi citizens and two Egyptian residents were injured.",
            source="SPA",
            status="OFFICIAL",
        ),
        dict(
            place="ISRAEL",
            label="Israel",
            headline="Six MKs quit Bennett\u2019s coalition",
            body="All six MKs from Bennett\u2019s B\u2019Yachad faction said they were splitting and would talk independently with Eisenkot\u2019s Yashar. He has until Sunday to form a government or seek 14 more days. None formed.",
            source="JPost",
            status="REPORTED",
        ),
        dict(
            place="UN NEW YORK",
            label="UN NY",
            headline="Assembly adopts 70 texts",
            body="The General Assembly adopted 70 First Committee texts. Military AI 171 to 4, with 5 abstentions. Lethal autonomous weapons 168 to 5, with 9. Outer space 176 to 2, with 2.",
            source="UN",
            status="OFFICIAL",
        ),
        dict(
            place="BRAZIL",
            label="Brazil",
            headline="Security amendment promulgated",
            body="Thursday\u2019s act was promulgation of the public-security constitutional amendment. Vice-President Alckmin spoke of joining federal, state and city forces against organised crime.",
            source="Planalto",
            status="OFFICIAL",
        ),
    )
    tails = (
        dict(
            place="UN NY",
            line="UN: Security Council maritime debate in New York. IMO year totals for the Middle East: 150 vessel attacks, 26 seafarers killed, at least 50 seriously injured. Not a 3 Dec toll.",
        ),
        dict(
            place="India",
            line="The Hindu: the Supreme Court refused to bar seven Rajya Sabha MPs who left AAP from voting on the delimitation bills.",
        ),
        dict(
            place="India",
            line="The Hindu: the Supreme Court dismissed a plea to suspend the certificate of Ramayana: Rise of a Legend.",
        ),
        dict(
            place="India",
            line="The Hindu: RJD chief Lalu Prasad sought details from the Lok Sabha Speaker after reported cross-voting by party MPs.",
        ),
    )
    # One key per distinct place already on the page. India tails stay under
    # India. The Security Council line stays under UN NY. Continents are not counted.
    expected_places = (
        "Kyiv",
        "WMO",
        "India",
        "Fr\u2013Dk",
        "Kosovo",
        "Gaza",
        "Nyala",
        "Nepal",
        "Hormuz",
        "Riyadh",
        "Israel",
        "UN NY",
        "Brazil",
    )
    place_labels = [item["place"] for item in leads] + [item["label"] for item in modules]
    for item in tails:
        if item["place"] not in place_labels:
            place_labels.append(item["place"])
    story_count = len(leads) + len(modules) + len(tails)
    if story_count != 17 or tuple(place_labels) != expected_places or len(set(place_labels)) != 13:
        raise SystemExit(f"count mismatch stories={story_count} places={place_labels}")

    image = Image.new("RGB", (W, H), IVORY)
    draw = ImageDraw.Draw(image)

    # Masthead. The date is the largest type on the page.
    draw.rectangle((0, 0, W, 88), fill=OX)
    line(draw, (16, 6), "DAILY RECORD", sans(14, 700), IVORY)
    line(draw, (1008, 7), f"{story_count} STORIES  ·  {len(place_labels)} REGIONS", sans(12, 700), IVORY, anchor="rt")
    date = "Thursday 3 December 2026"
    date_face = serif(44, 700)
    line(draw, (16, 22), date, date_face, PAPER)
    place_face = sans(12, 650)
    place_rows = (
        "  ·  ".join(place_labels[:7]),
        "  ·  ".join(place_labels[7:]),
    )
    for row_index, place_row in enumerate(place_rows):
        line(draw, (1008, 42 + row_index * 14), place_row, place_face, CREAM, anchor="rt")
    tickers = (
        "KYIV  Mall strike kills five",
        "WMO  Strongest El Ni\u00f1o since 1950",
        "INDIA  Rajya Sabha passes seat bills",
    )
    tx = 16
    tick = sans(11, 650)
    for index, ticker in enumerate(tickers):
        used = line(draw, (tx, 72), ticker, tick, IVORY)
        tx += used + 16
        if index < 2:
            draw.rectangle((tx - 10, 74, tx - 7, 84), fill=CREAM)
    if tx > 860:
        raise SystemExit(f"ticker overflow tx={tx}")

    # Outcome numbers only.
    draw.rectangle((0, 88, W, 124), fill=PAPER)
    draw.rectangle((0, 88, W, 90), fill=INK)
    numbers = (
        ("5", "killed, Obolon mall"),
        ("31", "wounded in Kyiv"),
        ("2,800+", "shelters flooded"),
        ("3,915", "Nepal declared dead"),
        ("177\u201365", "Rajya Sabha vote"),
        ("14/28", "states to ratify"),
    )
    fig = serif(22, 700)
    label = sans(11, 650)
    for index, (figure, caption) in enumerate(numbers):
        x = index * W // 6
        nxt = (index + 1) * W // 6
        if index:
            draw.rectangle((x, 96, x + 1, 118), fill=STONE)
        line(draw, (x + 8, 92), figure, fig, OX)
        line(draw, (x + 8, 112), caption, label, SLATE)
        if text_width(label, caption) + 8 > (nxt - x):
            raise SystemExit(f"number label overflow: {caption}")
    draw.rectangle((0, 123, W, 125), fill=INK)

    # Six timed marks. No invented clocks.
    draw.rectangle((0, 125, W, 158), fill=CREAM)
    moments = (
        ("01:59 Thu", "Riyadh local, SPA"),
        ("Early hours", "Nyala, suspected, UN"),
        ("Morning", "Kyiv Obolon, BBC"),
        ("08:43 UTC", "IRGC claim published"),
        ("Morning", "Jerusalem split, JPost"),
        ("17:48 IST", "Rajya Sabha update"),
    )
    when_face = sans(11, 700)
    detail_face = sans(10, 650)
    for index, (when, detail) in enumerate(moments):
        x = 8 + index * (W // 6)
        draw.rectangle((x, 129, x + 8, 137), fill=OX)
        if index < 5:
            draw.rectangle((x + 8, 132, x + W // 6 - 8, 134), fill=OX)
        line(draw, (x, 138), when, when_face, INK)
        line(draw, (x, 149), detail, detail_face, SLATE)
    draw.rectangle((0, 157, W, 159), fill=INK)

    # Three lead columns.
    lead_top, lead_bot = 159, 340
    gap = 4
    col_w = (W - gap * 2) // 3
    draw.rectangle((0, lead_top, W, lead_bot), fill=INK)
    for index, spec in enumerate(leads):
        x0 = index * (col_w + gap)
        width = col_w if index < 2 else W - x0
        payload = {key: spec[key] for key in spec if key != "place"}
        lead_column(
            draw,
            (x0, lead_top, x0 + width, lead_bot),
            bar=LEAD_BARS[index],
            **payload,
        )
    draw.rectangle((0, lead_bot, W, lead_bot + 2), fill=INK)

    # Ten modules, two columns by five rows. No locator map.
    grid_top, grid_bot = 342, 858
    draw.rectangle((0, grid_top, W, grid_bot), fill=INK)
    cols, rows = 2, 5
    mod_gap = 4
    mod_w = (W - mod_gap) // cols
    mod_h = (grid_bot - grid_top - mod_gap * (rows - 1)) // rows
    if len(modules) != cols * rows:
        raise SystemExit("module grid is not full")
    for index, spec in enumerate(modules):
        col = index % cols
        row = index // cols
        x0 = col * (mod_w + mod_gap)
        y0 = grid_top + row * (mod_h + mod_gap)
        width = mod_w if col == 0 else W - x0
        payload = {key: spec[key] for key in spec if key != "label"}
        module(draw, (x0, y0, x0 + width, y0 + mod_h), bar=MODULE_BARS[index], **payload)
    draw.rectangle((0, grid_bot, W, grid_bot + 2), fill=INK)

    # Short tail.
    tail_top, tail_bot = 860, 966
    draw.rectangle((0, tail_top, W, tail_bot), fill=PAPER)
    draw.rectangle((0, tail_top, W, tail_top + 20), fill=SLATE)
    line(draw, (12, tail_top + 4), "ALSO ON 3 DECEMBER", sans(12, 700), IVORY)
    y = tail_top + 26
    tail_face = sans(12, 650)
    for item in tails:
        y = block(draw, item["line"], tail_face, 12, y, W - 24, INK, 15, 2)
        y += 3
        if y > tail_bot - 2:
            raise SystemExit(f"tail overflow y={y}")
    draw.rectangle((0, tail_bot, W, tail_bot + 2), fill=INK)

    # Date check, status gloss, artwork note.
    draw.rectangle((0, tail_bot + 2, W, H), fill=INK)
    line(
        draw,
        (12, 974),
        "Every item happened or was first reported on 3 Dec 2026.",
        sans(12, 700),
        PAPER,
    )
    legend = (
        ("OFFICIAL", "institution record"),
        ("CONFIRMED", "checked report"),
        ("REPORTED", "published account"),
        ("CLAIM", "one side\u2019s statement"),
    )
    lx = 12
    name_face = sans(11, 700)
    gloss_face = sans(11, 600)
    for name, gloss in legend:
        line(draw, (lx, 992), name, name_face, CREAM)
        lx += text_width(name_face, name) + word_gap(name_face) + 4
        used = line(draw, (lx, 992), gloss, gloss_face, STONE)
        lx += used + 16
    if lx > W - 8:
        raise SystemExit(f"legend overflow lx={lx}")
    line(
        draw,
        (12, 1008),
        "Scenes are editorial artwork, not photographs.",
        sans(11, 650),
        PAPER,
    )

    largest = max(size for size, _text in _USED_SIZES)
    date_sizes = [size for size, text in _USED_SIZES if text == date]
    if largest != 44 or date_sizes != [44]:
        raise SystemExit(f"date is not the unique largest type: {largest} {date_sizes}")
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
