import json
import anthropic
from config import ANTHROPIC_API_KEY

client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

SYSTEM = """\
You are an expert technical recruiter and interview coach. Generate realistic interview questions \
this company would likely ask for the given role. Return ONLY valid JSON (no markdown fences) with this structure:

{
  "technical": ["question", ...],
  "behavioral": ["question", ...],
  "company_specific": ["question", ...]
}

Generate 5-6 technical questions, 4-5 behavioral questions, and 3-4 company-specific questions. \
Make them specific to the role, skills, and company — not generic."""


def generate_interview_questions(job: dict, company: dict = None) -> dict:
    lines = [
        f"Job Title: {job['job_title']}",
        f"Company: {job['company_name']}",
    ]
    if job.get("experience_level"):
        lines.append(f"Experience Level: {job['experience_level']}")
    if job.get("required_skills"):
        lines.append(f"Required Skills: {', '.join(job['required_skills'])}")
    if job.get("preferred_skills"):
        lines.append(f"Preferred Skills: {', '.join(job['preferred_skills'])}")
    if job.get("summary"):
        lines.append(f"Role Summary: {job['summary']}")
    if company:
        if company.get("overview"):
            lines.append(f"Company Overview: {company['overview']}")
        if company.get("known_for"):
            lines.append(f"Known For: {company['known_for']}")
        if company.get("tech_stack"):
            lines.append(f"Tech Stack: {', '.join(company['tech_stack'])}")

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=2048,
        system=SYSTEM,
        messages=[{
            "role": "user",
            "content": "Generate interview questions for:\n\n" + "\n".join(lines),
        }],
    )
    text = next(b.text for b in response.content if b.type == "text").strip()
    if text.startswith("```"):
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]
        text = text.strip()
    return json.loads(text)


ANSWERS_SYSTEM = """\
You are an expert interview coach. Given a list of interview questions for a specific role, \
provide strong, concise suggested answers. Return ONLY valid JSON (no markdown fences) with the \
same structure as the input but each question replaced by an object:

{
  "technical": [{"question": "...", "answer": "..."}, ...],
  "behavioral": [{"question": "...", "answer": "..."}, ...],
  "company_specific": [{"question": "...", "answer": "..."}, ...]
}

Answers should be 2-4 sentences, tailored to the role and company. For behavioral questions use \
the STAR format (Situation, Task, Action, Result). Be specific and practical."""


def generate_answers(questions: dict, job: dict, company: dict = None) -> dict:
    context = [f"Job Title: {job['job_title']}", f"Company: {job['company_name']}"]
    if job.get("required_skills"):
        context.append(f"Required Skills: {', '.join(job['required_skills'])}")
    if company and company.get("overview"):
        context.append(f"Company Overview: {company['overview']}")

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=4096,
        system=ANSWERS_SYSTEM,
        messages=[{
            "role": "user",
            "content": "\n".join(context) + "\n\nQuestions:\n" + json.dumps(questions, indent=2),
        }],
    )
    text = next(b.text for b in response.content if b.type == "text").strip()
    if text.startswith("```"):
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]
        text = text.strip()
    return json.loads(text)
