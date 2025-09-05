import re
from datetime import datetime
from typing import Dict, Any

PRIORITY_KEYWORDS_URGENT = [
    "urgent","immediately","asap","critical","cannot access","blocked",
    "down","outage","failed","doesn't work","unable to login","login issue",
    "error","billing error","payment failed","refund"
]

SENTIMENT_POS = {"thanks","thank you","great","love","awesome","appreciate","good","happy"}
SENTIMENT_NEG = {"angry","frustrated","bad","terrible","upset","annoyed","hate","issue","problem","can't","cannot","failed","error","bug"}

FILTER_TERMS = ["support","query","request","help"]

PHONE_REGEX = r'(\+?\d[\d\s\-]{7,}\d)'
EMAIL_REGEX = r'[\w\.-]+@[\w\.-]+'

def contains_filter_term(text: str) -> bool:
    text = (text or "").lower()
    return any(term in text for term in FILTER_TERMS)

def parse_datetime(dt: str):
    try:
        return datetime.fromisoformat(dt.replace("Z","").strip())
    except Exception:
        return None

def priority(email_subject: str, email_body: str) -> str:
    text = f"{email_subject} {email_body}".lower()
    for kw in PRIORITY_KEYWORDS_URGENT:
        if kw in text:
            return "Urgent"
    return "Not urgent"

def sentiment(email_body: str) -> str:
    text = (email_body or "").lower()
    pos = sum(1 for w in SENTIMENT_POS if w in text)
    neg = sum(1 for w in SENTIMENT_NEG if w in text)
    if neg > pos and neg > 0:
        return "Negative"
    if pos > neg and pos > 0:
        return "Positive"
    return "Neutral"

def extract_info(email_body: str) -> Dict[str, Any]:
    phones = re.findall(PHONE_REGEX, email_body or "")
    emails = re.findall(EMAIL_REGEX, email_body or "")
    reqs = []
    for sent in re.split(r'(?<=[\.\?\!])\s+', email_body or ""):
        s = sent.strip()
        if not s:
            continue
        low = s.lower()
        if any(v in low for v in ["need","want","cannot","can't","require","help with","issue with","error","failed"]):
            reqs.append(s)
    return {
        "phones": list(dict.fromkeys(phones)),
        "emails": list(dict.fromkeys(emails)),
        "requirements": reqs[:5]
    }

def score_for_queue(priority_label: str, sentiment_label: str, received_at):
    base = 0
    if priority_label == "Urgent":
        base += 100
    if sentiment_label == "Negative":
        base += 20
    try:
        age_hours = (datetime.now() - received_at).total_seconds() / 3600.0
        base += min(10, age_hours / 2)
    except Exception:
        pass
    return base