import json
import anthropic
from prompts.feynman_dialogue import (
    FEYNMAN_START_PROMPT,
    FEYNMAN_NEXT_CONCEPT_PROMPT,
    FEYNMAN_FOLLOWUP_PROMPT,
    FEYNMAN_SUMMARY_PROMPT,
)

client = anthropic.Anthropic()


def generate_start_message(concept_name: str, concept_description: str, key_points: list[str]) -> str:
    prompt = FEYNMAN_START_PROMPT.format(
        concept_name=concept_name,
        concept_description=concept_description,
        key_points=json.dumps(key_points),
    )

    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=300,
        messages=[{"role": "user", "content": prompt}],
    )

    return message.content[0].text


def generate_next_concept_message(concept_name: str, concept_description: str, key_points: list[str]) -> str:
    """Generate a transition message for subsequent concepts (no re-introduction)."""
    prompt = FEYNMAN_NEXT_CONCEPT_PROMPT.format(
        concept_name=concept_name,
        concept_description=concept_description,
        key_points=json.dumps(key_points),
    )

    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=200,
        messages=[{"role": "user", "content": prompt}],
    )

    return message.content[0].text


def generate_followup(
    concept_name: str,
    concept_description: str,
    key_points: list[str],
    conversation_history: str,
    learner_message: str,
    transcript_context: str = "",
) -> dict:
    prompt = FEYNMAN_FOLLOWUP_PROMPT.format(
        concept_name=concept_name,
        concept_description=concept_description,
        key_points=json.dumps(key_points),
        transcript_context=transcript_context or "(No transcript excerpts available)",
        conversation_history=conversation_history,
        learner_message=learner_message,
    )

    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1000,
        messages=[{"role": "user", "content": prompt}],
    )

    response_text = message.content[0].text

    try:
        result = json.loads(response_text)
    except json.JSONDecodeError:
        start = response_text.find("{")
        end = response_text.rfind("}") + 1
        if start != -1 and end > start:
            result = json.loads(response_text[start:end])
        else:
            # Fallback response
            result = {
                "analysis": {
                    "mastery_score": 0.3,
                    "bloom_level": "remember",
                    "gaps": ["Could not analyze response"],
                    "misconceptions": [],
                    "points_covered": [],
                },
                "response": "That's interesting! Could you tell me more about that? I'm not sure I fully understood.",
                "guidance_given": False,
                "should_move_on": False,
            }

    return result


def generate_session_summary(
    video_title: str,
    concepts: list[str],
    concept_scores: dict,
    conversation: str,
) -> dict:
    prompt = FEYNMAN_SUMMARY_PROMPT.format(
        video_title=video_title,
        concepts=json.dumps(concepts),
        concept_scores=json.dumps(concept_scores, indent=2),
        conversation=conversation,
    )

    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=500,
        messages=[{"role": "user", "content": prompt}],
    )

    response_text = message.content[0].text

    try:
        result = json.loads(response_text)
    except json.JSONDecodeError:
        start = response_text.find("{")
        end = response_text.rfind("}") + 1
        if start != -1 and end > start:
            result = json.loads(response_text[start:end])
        else:
            result = {
                "summary": "Session completed. Keep practicing!",
                "overall_mastery": 0.5,
                "strongest_concept": concepts[0] if concepts else "N/A",
                "weakest_concept": concepts[-1] if concepts else "N/A",
                "recommendation": "Review the concepts and try explaining them again.",
            }

    return result
