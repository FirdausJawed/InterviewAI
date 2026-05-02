import streamlit as st
from services.interviewer import generate_question, generate_followup
from services.evaluator import evaluate_answer

st.set_page_config(page_title="Interview Simulator AI", layout="wide")

st.title("🧠 Interview Simulator AI")

# -------------------------------
# SESSION STATE INIT
# -------------------------------

if "question_data" not in st.session_state:
    q = generate_question()
    st.session_state.question_data = q
    st.session_state.chat_history = [
        {"role": "interviewer", "content": q["question"]}
    ]

if "feedback" not in st.session_state:
    st.session_state.feedback = None

if "reset_answer" not in st.session_state:
    st.session_state.reset_answer = False


# -------------------------------
# HANDLE RESET (BEFORE UI)
# -------------------------------

if st.session_state.reset_answer:
    st.session_state.answer_box = ""
    st.session_state.reset_answer = False


# -------------------------------
# CHAT UI
# -------------------------------

st.subheader("💬 Interview")

for msg in st.session_state.chat_history:
    if msg["role"] == "interviewer":
        st.markdown(f"**👨‍💻 Interviewer:** {msg['content']}")
    else:
        st.markdown(f"**🧑 You:** {msg['content']}")


# -------------------------------
# ANSWER INPUT
# -------------------------------

st.text_area(
    "Your Answer:",
    height=200,
    key="answer_box",
    placeholder="Answer like you're in a real interview..."
)


# -------------------------------
# SUBMIT ANSWER (MULTI-TURN)
# -------------------------------

if st.button("Submit Answer"):
    user_answer = st.session_state.get("answer_box", "")

    if user_answer.strip():
        # store user answer
        st.session_state.chat_history.append({
            "role": "user",
            "content": user_answer
        })

        # generate follow-up
        followup = generate_followup(
            st.session_state.question_data["question"],
            st.session_state.chat_history,
            user_answer
        )

        # store follow-up
        st.session_state.chat_history.append({
            "role": "interviewer",
            "content": followup
        })

        st.session_state.reset_answer = True
        st.rerun()


# -------------------------------
# END INTERVIEW → EVALUATE
# -------------------------------

if st.button("End Interview"):
    full_answer = " ".join(
        [m["content"] for m in st.session_state.chat_history if m["role"] == "user"]
    )

    feedback = evaluate_answer(
        st.session_state.question_data,
        full_answer
    )

    st.session_state.feedback = feedback


# -------------------------------
# SHOW FEEDBACK
# -------------------------------

if st.session_state.feedback:
    feedback = st.session_state.feedback

    if "error" in feedback:
        st.error("Evaluation failed")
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
# NEXT QUESTION (FULL RESET)
# -------------------------------

if st.button("Next Question"):
    q = generate_question()

    st.session_state.question_data = q
    st.session_state.chat_history = [
        {"role": "interviewer", "content": q["question"]}
    ]

    st.session_state.feedback = None
    st.session_state.reset_answer = True
    st.rerun()