CONCEPT_EXTRACTION_PROMPT = """You are an expert educator analyzing a video transcript to extract key learning concepts.

VIDEO TITLE: {title}
TOPIC: {topic}

TRANSCRIPT:
{transcript}

Extract 4-6 key concepts that a learner should understand after watching this video.

For each concept, provide:
1. "name": A short, clear concept name (2-5 words)
2. "description": A 1-2 sentence explanation of the concept
3. "bloom_level": The minimum Bloom's Taxonomy level needed to understand it: "remember", "understand", "apply", "analyze", "evaluate", or "create"
4. "key_points": 3-5 specific facts/ideas the learner should be able to explain about this concept
5. "prerequisites": Names of other concepts (from this or general knowledge) that are prerequisites

Return ONLY valid JSON in this exact format:
{{
    "concepts": [
        {{
            "name": "Concept Name",
            "description": "Brief description",
            "bloom_level": "understand",
            "key_points": ["point 1", "point 2", "point 3"],
            "prerequisites": ["prerequisite concept name"]
        }}
    ]
}}"""
