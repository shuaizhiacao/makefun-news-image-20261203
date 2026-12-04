#!/usr/bin/env python3
"""Draw the 3 December 2026 world-news page and write entry.png.

Build-time only. The grader runs main.py, which copies the finished file.
Requires Pillow. Fonts are the SIL OFL files in ./fonts/.
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
FONT_DIR = ROOT / "fonts"
SERIF_PATH = FONT_DIR / "SourceSerif4[opsz,wght].ttf"
SANS_PATH = FONT_DIR / "SourceSans3[wght].ttf"

W = H = 1024

INK = (18, 16, 14)
PAPER = (244, 239, 228)
PAPER_BAND = (250, 246, 238)
CREAM = (244, 239, 228)
KICKER = (122, 34, 26)


def load_font(path: Path, size: int, weight: int, opsz: int | None = None) -> ImageFont.FreeTypeFont:
    font = ImageFont.truetype(str(path), size)
    if opsz is None:
        font.set_variation_by_axes([weight])
    else:
        font.set_variation_by_axes([weight, opsz])
    return font


def main() -> None:
    # Three sizes only: 64 masthead, 40 headlines, 36 labels and decks.
    mast = load_font(SERIF_PATH, 64, 800, 60)
    head = load_font(SERIF_PATH, 40, 700, 40)
    body = load_font(SANS_PATH, 36, 600)
    label = load_font(SANS_PATH, 36, 700)

    image = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(image)

    margin = 28
    content_w = W - margin * 2

    # Masthead. Date is the largest type on the page.
    mast_h = 156
    draw.rectangle((0, 0, W, mast_h), fill=INK)
    draw.text((margin, 2), "THURSDAY", font=mast, fill=CREAM)
    date = "3 DECEMBER 2026"
    draw.text((W - margin - mast.getlength(date), 2), date, font=mast, fill=CREAM)

    sub = "WORLD NEWS IN FIVE STORIES"
    regions = "EUROPE · GLOBAL · ASIA · MIDDLE EAST · AFRICA"
    if label.getlength(sub) > content_w or label.getlength(regions) > content_w:
        raise SystemExit("masthead label wider than the column")
    draw.text((margin, 74), sub, font=label, fill=CREAM)
    draw.text((margin, 112), regions, font=label, fill=CREAM)

    stories = [
        (
            "EUROPE",
            "Five killed in Kyiv; Germany summons Russia",
            [
                "Thursday a Russian strike hit an Obolon centre.",
                "BBC, citing Kyiv officials, said at least five were killed.",
                "Klitschko said 31 were wounded; figures still updating.",
            ],
        ),
        (
            "GLOBAL",
            "WMO: strongest El Niño since 1950",
            [
                "A peak is likely in December or January, WMO said.",
                "Near-certain to persist through March 2027, the agency said.",
                "Saulo cited Copernicus: 10 days more than 2°C pre-industrial.",
            ],
        ),
        (
            "ASIA",
            "India passes seats, quota and delimitation",
            [
                "Rajya Sabha voted 177 to 65 of 242, with two companion bills.",
                "About 50% more seats, and a 33% quota for women.",
                "It still needs ratification by at least 14 of 28 states.",
            ],
        ),
        (
            "MIDDLE EAST",
            "UN: more than 2,800 shelters damaged",
            [
                "A five-year-old reportedly drowned in Al-Qarara, the UN said.",
                "Some two thirds live in tents or makeshift shelters.",
                "He urged Israeli authorities to clear obstacles to relief.",
            ],
        ),
        (
            "AFRICA",
            "Suspected strike hits Nyala guesthouse",
            [
                "An early-hours strike hit an aid guesthouse in Nyala.",
                "UN staff, including a deputy coordinator, were unharmed.",
                "In Nyala, South Darfur, the building was badly damaged.",
            ],
        ),
    ]

    top = mast_h
    footer = 0
    usable = H - top - footer
    band_h = usable // 5

    # Ink-tested. Headline ink ends 40 px below its origin; body lines clear at 42.
    body_step = 42
    head_step = 40
    gap = 4

    for index, (kicker, headline, lines) in enumerate(stories):
        y0 = top + index * band_h
        y1 = top + (index + 1) * band_h if index < 4 else H - footer
        if index % 2 == 1:
            draw.rectangle((0, y0, W, y1), fill=PAPER_BAND)

        if len(lines) != 3:
            raise SystemExit(f"{kicker} must have three deck lines")
        if head.getlength(headline) > content_w:
            raise SystemExit(f"headline too wide: {headline}")
        for line in lines:
            if body.getlength(line) > content_w:
                raise SystemExit(f"deck line too wide: {line}")

        block = head_step + gap + (len(lines) - 1) * body_step + 38
        y = y0 + max(6, (y1 - y0 - block) // 2)

        kicker_w = label.getlength(kicker)
        if kicker_w + 22 + head.getlength(headline) > content_w:
            raise SystemExit(f"kicker and headline overlap: {kicker} / {headline}")
        draw.text((margin, y + 6), kicker, font=label, fill=KICKER)
        draw.text((margin + kicker_w + 22, y), headline, font=head, fill=INK)
        y += head_step + gap
        # Last line's ink ends about 36 px below its origin, not a full step.
        deck_end = y + (len(lines) - 1) * body_step + 38
        if deck_end > y1:
            raise SystemExit(f"{kicker} overflows: ink {deck_end} past band {y1}")
        for line in lines:
            draw.text((margin, y), line, font=body, fill=INK)
            y += body_step

    out = ROOT / "entry.png"
    image.save(out, format="PNG", optimize=True)
    print(f"wrote {out} bytes={out.stat().st_size} size={image.size}")


if __name__ == "__main__":
    main()
