"""
Dashboard for the Prompt Evaluation & Response Scoring Framework.

Run `python run_eval.py` first to generate results.json, then:

    streamlit run dashboard.py
"""

import json
import os

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Prompt Evaluation Dashboard", page_icon="📊", layout="wide")
st.title("📊 Prompt Evaluation & Response Scoring Dashboard")

RESULTS_FILE = "results.json"
METRIC_COLS = ["relevance", "clarity", "correctness", "conciseness"]

if not os.path.exists(RESULTS_FILE):
    st.error(f"No `{RESULTS_FILE}` found. Run `python run_eval.py` first.")
else:
    with open(RESULTS_FILE, "r", encoding="utf-8") as f:
        results = json.load(f)

    df = pd.DataFrame(results)

    st.subheader("Overall Average Scores Across All Prompts")
    avg_scores = df[METRIC_COLS].mean(numeric_only=True).round(2)
    st.bar_chart(avg_scores)

    overall_avg = df["average_score"].mean(skipna=True)
    st.metric("Overall Average Score (out of 5)", round(overall_avg, 2) if pd.notna(overall_avg) else "N/A")

    st.subheader("Per-Prompt Scores")
    st.dataframe(df[["id", "average_score"] + METRIC_COLS], use_container_width=True)

    st.subheader("Detailed Results")
    for _, row in df.iterrows():
        with st.expander(f"{row['id']} — average score: {row['average_score']}"):
            st.markdown(f"**Prompt:**\n\n{row['prompt']}")
            st.markdown(f"**Criteria:**\n\n{row['criteria']}")
            st.markdown(f"**Response:**\n\n{row['response']}")
            st.markdown(f"**Judge Feedback:** {row['feedback']}")
            score_summary = {m: row[m] for m in METRIC_COLS}
            st.json(score_summary)
