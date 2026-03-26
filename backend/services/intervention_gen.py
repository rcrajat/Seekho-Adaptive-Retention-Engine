"""Generate and score micro-challenge interventions using Claude."""

import json
import anthropic
from prompts.intervention import INTERVENTION_GENERATE_PROMPT, INTERVENTION_SCORE_PROMPT

client = anthropic.Anthropic()


def generate_intervention(
    concept_name: str,
    concept_description: str,
    mastery_score: float,
    gaps: list[str],
    intervention_type: str,
) -> dict:
    """Generate a 30-second micro-challenge for a concept review."""
    prompt = INTERVENTION_GENERATE_PROMPT.format(
        concept_name=concept_name,
        concept_description=concept_description,
        mastery_score=mastery_score,
        gaps=json.dumps(gaps) if gaps else "None identified",
        intervention_type=intervention_type,
    )

    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=300,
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
                "question": f"Can you explain {concept_name} in your own words?",
                "expected_answer": concept_description,
                "hint": "Think about the key components and how they relate.",
            }

    return result


def score_intervention_response(
    concept_name: str,
    concept_description: str,
    question: str,
    expected_answer: str,
    learner_response: str,
) -> dict:
    """Score a learner's response to a micro-challenge."""
    prompt = INTERVENTION_SCORE_PROMPT.format(
        concept_name=concept_name,
        concept_description=concept_description,
        question=question,
        expected_answer=expected_answer,
        learner_response=learner_response,
    )

    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=200,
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
                "mastery_score": 0.5,
                "feedback": "Thanks for reviewing! Keep practicing to strengthen your understanding.",
            }

    return result
