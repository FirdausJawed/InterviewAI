import random
import json
from services.llm_service import call_llm

with open("data/lld_concepts.json") as f:
    CONCEPT_DB = json.load(f)

TOPICS = list(CONCEPT_DB.keys())


def generate_question():
    topic = random.choice(TOPICS)
    # avoid repeating same topic twice
    if "last_topic" in globals() and len(TOPICS) > 1:
        while topic == globals()["last_topic"]:
            topic = random.choice(TOPICS)

    globals()["last_topic"] = topic
    
    topic_data = CONCEPT_DB[topic]

    base_question = topic_data["base_question"]
    concepts = topic_data["concepts"]

    prompt = f"""
    You are a senior backend interviewer at a top tech company.

    Base problem:
    {base_question}

    Transform this into a realistic interview scenario.

    Add:
    - scale (users, QPS, data size)
    - constraints (latency, availability, cost)
    - real-world context (payments, login, messaging, etc.)
    - 1 edge case

    Rules:
    - Do NOT change the core problem
    - Keep it under 3 lines
    - Make it feel like a real interview

    Return ONLY the question.
    """

    question = call_llm(prompt)

    return {
        "topic": topic,
        "question": question.strip(),
        "expected_concepts": concepts
    }