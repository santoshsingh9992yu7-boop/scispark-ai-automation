
import asyncio
import json
from pathlib import Path
import edge_tts

ROOT = Path(__file__).resolve().parent.parent

SCRIPT_DIR = ROOT / "output" / "scripts"
AUDIO_DIR = ROOT / "output" / "audio"

VOICE = "en-US-AndrewNeural"


async def create_voice(text, output_file):
    communicate = edge_tts.Communicate(
        text=text,
        voice=VOICE,
        rate="+0%",
        volume="+0%"
    )

    await communicate.save(str(output_file))


async def main():
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)

    script_files = sorted(SCRIPT_DIR.glob("short_*.json"))

    if len(script_files) < 2:
        raise RuntimeError("Two generated scripts are required.")

    for script_file in script_files[:2]:

        with open(script_file, "r", encoding="utf-8") as file:
            data = json.load(file)

        narration = " ".join(
            scene["voiceover"]
            for scene in data["scenes"]
        )

        output_file = AUDIO_DIR / (
            script_file.stem + ".mp3"
        )

        print("Generating voice:", script_file.name)

        await create_voice(narration, output_file)

        print("Saved audio:", output_file)

    print("Both voiceovers generated successfully.")


if __name__ == "__main__":
    asyncio.run(main())
