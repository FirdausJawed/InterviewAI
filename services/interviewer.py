import random
import json
from services.llm_service import call_llm

with open("data/lld_concepts.json") as f:
    CONCEPT_DB = json.load(f)

TOPICS = list(CONCEPT_DB.keys())


def generate_question():
    topic = random.choice(TOPICS)
    topic_data = CONCEPT_DB[topic]

    base_question = topic_data["base_question"]
    concepts = topic_data["concepts"]

    prompt = f"""
    You are a senior backend interviewer.

    Base problem:
    {base_question}

    Turn it into a realistic interview scenario by adding:
    - scale
    - constraints
    - 1 edge case

    Keep it concise (2–3 lines).
    Return ONLY the question.
    """

    question = call_llm(prompt)

    return {
        "topic": topic,
        "question": question.strip(),
        "expected_concepts": concepts
    }


# 🔥 NEW: Follow-up generator
def generate_followup(question, chat_history, user_answer):
    history_text = "\n".join(
        [f"{m['role']}: {m['content']}" for m in chat_history]
    )

    prompt = f"""
    You are a senior backend interviewer.

    Interview so far:
    {history_text}

    Candidate's latest answer:
    {user_answer}

    Ask ONE follow-up question:
    - Go deeper technically
    - Challenge assumptions
    - Ask edge cases

    Keep it short and sharp.
    Return only the question.
    """

    return call_llm(prompt)