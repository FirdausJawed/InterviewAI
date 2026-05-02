import streamlit as st
from services.interviewer import generate_question
from services.evaluator import evaluate_answer

st.set_page_config(page_title="Interview Simulator AI", layout="wide")

st.title("Interview Simulator AI")

# -------------------------------
# SESSION STATE INIT
# -------------------------------

if "question_data" not in st.session_state:
    st.session_state.question_data = generate_question()

if "feedback" not in st.session_state:
    st.session_state.feedback = None

if "reset_answer" not in st.session_state:
    st.session_state.reset_answer = False


# -------------------------------
# HANDLE RESET BEFORE UI RENDER
# -------------------------------

if st.session_state.reset_answer:
    st.session_state.answer_box = ""   # ✅ safe now (before widget)
    st.session_state.reset_answer = False


# -------------------------------
# DISPLAY QUESTION
# -------------------------------

q_data = st.session_state.question_data

st.subheader("Question")
st.write(q_data["question"])


# -------------------------------
# ANSWER INPUT
# -------------------------------

st.text_area(
    "Your Answer:",
    height=200,
    key="answer_box",
    placeholder="Start typing your design approach..."
)


# -------------------------------
# SUBMIT ANSWER
# -------------------------------

if st.button("Submit Answer"):
    user_answer = st.session_state.get("answer_box", "")

    if user_answer.strip():
        feedback = evaluate_answer(q_data, user_answer)
        st.session_state.feedback = feedback


# -------------------------------
# SHOW FEEDBACK
# -------------------------------

if st.session_state.feedback:
    feedback = st.session_state.feedback

    if "error" in feedback:
        st.error("Something went wrong with evaluation")
        st.write(feedback["raw"])
    else:
        st.subheader("📊 Feedback")

        st.metric("Score", f"{feedback['score']} / 10")

        st.write("### 🧠 Concept Coverage")
        st.write(f"Covered: {feedback['matched_concepts']}")
        st.write(f"Missing: {feedback['missing_concepts']}")

        st.write("### ✅ Strengths")
        st.write(feedback["strengths"])

        st.write("### ❌ Weaknesses")
        st.write(feedback["weaknesses"])

        st.write("### 💡 Improved Answer")
        st.write(feedback["improved_answer"])


# -------------------------------
# NEXT QUESTION (FIXED FLOW)
# -------------------------------

if st.button("Next Question"):
    st.session_state.question_data = generate_question()
    st.session_state.feedback = None
    st.session_state.reset_answer = True   # 🔥 trigger reset safely
    st.rerun()