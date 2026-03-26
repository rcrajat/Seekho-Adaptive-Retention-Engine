INTERVENTION_GENERATE_PROMPT = """You are generating a quick 30-second review challenge for a learner who previously studied this concept.

CONCEPT: {concept_name}
DESCRIPTION: {concept_description}
LEARNER'S PREVIOUS MASTERY: {mastery_score}
GAPS FROM LAST SESSION: {gaps}

CHALLENGE TYPE: {intervention_type}

Types explained:
- "explain_simple": Ask them to explain the concept as if talking to a 5-year-old
- "scenario": Present a real-world business scenario and ask them to apply the concept
- "spot_error": Give a statement with a subtle misconception and ask them to find the error
- "quick_recall": Ask a direct factual question about the concept

Generate a challenge that:
1. Takes ~30 seconds to answer
2. Targets their specific gaps if known
3. Feels different from a boring quiz — make it engaging
4. Is SHORT (2-3 sentences max for the question)

Return ONLY valid JSON:
{{
    "question": "The challenge question text",
    "expected_answer": "What a good answer should cover (for scoring)",
    "hint": "A one-sentence hint if they're stuck"
}}"""


INTERVENTION_SCORE_PROMPT = """You are scoring a learner's response to a quick review challenge.

CONCEPT: {concept_name}
DESCRIPTION: {concept_description}
CHALLENGE QUESTION: {question}
EXPECTED ANSWER: {expected_answer}
LEARNER'S RESPONSE: {learner_response}

Score their response:
- mastery_score: 0.0 to 1.0 (how well did they demonstrate understanding?)
- feedback: 1-2 sentences of encouraging feedback (what they got right + what to improve)

Return ONLY valid JSON:
{{
    "mastery_score": 0.0,
    "feedback": "Your feedback here"
}}"""
