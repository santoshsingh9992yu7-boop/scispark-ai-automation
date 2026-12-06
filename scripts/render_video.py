
import json
import subprocess
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent

SCRIPT_DIR = ROOT / "output" / "scripts"
AUDIO_DIR = ROOT / "output" / "audio"
SUBTITLE_DIR = ROOT / "output" / "subtitles"
VIDEO_DIR = ROOT / "output" / "videos"
TEMP_DIR = ROOT / "output" / "temp"

WIDTH = 1080
HEIGHT = 1920
FPS = 24
SCENE_SECONDS = 10

def get_font(size):
    font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    try:
        return ImageFont.truetype(font_path, size)
    except OSError:
        return ImageFont.load_default()

def wrap_text(text, width=25):
    return textwrap.wrap(str(text), width=width)

def create_scene_image(scene, scene_number, title, output_path):
    image = Image.new("RGB", (WIDTH, HEIGHT), (8, 15, 35))
    draw = ImageDraw.Draw(image)

    # Background grid
    for x in range(0, WIDTH, 90):
        draw.line((x, 0, x, HEIGHT), fill=(20, 35, 65), width=2)

    for y in range(0, HEIGHT, 90):
        draw.line((0, y, WIDTH, y), fill=(20, 35, 65), width=2)

    # Science-inspired graphic
    center_x = WIDTH // 2
    center_y = 850

    draw.ellipse(
        (center_x - 250, center_y - 250,
         center_x + 250, center_y + 250),
        outline=(40, 180, 255),
        width=9
    )

    draw.ellipse(
        (center_x - 170, center_y - 170,
         center_x + 170, center_y + 170),
        outline=(100, 100, 255),
        width=6
    )

    draw.ellipse(
        (center_x - 65, center_y - 65,
         center_x + 65, center_y + 65),
        fill=(30, 150, 255)
    )

    # Scene number
    draw.text(
        (75, 100),
        f"SCENE {scene_number}/3",
        font=get_font(38),
        fill=(80, 210, 255)
    )

    # Channel name
    draw.text(
        (75, 175),
        "SciSpark",
        font=get_font(55),
        fill=(255, 255, 255)
    )

    # Video title
    y = 1320
    for line in wrap_text(title, 24)[:3]:
        draw.text(
            (75, y),
            line,
            font=get_font(58),
            fill=(255, 255, 255)
        )
        y += 80

    # Scene narration text
    narration = scene.get("voiceover", "")
    y += 55

    for line in wrap_text(narration, 32)[:4]:
        draw.text(
            (75, y),
            line,
            font=get_font(34),
            fill=(160, 210, 235)
        )
        y += 48

    draw.text(
        (75, 1810),
        "THE SCIENCE BEHIND WHAT SHOULDN'T BE POSSIBLE.",
        font=get_font(19),
        fill=(100, 180, 220)
    )

    image.save(output_path)

def run_command(command):
    print("Running:", " ".join(map(str, command)))
    subprocess.run(command, check=True)

def main():
    VIDEO_DIR.mkdir(parents=True, exist_ok=True)
    TEMP_DIR.mkdir(parents=True, exist_ok=True)

    script_files = sorted(SCRIPT_DIR.glob("short_*.json"))

    if len(script_files) < 2:
        raise RuntimeError("Two generated script JSON files are required.")

    for script_file in script_files[:2]:
        short_id = script_file.stem

        audio_file = AUDIO_DIR / f"{short_id}.mp3"
        subtitle_file = SUBTITLE_DIR / f"{short_id}.srt"
        final_video = VIDEO_DIR / f"{short_id}.mp4"

        if not audio_file.exists():
            raise FileNotFoundError(f"Missing audio: {audio_file}")

        if not subtitle_file.exists():
            raise FileNotFoundError(f"Missing subtitles: {subtitle_file}")

        with open(script_file, "r", encoding="utf-8") as file:
            data = json.load(file)

        scenes = data.get("scenes", [])

        if len(scenes) != 3:
            raise RuntimeError(
                f"{short_id} must contain exactly 3 scenes."
            )

        title = data.get("title", "SciSpark Science Short")

        segment_files = []

        for index, scene in enumerate(scenes, start=1):
            image_file = TEMP_DIR / f"{short_id}_scene_{index}.png"
            segment_file = TEMP_DIR / f"{short_id}_scene_{index}.mp4"

            create_scene_image(
                scene,
                index,
                title,
                image_file
            )

            # Create a slow zoom animation from each scene image
            video_filter = (
                "zoompan="
                "z='min(zoom+0.0005,1.12)':"
                "d=240:"
                "s=1080x1920:"
                "fps=24,"
                "setsar=1"
            )

            run_command([
                "ffmpeg",
                "-y",
                "-loop", "1",
                "-i", str(image_file),
                "-vf", video_filter,
                "-t", str(SCENE_SECONDS),
                "-r", str(FPS),
                "-c:v", "libx264",
                "-pix_fmt", "yuv420p",
                str(segment_file)
            ])

            segment_files.append(segment_file)

        # Create a list for joining all three scenes
        concat_file = TEMP_DIR / f"{short_id}_concat.txt"

        with open(concat_file, "w", encoding="utf-8") as file:
            for segment in segment_files:
                file.write(f"file '{segment.resolve()}'\n")

        # Join scenes and add narration and subtitles
        subtitle_filter = (
            f"subtitles={subtitle_file}:"
            "force_style='FontName=DejaVu Sans,"
            "FontSize=18,"
            "PrimaryColour=&H00FFFFFF,"
            "OutlineColour=&H00000000,"
            "BorderStyle=1,"
            "Outline=2,"
            "Alignment=2,"
            "MarginV=120'"
        )

        run_command([
            "ffmpeg",
            "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", str(concat_file),
            "-i", str(audio_file),
            "-vf", subtitle_filter,
            "-map", "0:v:0",
            "-map", "1:a:0",
            "-af", "apad",
            "-t", "30",
            "-c:v", "libx264",
            "-preset", "ultrafast",
            "-crf", "23",
            "-pix_fmt", "yuv420p",
            "-c:a", "aac",
            "-b:a", "128k",
            "-movflags", "+faststart",
            str(final_video)
        ])

        print("VIDEO CREATED:", final_video)

    print("Both SciSpark videos rendered successfully.")

if __name__ == "__main__":
    main()
