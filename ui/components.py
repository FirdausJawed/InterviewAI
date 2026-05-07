# ui/components.py

import streamlit as st


def render_chat(chat_history):
    st.subheader("💬 Interview")

    for msg in chat_history:
        if msg["role"] == "interviewer":
            st.markdown(f"**👨‍💻 Interviewer:** {msg['content']}")
        else:
            st.markdown(f"**🧑 You:** {msg['content']}")


def render_feedback(feedback):
    if not feedback:
        return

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