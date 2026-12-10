import os, time
import textwrap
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
    prompt = (
        "Triage this email based on its content and the action it requires. "
        "Choose high for urgent or time-sensitive messages, serious risks, or "
        "issues requiring immediate action. Choose medium for relevant messages "
        "that need attention or a response but are not urgent. Choose low for "
        "newsletters, promotions, routine automated notifications, and "
        "informational messages that need no action. Do not mark a message low "
        "just because it is automated; evaluate its actual urgency and impact. "
        "Use high or medium whenever the content meets those definitions.\n"
        f"From: {mail['from']}\nSubject: {mail['subject']}\n\n{mail['body']}"
    )
    r = client.models.generate_content(
        model=MODEL, contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json", response_schema=Triage))
    return r.parsed

results = []
for m in fetch_unread():
    results.append((m, triage(m)))
    time.sleep(5)   # stay under free-tier per-minute limits

def print_summary_table(results):
    columns = (
        ("Priority", 8),
        ("From", 20),
        ("Subject", 24),
        ("Summary", 36),
        ("Reply?", 9),
    )
    border = "+" + "+".join("-" * (width + 2) for _, width in columns) + "+"

    def print_row(values):
        wrapped = [
            textwrap.wrap(str(value or "-"), width=width) or ["-"]
            for value, (_, width) in zip(values, columns)
        ]
        for line_index in range(max(len(cell) for cell in wrapped)):
            cells = [
                (cell[line_index] if line_index < len(cell) else "").ljust(width)
                for cell, (_, width) in zip(wrapped, columns)
            ]
            print("| " + " | ".join(cells) + " |")

    if not results:
        print("\nNo unread emails found.")
        return

    print("\nEMAIL TRIAGE SUMMARY")
    print(border)
    print_row([name for name, _ in columns])
    print(border)
    priority_order = {"high": 0, "medium": 1, "low": 2}
    for mail, triage_result in sorted(
        results, key=lambda result: priority_order[result[1].priority]
    ):
        print_row([
            triage_result.priority.upper(),
            mail["from"] or "(Unknown sender)",
            mail["subject"] or "(No subject)",
            triage_result.summary,
            "Yes" if triage_result.needs_reply else "No",
        ])
    print(border)


print_summary_table(results)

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