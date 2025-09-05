from typing import Dict, Any, List

TEMPLATE = """Subject: Re: {subject}

Hi {name},

{empathy}

Thanks for reaching out about "{subject_line}". {context_line}

Here’s what you can try:
{bullets}

If this doesn’t solve it, please reply with:
- Any screenshots or exact error messages
- Your timezone and best contact window
- (Optional) {extra_ask}

Best regards,
Support Team
"""

def _first_name_from_email(email: str) -> str:
    try:
        return (email or "").split("@")[0].split(".")[0].title() or "there"
    except Exception:
        return "there"

def generate_reply(email: Dict[str, Any], sentiment: str, priority: str, extracted: Dict[str, Any], kb_snippets: List[str]) -> str:
    name = _first_name_from_email(email.get("sender",""))
    empathy = "I’m sorry for the trouble you’re facing" if sentiment == "Negative" else "Happy to help!"
    ctx = "Based on our knowledge base," if kb_snippets else "From our side,"
    bullets = []
    for snip in kb_snippets[:3]:
        lines = [l.strip('- ').strip() for l in snip.splitlines() if l.strip()]
        for ln in lines[:3]:
            if len(ln) > 6 and not ln.lower().startswith("q:"):
                bullets.append(f"- {ln}")
    if not bullets:
        bullets = ["- We’re looking into this and will update you soon."]

    extra_ask = "Invoice ID and last 4 digits of the card" if "billing" in (email.get("subject","") + email.get("body","")).lower() else "Your OS/browser details"

    return TEMPLATE.format(
        subject=email.get("subject",""),
        name=name,
        empathy=empathy,
        subject_line=email.get("subject",""),
        context_line=ctx,
        bullets="\n".join(bullets),
        extra_ask=extra_ask
    )