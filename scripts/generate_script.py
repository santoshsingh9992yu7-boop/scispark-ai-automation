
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

    prompt = f"""
You are the science scriptwriter for SciSpark.

Channel tagline:
"The science behind what shouldn't be possible."

Create one scientifically accurate YouTube Short.

TOPIC: {topic["topic"]}
CATEGORY: {topic["category"]}
VISUAL STYLE: {topic["style"]}

STRICT REQUIREMENTS:
- English only.
- Exactly 30 seconds.
- Vertical video, 9:16.
- Three scenes: 0-10s, 10-20s, 20-30s.
- Strong curiosity hook in the first sentence.
- Simple explanations for a general US audience.
- No invented scientific claims.
- Approximately 18-22 spoken words per scene.
- Give clear visual directions for every scene.
- End with a memorable scientific takeaway.

Return ONLY valid JSON in this structure:

{{
  "title": "Short engaging title",
  "topic": "{topic["topic"]}",
  "duration_seconds": 30,
  "language": "English",
  "scenes": [
    {{
      "time": "0-10s",
      "voiceover": "Spoken narration",
      "visual_prompt": "Detailed animation direction"
    }},
    {{
      "time": "10-20s",
      "voiceover": "Spoken narration",
      "visual_prompt": "Detailed animation direction"
    }},
    {{
      "time": "20-30s",
      "voiceover": "Spoken narration",
      "visual_prompt": "Detailed animation direction"
    }}
  ],
  "description": "SEO-friendly description",
  "hashtags": ["#Science", "#Engineering", "#SciSpark"],
  "tags": ["science", "engineering", "technology"]
}}
"""

    response = client.models.generate_content(
        model="gemini-2.5-flash",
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

    if not topics_data.get("topics"):
        raise ValueError("No topics found.")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    for topic in topics_data["topics"][:2]:
        print("Generating:", topic["topic"])

        script = generate_script(topic)

        output_file = OUTPUT_DIR / f"short_{topic['id']}.json"

        with open(output_file, "w", encoding="utf-8") as file:
            json.dump(script, file, indent=2, ensure_ascii=False)

        print("Saved:", output_file)

    print("Script generation completed.")


if __name__ == "__main__":
    main()
