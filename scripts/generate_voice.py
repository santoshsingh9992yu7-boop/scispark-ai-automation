
import asyncio
import json
from pathlib import Path
import edge_tts

ROOT = Path(__file__).resolve().parent.parent
SCRIPT_DIR = ROOT / "output" / "scripts"
AUDIO_DIR = ROOT / "output" / "audio"

VOICE = "en-US-GuyNeural"


async def create_voice(script_file):
    with open(script_file, "r", encoding="utf-8") as file:
        data = json.load(file)

    narration = " ".join(
        scene["voiceover"]
        for scene in data["scenes"]
    )

    if not narration.strip():
        raise ValueError(f"No narration found in {script_file.name}")

    AUDIO_DIR.mkdir(parents=True, exist_ok=True)

    audio_file = AUDIO_DIR / f"{script_file.stem}.mp3"

    communicate = edge_tts.Communicate(
        narration,
        VOICE,
        rate="+0%",
        volume="+0%"
    )

    await communicate.save(str(audio_file))

    print(f"Voiceover saved: {audio_file}")


async def main():
    if not SCRIPT_DIR.exists():
        raise FileNotFoundError("Generated scripts folder not found.")

    script_files = sorted(SCRIPT_DIR.glob("short_*.json"))

    if len(script_files) < 2:
        raise ValueError("Two generated script files are required.")

    for script_file in script_files[:2]:
        print("Creating voiceover:", script_file.name)
        await create_voice(script_file)

    print("Both SciSpark voiceovers generated successfully.")


if __name__ == "__main__":
    asyncio.run(main())
