from services.interviewer import generate_question, generate_followup
from services.evaluator import evaluate_answer
import streamlit as st


def init_session():
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    if "question_data" not in st.session_state:
        st.session_state.question_data = None

    if "interview_ended" not in st.session_state:
        st.session_state.interview_ended = False

    if "feedback" not in st.session_state:
        st.session_state.feedback = None

        
def start_new_interview():
    q = generate_question()
    return {
        "question_data": q,
        "chat_history": [{"role": "interviewer", "content": q["question"]}],
        "turn_count": 0,
        "interview_done": False,
        "feedback": None
    }


def process_answer(state, user_answer):
    state["chat_history"].append({"role": "user", "content": user_answer})

    if state["turn_count"] < 2:
        state["turn_count"] += 1

        followup = generate_followup(
            state["question_data"]["question"],
            state["chat_history"],
            user_answer,
            []
        )

        state["chat_history"].append({
            "role": "interviewer",
            "content": followup
        })

    else:
        state["turn_count"] += 1
        state["interview_done"] = True

        state["chat_history"].append({
            "role": "interviewer",
            "content": "Thanks, let's wrap up here."
        })

        full_answer = " ".join(
            [m["content"] for m in state["chat_history"] if m["role"] == "user"]
        )

        state["feedback"] = evaluate_answer(
            state["question_data"],
            full_answer
        )

    return state