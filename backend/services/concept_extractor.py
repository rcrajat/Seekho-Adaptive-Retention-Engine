import json
import anthropic
from prompts.concept_extraction import CONCEPT_EXTRACTION_PROMPT


client = anthropic.Anthropic()


def extract_concepts(title: str, topic: str, transcript: str) -> dict:
    prompt = CONCEPT_EXTRACTION_PROMPT.format(
        title=title,
        topic=topic,
        transcript=transcript[:8000],  # Limit transcript length for API
    )

    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=2000,
        messages=[{"role": "user", "content": prompt}],
    )

    response_text = message.content[0].text

    # Extract JSON from response
    try:
        # Try direct parse first
        result = json.loads(response_text)
    except json.JSONDecodeError:
        # Try to find JSON block in response
        start = response_text.find("{")
        end = response_text.rfind("}") + 1
        if start != -1 and end > start:
            result = json.loads(response_text[start:end])
        else:
            raise ValueError(f"Could not parse concept extraction response: {response_text[:200]}")

    return result
