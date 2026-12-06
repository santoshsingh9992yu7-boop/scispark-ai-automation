
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT_DIR = ROOT / "output" / "scripts"
SUBTITLE_DIR = ROOT / "output" / "subtitles"


def main():
    SUBTITLE_DIR.mkdir(parents=True, exist_ok=True)

    script_files = sorted(SCRIPT_DIR.glob("short_*.json"))

    if len(script_files) < 2:
        raise RuntimeError("Two generated scripts are required.")

    for script_file in script_files[:2]:
        with open(script_file, "r", encoding="utf-8") as file:
            data = json.load(file)

        subtitles = []
        index = 1

        for scene in data["scenes"]:
            start, end = scene["time"].replace("s", "").split("-")

            start_seconds = int(start)
            end_seconds = int(end)

            def timestamp(seconds):
                hours = seconds // 3600
                minutes = (seconds % 3600) // 60
                secs = seconds % 60
                return f"{hours:02}:{minutes:02}:{secs:02},000"

            subtitles.append(
                f"{index}\n"
                f"{timestamp(start_seconds)} --> {timestamp(end_seconds)}\n"
                f"{scene['voiceover']}\n"
            )

            index += 1

        output_file = SUBTITLE_DIR / f"{script_file.stem}.srt"

        with open(output_file, "w", encoding="utf-8") as file:
            file.write("\n".join(subtitles))

        print("Created:", output_file)

    print("Subtitle generation completed.")


if __name__ == "__main__":
    main()
