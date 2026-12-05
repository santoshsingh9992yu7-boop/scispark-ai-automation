
import os
import json
from pathlib import Path
from google import genai

ROOT = Path(__file__).resolve().parent.parent
TOPICS_FILE = ROOT / "data" / "topics.json"
OUTPUT_DIR = ROOT / "output" / "scripts"


def generate_script(topic):
    api_key = os.environ.get("GEMINI_API_KEY")

    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is missing.")

    client = genai.Client(api_key=api_key)

    topic_name = topic["topic"]
    category = topic["category"]
    visual_style = topic["style"]

    prompt = f"""
You are the science scriptwriter for SciSpark.

Tagline: The science behind what shouldn't be possible.

Create one scientifically accurate YouTube Short.

TOPIC: {topic_name}
CATEGORY: {category}
VISUAL STYLE: {visual_style}

REQUIREMENTS:
- English only.
- Exactly 30 seconds.
- Vertical 9:16 video.
- Three scenes: 0-10s, 10-20s, 20-30s.
- Strong curiosity hook in the first sentence.
- Simple explanations for a US audience.
- No invented scientific claims.
- Approximately 18-22 spoken words per scene.
- Detailed visual directions for every scene.
- End with a memorable scientific takeaway.

Return ONLY valid JSON in this format:

{{
  "title": "Engaging title",
  "topic": "{topic_name}",
  "duration_seconds": 30,
  "language": "English",
  "scenes": [
    {{
      "time": "0-10s",
      "voiceover": "Narration",
      "visual_prompt": "Visual direction"
    }},
    {{
      "time": "10-20s",
      "voiceover": "Narration",
      "visual_prompt": "Visual direction"
    }},
    {{
      "time": "20-30s",
      "voiceover": "Narration",
      "visual_prompt": "Visual direction"
    }}
  ],
  "description": "SEO-friendly description",
  "hashtags": ["#Science", "#Engineering", "#SciSpark"],
  "tags": ["science", "engineering", "technology"]
}}
"""

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    result = response.text.strip()
    result = result.replace("```json", "").replace("```", "").strip()

    data = json.loads(result)

    if len(data.get("scenes", [])) != 3:
        raise ValueError("Script must contain exactly 3 scenes.")

    if data.get("duration_seconds") != 30:
        raise ValueError("Script duration must be 30 seconds.")

    return data


def main():
    with open(TOPICS_FILE, "r", encoding="utf-8") as file:
        topics_data = json.load(file)

    topics = topics_data.get("topics", [])

    if len(topics) < 2:
        raise ValueError("At least two topics are required.")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    for topic in topics[:2]:
        print("Generating:", topic["topic"])

        script = generate_script(topic)

        output_file = OUTPUT_DIR / f"short_{topic['id']}.json"

        with open(output_file, "w", encoding="utf-8") as file:
            json.dump(script, file, indent=2, ensure_ascii=False)

        print("Saved:", output_file)

    print("Two SciSpark scripts generated successfully.")


if __name__ == "__main__":
    main()
