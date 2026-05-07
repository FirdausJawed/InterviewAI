# core/scoring.py

from services.evaluator import evaluate_answer


def run_evaluation(question_data, chat_history):
    """
    Combines all user answers and evaluates them
    """

    full_answer = " ".join(
        [m["content"] for m in chat_history if m["role"] == "user"]
    )

    feedback = evaluate_answer(question_data, full_answer)

    return feedback