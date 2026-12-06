
import json
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent

SCRIPT_DIR = ROOT / "output" / "scripts"
THUMBNAIL_DIR = ROOT / "output" / "thumbnails"

WIDTH = 1080
HEIGHT = 1920

def get_font(size, bold=False):
    if bold:
        path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    else:
        path = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

    return ImageFont.truetype(path, size)

def create_thumbnail(title, output_path):
    image = Image.new(
        "RGB",
        (WIDTH, HEIGHT),
        (5, 12, 32)
    )

    draw = ImageDraw.Draw(image)

    # Background grid
    for x in range(0, WIDTH, 80):
        draw.line(
            (x, 0, x, HEIGHT),
            fill=(15, 35, 65),
            width=2
        )

    for y in range(0, HEIGHT, 80):
        draw.line(
            (0, y, WIDTH, y),
            fill=(15, 35, 65),
            width=2
        )

    # Glowing science-inspired circles
    center_x = WIDTH // 2
    center_y = 800

    for radius, color, width in [
        (320, (20, 100, 190), 8),
        (245, (30, 150, 240), 6),
        (155, (60, 180, 255), 5),
    ]:
        draw.ellipse(
            (
                center_x - radius,
                center_y - radius,
                center_x + radius,
                center_y + radius
            ),
            outline=color,
            width=width
        )

    # Center object
    draw.ellipse(
        (
            center_x - 85,
            center_y - 85,
            center_x + 85,
            center_y + 85
        ),
        fill=(20, 130, 255)
    )

    # Channel branding
    draw.text(
        (70, 100),
        "SciSpark",
        font=get_font(72, True),
        fill=(255, 255, 255)
    )

    draw.text(
        (75, 200),
        "SCIENCE EXPLAINED",
        font=get_font(29, True),
        fill=(70, 200, 255)
    )

    # Main title
    title_lines = textwrap.wrap(title.upper(), width=19)

    y = 1260

    for line in title_lines[:4]:
        draw.text(
            (65, y),
            line,
            font=get_font(62, True),
            fill=(255, 255, 255),
            stroke_width=2,
            stroke_fill=(0, 0, 0)
        )
        y += 92

    # Bottom branding
    draw.text(
        (70, 1770),
        "THE SCIENCE BEHIND WHAT SHOULDN'T BE POSSIBLE.",
        font=get_font(19, True),
        fill=(100, 190, 240)
    )

    image.save(output_path, format="PNG")

def main():
    THUMBNAIL_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    scripts = sorted(
        SCRIPT_DIR.glob("short_*.json")
    )

    if len(scripts) < 2:
        raise RuntimeError(
            "Two generated scripts are required."
        )

    for script_file in scripts[:2]:
        with open(
            script_file,
            "r",
            encoding="utf-8"
        ) as file:
            data = json.load(file)

        title = data.get("title", "").strip()

        if not title:
            raise RuntimeError(
                f"Missing title: {script_file.name}"
            )

        output_file = (
            THUMBNAIL_DIR /
            f"{script_file.stem}_thumbnail.png"
        )

        create_thumbnail(
            title,
            output_file
        )

        print("Thumbnail created:", output_file)

    print("Both SciSpark thumbnails generated.")

if __name__ == "__main__":
    main()
