import os
from google import genai
from google.genai import types
from pydantic import BaseModel
from mail import send_mail
from dotenv import load_dotenv

load_dotenv()

MODEL = "gemini-2.5-flash"   # pick a Flash model from AI Studio
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

CONTACTS = {"Poojitha Reddy": "duggireddypoojitha@gmail.com", "manager": "boss@example.com"}

class Draft(BaseModel):
    recipient_name: str
    subject: str
    body: str

prompt = input("What mail should I send? ")
resp = client.models.generate_content(
    model=MODEL,
    contents=f"Write a short professional email for this request: {prompt}",
    config=types.GenerateContentConfig(
        response_mime_type="application/json", response_schema=Draft),
)
d = resp.parsed
recipient_name = d.recipient_name.strip()
to = CONTACTS.get(recipient_name)
if not to:
    to = input(
        f"No contact for {recipient_name}. Email: "
    ).strip()
#to = CONTACTS.get(d.recipient_name.strip()) or input(f"No contact for {d.recipient_name}. Email: ")
print(f"\nTO: {to}\nSUBJECT: {d.subject}\n\n{d.body}\n")
if input("Send? (y/n) ").lower() == "y":
    send_mail(to, d.subject, d.body)