import json
import anthropic
from models import CompanyResearch
from config import ANTHROPIC_API_KEY

client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

SYSTEM = """\
You are a company research analyst. Return ONLY valid JSON (no markdown fences, no explanation) \
with these fields:

{
  "overview": "2-3 sentence overview of what the company does",
  "size_range": "startup (<50)|small (50-200)|mid (200-1000)|large (1000-10000)|enterprise (10000+) or null",
  "industry": "string or null",
  "founded_year": integer or null,
  "known_for": "string or null",
  "tech_stack": ["string"],
  "culture_notes": "string or null",
  "notable_info": "string or null"
}

Use null for unknown fields. Stick to publicly known information; note uncertainty with \
'approximately' or 'reportedly' where relevant."""


def research_company(company_name: str, job_context: str = "") -> CompanyResearch:
    context_note = ""
    if job_context:
        context_note = f"\n\nContext from a job listing at this company:\n{job_context[:600].strip()}"

    response = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=1024,
        system=SYSTEM,
        messages=[{
            "role": "user",
            "content": f"Research the company '{company_name}'.{context_note}",
        }],
    )
    text = next(b.text for b in response.content if b.type == "text").strip()
    if text.startswith("```"):
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]
        text = text.strip()
    return CompanyResearch(**json.loads(text))
