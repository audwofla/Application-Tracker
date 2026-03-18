import json
import anthropic
from models import JobExtraction
from config import ANTHROPIC_API_KEY

client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

SYSTEM = """\
You are an expert at parsing job listings. Extract structured data and return ONLY valid JSON \
(no markdown fences, no explanation) with these fields:

{
  "job_title": "string",
  "company_name": "string",
  "location_city": "string or null",
  "location_type": "remote|hybrid|onsite or null",
  "salary_min": "integer or null",
  "salary_max": "integer or null",
  "salary_currency": "USD/GBP/etc or null",
  "required_skills": ["string"],
  "preferred_skills": ["string"],
  "experience_level": "entry|mid|senior|staff|principal|executive or null",
  "job_type": "full-time|part-time|contract|internship or null",
  "industry": "string or null",
  "benefits": ["string"],
  "application_deadline": "YYYY-MM-DD or null",
  "summary": "1-2 sentence summary"
}

Use null for missing fields. Only extract what is explicitly stated or strongly implied."""


def extract_job(raw_text: str) -> JobExtraction:
    response = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=2048,
        system=SYSTEM,
        messages=[{
            "role": "user",
            "content": f"Extract structured data from this job listing:\n\n{raw_text}",
        }],
    )
    text = next(b.text for b in response.content if b.type == "text").strip()
    # Strip markdown code fences if present
    if text.startswith("```"):
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]
        text = text.strip()
    data = json.loads(text)
    return JobExtraction(**data)
