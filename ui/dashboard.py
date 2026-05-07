import streamlit as st
import pandas as pd
from db.attempts import get_user_attempts


def render_dashboard(user_id):
    st.subheader("📊 Your Dashboard")

    attempts = get_user_attempts(user_id)

    if not attempts:
        st.info("No attempts yet.")
        return

    df = pd.DataFrame(attempts, columns=["topic", "score", "date"])
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values(by="date")

    # ---------------------------
    # SCORE TREND
    # ---------------------------
    st.markdown("### 📈 Score Trend")
    st.line_chart(df.set_index("date")["score"])

    # ---------------------------
    # BEST SCORE
    # ---------------------------
    best = df.loc[df["score"].idxmax()]
    st.success(f"🏆 Best: {best['score']}/10 in {best['topic']}")

    # ---------------------------
    # RECENT ATTEMPTS
    # ---------------------------
    st.markdown("### 📝 Recent Attempts")

    for _, row in df[::-1].head(5).iterrows():
        st.write(f"**{row['topic']}** — {row['score']}/10")
        st.caption(row["date"].strftime("%Y-%m-%d %H:%M"))