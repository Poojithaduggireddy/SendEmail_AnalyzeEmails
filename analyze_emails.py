import os, time
from typing import Literal
from google import genai
from google.genai import types
from pydantic import BaseModel
from mail import fetch_unread, send_mail

MODEL = "gemini-2.5-flash"
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

class Triage(BaseModel):
    priority: Literal["high", "medium", "low"]
    summary: str
    needs_reply: bool
    draft_reply: str   # empty if no reply needed

def triage(mail):
    prompt = (f"Triage this email. Mark newsletters, promotions and automated "
              f"alerts as low.\nFrom: {mail['from']}\nSubject: {mail['subject']}\n\n{mail['body']}")
    r = client.models.generate_content(
        model=MODEL, contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json", response_schema=Triage))
    return r.parsed

results = []
for m in fetch_unread():
    results.append((m, triage(m)))
    time.sleep(5)   # stay under free-tier per-minute limits

order = {"high": 0, "medium": 1, "low": 2}
for m, t in sorted(results, key=lambda x: order[x[1].priority]):
    print(f"[{t.priority.upper()}] {m['subject']}\n  {t.summary}")

for m, t in results:
    if t.needs_reply and t.draft_reply:
        print(f"\n--- Reply to: {m['subject']} ---\n{t.draft_reply}")
        choice = input("Send? (y = send, e = edit, n = skip) ").lower()
        if choice == "e":
            t.draft_reply = input("Type your version: ")
            choice = "y"
        if choice == "y":
            send_mail(m["from"], "Re: " + (m["subject"] or ""), t.draft_reply,
                      in_reply_to=m["message_id"])