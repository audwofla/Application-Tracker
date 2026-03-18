from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.concurrency import run_in_threadpool
from contextlib import asynccontextmanager
import database
from extractor import extract_job
from researcher import research_company
from interviewer import generate_interview_questions, generate_answers


@asynccontextmanager
async def lifespan(app: FastAPI):
    database.init_db()
    yield


app = FastAPI(title="Job Agent", lifespan=lifespan)
templates = Jinja2Templates(directory="templates")


def fmt_salary(min_sal, max_sal, currency):
    if not min_sal and not max_sal:
        return None
    c = currency or "USD"
    if min_sal and max_sal:
        return f"{c} {min_sal:,} – {max_sal:,}"
    elif min_sal:
        return f"{c} {min_sal:,}+"
    return f"Up to {c} {max_sal:,}"


@app.get("/", response_class=HTMLResponse)
async def job_list(request: Request):
    jobs = database.list_jobs(100)
    return templates.TemplateResponse("index.html", {"request": request, "jobs": jobs, "fmt_salary": fmt_salary})


@app.get("/add", response_class=HTMLResponse)
async def add_form(request: Request):
    return templates.TemplateResponse("add.html", {"request": request, "error": None})


@app.post("/add")
async def add_job(request: Request, listing: str = Form(...), url: str = Form("")):
    try:
        job = await run_in_threadpool(extract_job, listing)

        existing = await run_in_threadpool(database.get_company_research, job.company_name)
        if not existing:
            research = await run_in_threadpool(research_company, job.company_name, listing)
            await run_in_threadpool(database.save_company_research, job.company_name, research)

        job_id = await run_in_threadpool(database.save_job, job, listing, url.strip() or None)
        return RedirectResponse(url=f"/jobs/{job_id}", status_code=303)

    except Exception as e:
        return templates.TemplateResponse(
            "add.html",
            {"request": request, "error": str(e)},
            status_code=500,
        )


@app.get("/jobs/{job_id}/edit", response_class=HTMLResponse)
async def edit_form(request: Request, job_id: int):
    job = database.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return templates.TemplateResponse("edit.html", {"request": request, "job": job})


@app.post("/jobs/{job_id}/edit")
async def edit_job(
    request: Request, job_id: int,
    job_title: str = Form(...), company_name: str = Form(...),
    location_city: str = Form(""), location_type: str = Form(""),
    salary_min: str = Form(""), salary_max: str = Form(""), salary_currency: str = Form(""),
    experience_level: str = Form(""), job_type: str = Form(""),
    url: str = Form(""), application_deadline: str = Form(""),
    required_skills: str = Form(""), preferred_skills: str = Form(""), benefits: str = Form(""),
):
    def split_tags(s): return [t.strip() for t in s.split(",") if t.strip()]
    database.update_job(job_id, {
        "job_title": job_title, "company_name": company_name,
        "location_city": location_city, "location_type": location_type,
        "salary_min": int(salary_min) if salary_min.strip() else None,
        "salary_max": int(salary_max) if salary_max.strip() else None,
        "salary_currency": salary_currency, "experience_level": experience_level,
        "job_type": job_type, "url": url, "application_deadline": application_deadline,
        "required_skills": split_tags(required_skills),
        "preferred_skills": split_tags(preferred_skills),
        "benefits": split_tags(benefits),
    })
    return RedirectResponse(url=f"/jobs/{job_id}", status_code=303)


@app.post("/jobs/{job_id}/delete")
async def delete_job(job_id: int):
    database.delete_job(job_id)
    return RedirectResponse(url="/", status_code=303)


@app.post("/jobs/{job_id}/questions", response_class=HTMLResponse)
async def job_questions(request: Request, job_id: int):
    job = database.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    company = database.get_company_research(job["company_name"])
    questions = await run_in_threadpool(generate_interview_questions, job, company)
    return templates.TemplateResponse(
        "questions_fragment.html",
        {"request": request, "questions": questions, "job_id": job_id},
    )


@app.post("/jobs/{job_id}/answers", response_class=HTMLResponse)
async def job_answers(request: Request, job_id: int):
    job = database.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    company = database.get_company_research(job["company_name"])
    questions = await request.json()
    answered = await run_in_threadpool(generate_answers, questions, job, company)
    return templates.TemplateResponse(
        "answers_fragment.html",
        {"request": request, "answered": answered},
    )


@app.get("/jobs/{job_id}", response_class=HTMLResponse)
async def job_detail(request: Request, job_id: int):
    job = database.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    company = database.get_company_research(job["company_name"])
    return templates.TemplateResponse(
        "job.html",
        {"request": request, "job": job, "company": company, "fmt_salary": fmt_salary},
    )
