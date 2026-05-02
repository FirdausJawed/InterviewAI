import json
import numpy as np
from services.llm_service import call_llm, get_embedding


# -------------------------------
# COSINE SIMILARITY
# -------------------------------

def cosine_similarity(a, b):
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))


# -------------------------------
# EMBEDDING CACHE (IMPORTANT)
# -------------------------------

concept_embedding_cache = {}


def get_concept_embedding(concept):
    if concept not in concept_embedding_cache:
        concept_embedding_cache[concept] = get_embedding(concept)
    return concept_embedding_cache[concept]


# -------------------------------
# SEMANTIC MATCHING (UPGRADE)
# -------------------------------

def match_concepts_semantic(answer, expected_concepts, threshold=0.75):
    answer_embedding = get_embedding(answer)

    matched = []
    missing = []

    for concept in expected_concepts:
        concept_embedding = get_concept_embedding(concept)

        similarity = cosine_similarity(answer_embedding, concept_embedding)

        if similarity >= threshold:
            matched.append(concept)
        else:
            missing.append(concept)

    return matched, missing


# -------------------------------
# MAIN EVALUATION
# -------------------------------

def evaluate_answer(question_data, answer):
    question = question_data["question"]
    expected_concepts = question_data["expected_concepts"]

    # 🔥 NEW: semantic matching
    matched, missing = match_concepts_semantic(answer, expected_concepts)

    # deterministic score (0–4)
    if len(expected_concepts) > 0:
        coverage_score = int((len(matched) / len(expected_concepts)) * 4)
    else:
        coverage_score = 0

    prompt = f"""
    You are a strict but fair senior backend interviewer.

    Evaluate the answer.

    Question:
    {question}

    Answer:
    {answer}

    Already detected:
    - Covered concepts: {matched}
    - Missing concepts: {missing}

    Now evaluate:

    1. Depth (0-3)
    2. Clarity (0-3)

    Return STRICT JSON:

    {{
      "depth_score": <0-3>,
      "clarity_score": <0-3>,
      "strengths": "...",
      "weaknesses": "...",
      "improved_answer": "..."
    }}
    """

    llm_response = call_llm(prompt)

    try:
        parsed = json.loads(llm_response)
    except:
        return {
            "error": "LLM parsing failed",
            "raw": llm_response
        }

    total_score = coverage_score + parsed["depth_score"] + parsed["clarity_score"]

    return {
        "score": total_score,
        "coverage_score": coverage_score,
        "matched_concepts": matched,
        "missing_concepts": missing,
        "strengths": parsed["strengths"],
        "weaknesses": parsed["weaknesses"],
        "improved_answer": parsed["improved_answer"]
    }