
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

SCRIPT_DIR = ROOT / "output" / "scripts"
VIDEO_DIR = ROOT / "output" / "videos"
UPLOAD_DIR = ROOT / "output" / "upload"

def clean_list(value):
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    if isinstance(value, str):
        return [item.strip() for item in value.split(",") if item.strip()]
    return []

def main():
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    script_files = sorted(SCRIPT_DIR.glob("short_*.json"))

    if len(script_files) < 2:
        raise RuntimeError("Two generated scripts are required.")

    for script_file in script_files[:2]:
        short_id = script_file.stem
        video_file = VIDEO_DIR / f"{short_id}.mp4"

        if not video_file.exists():
            raise FileNotFoundError(
                f"Video not found: {video_file}"
            )

        with open(script_file, "r", encoding="utf-8") as file:
            data = json.load(file)

        title = str(data.get("title", "")).strip()
        description = str(
            data.get("description", data.get("desc", ""))
        ).strip()

        hashtags = clean_list(data.get("hashtags", []))
        tags = clean_list(data.get("tags", []))

        if not title:
            raise RuntimeError(f"Missing title in {script_file.name}")

        if not description:
            raise RuntimeError(
                f"Missing description in {script_file.name}"
            )

        if len(title) > 100:
            raise RuntimeError(
                f"Title exceeds 100 characters: {short_id}"
            )

        if len(tags) == 0:
            raise RuntimeError(f"Missing tags: {short_id}")

        hashtag_text = " ".join(
            tag if tag.startswith("#") else f"#{tag}"
            for tag in hashtags
        )

        output_text = f"""SCISPARK YOUTUBE UPLOAD PACKAGE

VIDEO FILE:
{video_file.name}

TITLE:
{title}

DESCRIPTION:
{description}

HASHTAGS:
{hashtag_text}

YOUTUBE TAGS:
{", ".join(tags)}

CHANNEL:
SciSpark

TAGLINE:
The science behind what shouldn't be possible.
"""

        output_file = UPLOAD_DIR / f"{short_id}_upload.txt"

        with open(output_file, "w", encoding="utf-8") as file:
            file.write(output_text)

        print("Upload package created:", output_file)

    print("Both YouTube upload packages are ready.")

if __name__ == "__main__":
    main()
