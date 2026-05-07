import streamlit as st

# Core logic
from core.interview_flow import generate_question, generate_followup
from services.evaluator import evaluate_answer

# UI
from ui.sidebar import render_sidebar
from ui.components import render_chat, render_feedback

# DB
from db.database import init_db, get_user_attempts, save_attempt

# ---------------------------
# PAGE CONFIG
# ---------------------------
st.set_page_config(page_title="Interview Simulator AI", layout="wide")

# ---------------------------
# INIT DB
# ---------------------------
init_db()

# ---------------------------
# SIDEBAR LOGIN
# ---------------------------
user_id = render_sidebar()

# ---------------------------
# SINGLE MODE SELECTOR (FIXED)
# ---------------------------
mode = st.sidebar.radio(
    "Choose Mode",
    ["Interview", "Dashboard"],
    key="mode_selector"
)

# ---------------------------
# SESSION INIT
# ---------------------------
defaults = {
    "chat_history": [],
    "question_data": None,
    "feedback": None,
    "round": 1,
    "interview_done": False,
    "answer_input": "",
    "clear_answer_input": False,
    "attempt_saved": False
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# ===========================
# DASHBOARD
# ===========================
if mode == "Dashboard":
    st.title("📊 Your Interview Dashboard")

    if not user_id:
        st.warning("Please login to view dashboard")
        st.stop()

    attempts = get_user_attempts(user_id)

    if not attempts:
        st.info("No attempts yet. Go take an interview 🚀")
        st.stop()

    scores = [a["score"] for a in attempts]

    st.subheader("📈 Score History")
    st.line_chart(scores)

    st.subheader("📜 Attempts")
    for i, a in enumerate(attempts[::-1]):
        st.write(f"Attempt {len(attempts) - i}")
        st.write(f"Score: {a['score']} / 10")
        st.write("---")

    st.stop()

# ===========================
# INTERVIEW
# ===========================
st.title("🧠 Interview Simulator AI")

# ---------------------------
# INIT QUESTION
# ---------------------------
if st.session_state.question_data is None:
    q = generate_question()
    st.session_state.question_data = q
    st.session_state.chat_history = [
        {"role": "interviewer", "content": q["question"]}
    ]

# ---------------------------
# ROUND INFO
# ---------------------------
st.subheader(f"💬 Interview (Round {st.session_state.round}/3)")

# ---------------------------
# CHAT
# ---------------------------
render_chat(st.session_state.chat_history)

# ---------------------------
# END STATE
# ---------------------------
if st.session_state.interview_done:
    st.success("🎉 Interview completed!")
    render_feedback(st.session_state.feedback)
else:
    # ---------------------------
    # INPUT
    # ---------------------------
    if st.session_state.clear_answer_input:
        st.session_state.answer_input = ""
        st.session_state.clear_answer_input = False

    user_answer = st.text_area(
        "Your Answer",
        key="answer_input",
        placeholder="Answer like you're in a real interview..."
    )

# ---------------------------
# BUTTONS
# ---------------------------
col1, col2, col3 = st.columns(3)

# ===== SUBMIT =====
with col1:
    if st.button("Submit", disabled=st.session_state.interview_done):

        if not user_answer.strip():
            st.warning("Please enter an answer")
            st.stop()

        # Save answer
        st.session_state.chat_history.append({
            "role": "user",
            "content": user_answer
        })

        # ✅ FIXED evaluator usage
        feedback = evaluate_answer(
            st.session_state.question_data,
            user_answer
        )

        st.session_state.feedback = feedback

        # ✅ FIXED follow-up call (THIS WAS YOUR BUG)
        if st.session_state.round < 3:
            followup = generate_followup(
                st.session_state.question_data["question"],
                st.session_state.chat_history,
                user_answer,
                feedback.get("missing_concepts", [])
            )

            st.session_state.chat_history.append({
                "role": "interviewer",
                "content": followup
            })

            st.session_state.round += 1

        else:
            st.session_state.chat_history.append({
                "role": "interviewer",
                "content": "Thanks, let's wrap up."
            })

            st.session_state.interview_done = True

            if user_id and not st.session_state.attempt_saved:
                save_attempt(user_id, feedback["score"])
                st.session_state.attempt_saved = True

        # Clear input on next rerun before widget mounts
        st.session_state.clear_answer_input = True

        st.rerun()

# ===== NEXT QUESTION =====
with col2:
    if st.button("Next Question"):

        q = generate_question()

        st.session_state.question_data = q
        st.session_state.chat_history = [
            {"role": "interviewer", "content": q["question"]}
        ]

        st.session_state.round = 1
        st.session_state.feedback = None
        st.session_state.interview_done = False
        st.session_state.clear_answer_input = True
        st.session_state.attempt_saved = False

        st.rerun()

# ===== END INTERVIEW =====
with col3:
    if st.button("End Interview", disabled=st.session_state.interview_done):

        st.session_state.interview_done = True

        if st.session_state.feedback and user_id and not st.session_state.attempt_saved:
            save_attempt(user_id, st.session_state.feedback["score"])
            st.session_state.attempt_saved = True

        st.rerun()