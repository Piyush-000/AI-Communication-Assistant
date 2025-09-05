import json
import pandas as pd
from pathlib import Path
from utils import contains_filter_term, sentiment, priority, extract_info, parse_datetime, score_for_queue
from rag import SimpleRAG
from llm import generate_reply
from db import init_db, upsert_email, get_conn
from datetime import datetime

def load_kb_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")

def process_csv(csv_path: Path, kb_path: Path):
    # initialize DB
    init_db()
    conn = get_conn()
    cursor = conn.cursor()

    # clear existing records before ingestion
    cursor.execute("DELETE FROM emails")
    conn.commit()

    # load knowledge base + RAG
    kb_text = load_kb_text(kb_path)
    rag = SimpleRAG(kb_text)

    # read CSV
    df = pd.read_csv(csv_path)
    for _, row in df.iterrows():
        if not (contains_filter_term(str(row.get("subject",""))) or contains_filter_term(str(row.get("body","")))):
            continue

        body = str(row.get("body",""))
        subj = str(row.get("subject",""))

        s = sentiment(body)
        p = priority(subj, body)
        dt = parse_datetime(str(row.get("sent_date",""))) or datetime.now()
        extr = extract_info(body)
        queue_score = score_for_queue(p, s, dt)

        snippets = rag.retrieve(subj + " " + body, k=2)
        reply = generate_reply({
            "sender": row.get("sender",""),
            "subject": subj,
            "body": body
        }, s, p, extr, snippets)

        rec = {
            "sender": row.get("sender",""),
            "subject": subj,
            "body": body,
            "sent_date": str(dt),
            "sentiment": s,
            "priority": p,
            "queue_score": queue_score,
            "extracted_json": json.dumps(extr),
            "reply_draft": reply,
            "status": "pending"
        }
        upsert_email(rec)

if __name__ == "__main__":
    csv = Path("Sample_Support_Emails_Dataset.csv")
    kb = Path("knowledge_base.md")
    process_csv(csv, kb)
