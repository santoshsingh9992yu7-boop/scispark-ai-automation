
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VIDEO_DIR = ROOT / "output" / "videos"
SCRIPT_DIR = ROOT / "output" / "scripts"

EXPECTED_WIDTH = 1080
EXPECTED_HEIGHT = 1920
EXPECTED_DURATION = 30.0
TOLERANCE = 0.5

def get_video_info(video_path):
    result = subprocess.run(
        [
            "ffprobe",
            "-v", "error",
            "-show_entries",
            "format=duration:stream=codec_type,width,height",
            "-of", "json",
            str(video_path)
        ],
        capture_output=True,
        text=True,
        check=True
    )
    return json.loads(result.stdout)

def check_video(video_path):
    print(f"\nChecking: {video_path.name}")

    info = get_video_info(video_path)

    streams = info.get("streams", [])
    video_streams = [
        stream for stream in streams
        if stream.get("codec_type") == "video"
    ]
    audio_streams = [
        stream for stream in streams
        if stream.get("codec_type") == "audio"
    ]

    if not video_streams:
        raise RuntimeError("Video stream missing.")

    if not audio_streams:
        raise RuntimeError("Audio stream missing.")

    video = video_streams[0]
    duration = float(info["format"]["duration"])

    if video.get("width") != EXPECTED_WIDTH:
        raise RuntimeError("Incorrect video width.")

    if video.get("height") != EXPECTED_HEIGHT:
        raise RuntimeError("Incorrect video height.")

    if abs(duration - EXPECTED_DURATION) > TOLERANCE:
        raise RuntimeError(
            f"Video duration is {duration:.2f}s, expected 30s."
        )

    # Full file decoding test
    subprocess.run(
        [
            "ffmpeg",
            "-v", "error",
            "-i", str(video_path),
            "-f", "null",
            "-"
        ],
        check=True
    )

    print("PASS: 1080x1920")
    print(f"PASS: Duration {duration:.2f} seconds")
    print("PASS: Audio stream exists")
    print("PASS: Video decoding test")

def main():
    videos = sorted(VIDEO_DIR.glob("short_*.mp4"))
    scripts = sorted(SCRIPT_DIR.glob("short_*.json"))

    if len(videos) < 2:
        raise RuntimeError("Two rendered videos are required.")

    if len(scripts) < 2:
        raise RuntimeError("Two script files are required.")

    for video in videos[:2]:
        check_video(video)

    print("\nALL VIDEO QUALITY CHECKS PASSED.")

if __name__ == "__main__":
    main()
