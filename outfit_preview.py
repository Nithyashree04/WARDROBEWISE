
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
from io import BytesIO
import math


def create_outfit_preview(items, outfit_name="My Outfit", score=None):

    width = 1200

    item_count = len(items)
    columns = min(3, max(1, item_count))
    rows = max(1, math.ceil(item_count / columns))

    image_width = 330
    image_height = 330
    card_height = 420
    gap_x = 35
    gap_y = 35

    start_y = 230

    # Automatically increase canvas height for additional clothing items.
    height = (
        start_y
        + rows * card_height
        + (rows - 1) * gap_y
        + 100
    )

    canvas = Image.new("RGB", (width, height), "#F5F1EC")
    draw = ImageDraw.Draw(canvas)

    try:
        title_font = ImageFont.truetype("arial.ttf", 48)
        subtitle_font = ImageFont.truetype("arial.ttf", 25)
        label_font = ImageFont.truetype("arial.ttf", 21)
        small_font = ImageFont.truetype("arial.ttf", 17)
    except OSError:
        title_font = ImageFont.load_default()
        subtitle_font = ImageFont.load_default()
        label_font = ImageFont.load_default()
        small_font = ImageFont.load_default()

    draw.text(
        (50, 35),
        "WARDROBEWISE",
        fill="#333333",
        font=subtitle_font
    )

    draw.text(
        (50, 85),
        outfit_name,
        fill="#222222",
        font=title_font
    )

    if score is not None:
        draw.text(
            (50, 155),
            f"Compatibility Score: {score}/100",
            fill="#555555",
            font=subtitle_font
        )

    total_width = (
        columns * image_width
        + (columns - 1) * gap_x
    )

    start_x = (width - total_width) // 2

    for index, item in enumerate(items):

        row = index // columns
        column = index % columns

        x = start_x + column * (image_width + gap_x)
        y = start_y + row * (card_height + gap_y)

        draw.rounded_rectangle(
            (
                x,
                y,
                x + image_width,
                y + card_height
            ),
            radius=20,
            fill="#FFFFFF"
        )

        image_path = item[5] if len(item) > 5 else None

        clothing_name = str(item[1])
        category = str(item[2])
        colour = str(item[3])

        image_loaded = False

        if image_path:

            path = Path(image_path)

            if not path.is_absolute():
                path = Path(__file__).resolve().parent / path

            if path.exists():

                try:
                    image = Image.open(path).convert("RGB")

                    image.thumbnail(
                        (image_width - 30, image_height - 30)
                    )

                    image_x = x + (
                        image_width - image.width
                    ) // 2

                    image_y = y + 15 + (
                        image_height - 30 - image.height
                    ) // 2

                    canvas.paste(image, (image_x, image_y))

                    image_loaded = True

                except Exception:
                    image_loaded = False

        if not image_loaded:
            draw.text(
                (x + 90, y + 150),
                "Image unavailable",
                fill="#777777",
                font=label_font
            )

        draw.text(
            (x + 15, y + 350),
            clothing_name[:28],
            fill="#222222",
            font=label_font
        )

        draw.text(
            (x + 15, y + 385),
            f"{category} | {colour}",
            fill="#777777",
            font=small_font
        )

    footer_y = start_y + rows * card_height + (rows - 1) * gap_y + 30

    draw.text(
        (50, footer_y),
        "Organise • Discover • Style",
        fill="#777777",
        font=subtitle_font
    )

    output = BytesIO()

    canvas.save(output, format="PNG")

    output.seek(0)

    return output
