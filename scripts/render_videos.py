
import json
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent

SCRIPT_DIR = ROOT / "output" / "scripts"
AUDIO_DIR = ROOT / "output" / "audio"
SUBTITLE_DIR = ROOT / "output" / "subtitles"
VIDEO_DIR = ROOT / "output" / "videos"
TEMP_DIR = ROOT / "output" / "render_temp"

WIDTH = 720
HEIGHT = 1280
FPS = 15
SCENE_SECONDS = 10
TOTAL_SECONDS = 30

BG = (5, 12, 30)
BLUE = (35, 160, 255)
WHITE = (245, 248, 255)


def font(size, bold=False):
    path = (
        "/usr/share/fonts/truetype/dejavu/"
        + ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")
    )
    return ImageFont.truetype(path, size)


def wrap_text(text, max_chars=27):
    words = str(text).split()
    lines = []
    current = ""

    for word in words:
        candidate = f"{current} {word}".strip()

        if len(candidate) > max_chars and current:
            lines.append(current)
            current = word
        else:
            current = candidate

    if current:
        lines.append(current)

    return lines


def make_scene_image(title, scene_number, output_path):
    image = Image.new("RGB", (WIDTH, HEIGHT), BG)
    draw = ImageDraw.Draw(image)

    # Technical background grid
    for x in range(0, WIDTH, 60):
        draw.line((x, 0, x, HEIGHT), fill=(13, 30, 55), width=1)

    for y in range(0, HEIGHT, 60):
        draw.line((0, y, WIDTH, y), fill=(13, 30, 55), width=1)

    # SciSpark branding
    draw.text(
        (45, 45),
        "SciSpark",
        font=font(38, True),
        fill=WHITE
    )

    draw.text(
        (48, 95),
        "THE SCIENCE BEHIND WHAT SHOULDN'T BE POSSIBLE",
        font=font(12, True),
        fill=BLUE
    )

    # Animated-science graphic
    cx, cy = WIDTH // 2, 510

    for radius in (95, 145, 200):
        draw.ellipse(
            (cx-radius, cy-radius, cx+radius, cy+radius),
            outline=BLUE,
            width=3
        )

    draw.ellipse(
        (cx-48, cy-48, cx+48, cy+48),
        fill=(20, 110, 205),
        outline=WHITE,
        width=3
    )

    marker_positions = [
        (cx, cy-200),
        (cx+145, cy),
        (cx, cy+145),
        (cx-145, cy)
    ]

    for px, py in marker_positions:
        draw.ellipse(
            (px-12, py-12, px+12, py+12),
            fill=WHITE
        )

    # Scene indicator
    draw.rounded_rectangle(
        (45, 790, 250, 845),
        radius=18,
        fill=(15, 65, 110)
    )

    draw.text(
        (65, 801),
        f"SCENE 0{scene_number}",
        font=font(23, True),
        fill=WHITE
    )

    # Video title
    y = 900

    for line in wrap_text(title.upper(), 23)[:3]:
        draw.text(
            (45, y),
            line,
            font=font(34, True),
            fill=WHITE
        )
        y += 45

    image.save(output_path)


def run(command):
    subprocess.run(command, check=True)


def render_one(script_file):
    with open(script_file, "r", encoding="utf-8") as file:
        data = json.load(file)

    title = str(data.get("title", "SciSpark Science")).strip()
    scenes = data.get("scenes", [])

    if len(scenes) != 3:
        raise RuntimeError(
            f"{script_file.name} must contain exactly 3 scenes."
        )

    audio_file = AUDIO_DIR / f"{script_file.stem}.mp3"
    subtitle_file = SUBTITLE_DIR / f"{script_file.stem}.srt"

    if not audio_file.exists():
        raise FileNotFoundError(
            f"Voiceover missing: {audio_file}"
        )

    if not subtitle_file.exists():
        raise FileNotFoundError(
            f"Subtitle file missing: {subtitle_file}"
        )

    work_dir = TEMP_DIR / script_file.stem
    work_dir.mkdir(parents=True, exist_ok=True)
    VIDEO_DIR.mkdir(parents=True, exist_ok=True)

    clip_files = []

    # Create three 10-second scene clips
    for index, scene in enumerate(scenes, start=1):
        image_file = work_dir / f"scene_{index}.png"
        clip_file = work_dir / f"clip_{index}.mp4"

        make_scene_image(
            title,
            index,
            image_file
        )

        run([
            "ffmpeg", "-y",
            "-loop", "1",
            "-i", str(image_file),
            "-vf",
            "zoompan=z='min(zoom+0.0005,1.07)':"
            "d=150:s=720x1280:fps=15",
            "-t", str(SCENE_SECONDS),
            "-an",
            "-c:v", "libx264",
            "-preset", "ultrafast",
            "-pix_fmt", "yuv420p",
            str(clip_file)
        ])

        clip_files.append(clip_file)

    # Join the three scene clips
    concat_file = work_dir / "clips.txt"

    with open(concat_file, "w", encoding="utf-8") as file:
        for clip in clip_files:
            file.write(f"file '{clip.name}'\n")

    silent_video = work_dir / "silent.mp4"
    output_file = VIDEO_DIR / f"{script_file.stem}.mp4"

    run([
        "ffmpeg", "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", str(concat_file),
        "-c", "copy",
        str(silent_video)
    ])

    # Use a relative subtitle path for FFmpeg
    subtitle_relative = subtitle_file.relative_to(ROOT).as_posix()

    subtitle_filter = (
        f"subtitles=filename='{subtitle_relative}':"
        "force_style='FontName=DejaVu Sans,"
        "FontSize=18,"
        "Bold=1,"
        "PrimaryColour=&H00FFFFFF,"
        "OutlineColour=&H00000000,"
        "BorderStyle=1,"
        "Outline=2,"
        "Shadow=1,"
        "Alignment=2,"
        "MarginV=100'"
    )

    # Add voiceover and permanently burn subtitles
    run([
        "ffmpeg", "-y",
        "-i", str(silent_video),
        "-i", str(audio_file),
        "-vf", subtitle_filter,
        "-map", "0:v:0",
        "-map", "1:a:0",
        "-af", "apad",
        "-t", str(TOTAL_SECONDS),
        "-c:v", "libx264",
        "-preset", "ultrafast",
        "-crf", "23",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "128k",
        "-movflags", "+faststart",
        "-shortest",
        str(output_file)
    ])

    print("Rendered video:", output_file)


def main():
    scripts = sorted(SCRIPT_DIR.glob("short_*.json"))

    if len(scripts) < 2:
        raise RuntimeError(
            "Two generated scripts are required."
        )

    for script_file in scripts[:2]:
        render_one(script_file)

    print("SciSpark video rendering completed.")


if __name__ == "__main__":
    main()
