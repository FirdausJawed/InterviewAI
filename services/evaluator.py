import json
import numpy as np
import re
from services.llm_service import call_llm, get_embeddings


# -------------------------------
# UTILS
# -------------------------------

def cosine_similarity(a, b):
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))


def split_into_sentences(text):
    sentences = re.split(r'[.?!]\s+', text)
    return [s.strip() for s in sentences if s.strip()]


# -------------------------------
# CONCEPT SCORING (NEW)
# -------------------------------

def score_concepts(answer, expected_concepts):
    sentences = split_into_sentences(answer)

    if not sentences:
        return 0, [], expected_concepts

    sentence_embeddings = get_embeddings(sentences)
    concept_embeddings = get_embeddings(expected_concepts)

    concept_scores = []

    matched = []
    missing = []

    for i, concept_emb in enumerate(concept_embeddings):
        sims = [
            cosine_similarity(sent_emb, concept_emb)
            for sent_emb in sentence_embeddings
        ]

        max_sim = max(sims) if sims else 0
        concept_scores.append(max_sim)

        if max_sim > 0.65:
            matched.append(expected_concepts[i])
        else:
            missing.append(expected_concepts[i])

    # 🔥 continuous scoring instead of binary
    avg_score = np.mean(concept_scores) if concept_scores else 0

    # scale to 0–5
    coverage_score = round(avg_score * 5, 2)

    return coverage_score, matched, missing


# -------------------------------
# MAIN EVALUATION
# -------------------------------

def evaluate_answer(question_data, answer):
    question = question_data["question"]
    expected_concepts = question_data["expected_concepts"]

    # 🔥 NEW: better coverage scoring
    coverage_score, matched, missing = score_concepts(
        answer,
        expected_concepts
    )

    prompt = f"""
    You are a strict senior backend interviewer.

    Evaluate ONLY:
    1. Depth of explanation (0–3)
    2. Clarity & structure (0–2)

    Question:
    {question}

    Answer:
    {answer}

    Return STRICT JSON:

    {{
      "depth_score": <0-3>,
      "clarity_score": <0-2>,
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

    # safety clamp
    depth = min(max(parsed["depth_score"], 0), 3)
    clarity = min(max(parsed["clarity_score"], 0), 2)

    total_score = round(coverage_score + depth + clarity, 2)

    return {
        "score": total_score,
        "coverage_score": coverage_score,
        "matched_concepts": matched,
        "missing_concepts": missing,
        "strengths": parsed["strengths"],
        "weaknesses": parsed["weaknesses"],
        "improved_answer": parsed["improved_answer"]
    }