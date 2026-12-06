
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
        raise RuntimeError("GEMINI_API_KEY is missing")

    client = genai.Client(api_key=api_key)

    prompt = f"""
Create a scientifically accurate 30-second SciSpark YouTube Short.

Topic: {topic["topic"]}
Category: {topic["category"]}
Visual style: {topic["style"]}

Requirements:
- English only.
- Audience: United States.
- Three scenes: 0-10s, 10-20s, 20-30s.
- Strong first-second curiosity hook.
- Simple, scientifically accurate explanations.
- Approximately 18-22 spoken words per scene.
- Detailed visual prompt for each scene.
- Vertical 9:16 video.

Return ONLY valid JSON:

{{
  "title": "Engaging title",
  "topic": "{topic["topic"]}",
  "duration_seconds": 30,
  "language": "English",
  "scenes": [
    {{
      "time": "0-10s",
      "voiceover": "Narration",
      "visual_prompt": "Visual directions"
    }},
    {{
      "time": "10-20s",
      "voiceover": "Narration",
      "visual_prompt": "Visual directions"
    }},
    {{
      "time": "20-30s",
      "voiceover": "Narration",
      "visual_prompt": "Visual directions"
    }}
  ],
  "description": "SEO description",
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
        raise ValueError("Expected exactly three scenes")

    if data.get("duration_seconds") != 30:
        raise ValueError("Expected 30-second script")

    return data


def main():
    with open(TOPICS_FILE, encoding="utf-8") as file:
        topics = json.load(file)["topics"]

    if len(topics) < 2:
        raise ValueError("At least two topics are required")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    for topic in topics[:2]:
        print("Generating:", topic["topic"])

        script = generate_script(topic)

        output_file = OUTPUT_DIR / f"short_{topic['id']}.json"

        with open(output_file, "w", encoding="utf-8") as file:
            json.dump(script, file, indent=2, ensure_ascii=False)

        print("Saved:", output_file)


if __name__ == "__main__":
    main()
