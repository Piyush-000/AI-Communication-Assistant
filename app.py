import json
from pathlib import Path
import pandas as pd
import streamlit as st
from db import init_db, get_conn
from utils import contains_filter_term

st.set_page_config(page_title="AI-Powered Communication Assistant", layout="wide")
st.title("📬 AI-Powered Communication Assistant")
st.caption("Filters support emails, extracts key info, prioritizes, and drafts empathetic replies.")

# ===========================
# Initialize DB
# ===========================
init_db()

# ===========================
# Sidebar: Ingest + Clear DB
# ===========================
st.sidebar.header("📥 Ingest Emails")
csv_file = st.sidebar.file_uploader("Upload CSV (sender, subject, body, sent_date)", type=["csv"])

if st.sidebar.button("Ingest Uploaded CSV"):
    if csv_file:
        df = pd.read_csv(csv_file)
        tmp_csv = Path("Sample_Support_Emails_Dataset.csv")
        df.to_csv(tmp_csv, index=False)
        import subprocess, sys
        subprocess.run([sys.executable, "ingest.py"], check=True)
        st.sidebar.success("Ingested CSV and generated drafts!")
    else:
        st.sidebar.warning("Please upload a CSV first.")

# NEW: Popup-style Clear Database
st.sidebar.subheader("🗑️ Database Management")

if st.sidebar.button("Clear Database"):
    st.session_state["show_clear_popup"] = True  # trigger popup

if st.session_state.get("show_clear_popup", False):
    with st.sidebar.expander("⚠️ Confirm Clear Database", expanded=True):
        st.warning("This will permanently delete all emails. Are you sure?")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("✅ Yes, Clear", key="yes_clear"):
                conn = get_conn()
                with conn:
                    conn.execute("DELETE FROM emails")
                st.sidebar.success("✅ Database cleared! All emails removed.")
                st.session_state["show_clear_popup"] = False
                st.rerun()
        with col2:
            if st.button("❌ Cancel", key="cancel_clear"):
                st.session_state["show_clear_popup"] = False
                st.sidebar.info("Cancelled. Database not cleared.")

# ===========================
# Sidebar: Filters
# ===========================
st.sidebar.header("🔎 Filters")
status_filter = st.sidebar.multiselect("Status", ["pending", "resolved", "sent"], default=["pending", "resolved", "sent"])
priority_filter = st.sidebar.multiselect("Priority", ["Urgent", "Not urgent"], default=["Urgent", "Not urgent"])
sentiment_filter = st.sidebar.multiselect("Sentiment", ["Negative", "Neutral", "Positive"], default=["Negative", "Neutral", "Positive"])
search_text = st.sidebar.text_input("Search in subject/body")

# ===========================
# Load Data
# ===========================
conn = get_conn()
query = """
SELECT id, sender, subject, body, sent_date, sentiment, priority, queue_score, extracted_json, reply_draft, status
FROM emails
"""
df = pd.read_sql_query(query, conn)

mask = df["status"].isin(status_filter) & df["priority"].isin(priority_filter) & df["sentiment"].isin(sentiment_filter)
if search_text:
    low = search_text.lower()
    mask &= df["subject"].str.lower().str.contains(low) | df["body"].str.lower().str.contains(low)
df = df[mask]

# ===========================
# Metrics
# ===========================
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Emails", len(df))
col2.metric("Urgent", int((df["priority"] == "Urgent").sum()))
col3.metric("Negative Sentiment", int((df["sentiment"] == "Negative").sum()))
col4.metric("Pending", int((df["status"] == "pending").sum()))

# ===========================
# Charts
# ===========================
import plotly.express as px
if not df.empty:
    bar1 = px.bar(
        df.groupby("sentiment").size().reset_index(name="count"),
        x="sentiment", y="count", title="Sentiment Distribution"
    )
    st.plotly_chart(bar1, use_container_width=True)

    bar2 = px.bar(
        df.groupby("priority").size().reset_index(name="count"),
        x="priority", y="count", title="Priority Distribution"
    )
    st.plotly_chart(bar2, use_container_width=True)

# ===========================
# Priority Queue
# ===========================
st.subheader("📂 Priority Queue")
df_queue = df.sort_values(by=["queue_score"], ascending=False).reset_index(drop=True)
st.dataframe(df_queue[["id", "sender", "subject", "sentiment", "priority", "status", "queue_score"]])

# ===========================
# Email Detail + Draft
# ===========================
st.subheader("✉️ Email Detail & Draft")
if not df_queue.empty:
    selected_id = st.selectbox("Select Email ID", df_queue["id"].tolist())
    row = df_queue[df_queue["id"] == selected_id].iloc[0]

    st.markdown(f"**From:** {row['sender']}  \n**Subject:** {row['subject']}  \n**Received:** {row['sent_date']}")
    st.write("---")
    st.markdown("**Body:**")
    st.write(row["body"])

    extr = json.loads(row["extracted_json"] or "{}")
    with st.expander("🔎 Extracted Info"):
        st.json(extr)

    st.markdown("**Draft Reply (editable):**")
    new_reply = st.text_area("Reply", value=row["reply_draft"], height=260)

    colA, colB, colC = st.columns(3)
    with colA:
        if st.button("Save Draft"):
            with conn:
                conn.execute("UPDATE emails SET reply_draft=? WHERE id=?", (new_reply, int(row["id"])))
            st.success("Draft saved.")
    with colB:
        if st.button("Mark as Sent"):
            with conn:
                conn.execute("UPDATE emails SET status='sent' WHERE id=?", (int(row["id"]),))
            st.success("Marked as sent.")
    with colC:
        if st.button("Mark as Resolved"):
            with conn:
                conn.execute("UPDATE emails SET status='resolved' WHERE id=?", (int(row["id"]),))
            st.success("Marked as resolved.")
else:
    st.info("No emails available. Ingest a CSV to get started.")
