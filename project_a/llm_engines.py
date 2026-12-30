import os, json
from dotenv import load_dotenv
from google import genai
from pydantic import BaseModel
from typing import Optional

load_dotenv()

class ParsedTaxProfile(BaseModel):
    gross_salary: Optional[float] = None
    sec_80c: float = 0.0
    rent_paid: float = 0.0
    age: int = 30
    needs_clarification: bool = False
    clarifying_question: Optional[str] = None

def parse_plain_language(text: str):
    key = os.getenv("GEMINI_API_KEY", "")
    if not key or "YAHAN" in key:
        return {"needs_clarification": True, "clarifying_question": "Set GEMINI_API_KEY in .env"}
    client = genai.Client(api_key=key)
    resp = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=f'Extract Indian salary tax details from: "{text}". If salary is missing/ambiguous, set needs_clarification=True.',
        config={"response_mime_type": "application/json", "response_schema": ParsedTaxProfile}
    )
    return json.loads(resp.text)
