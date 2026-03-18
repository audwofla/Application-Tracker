import psycopg2
import psycopg2.extras
from typing import Optional
from config import DATABASE_URL
from models import JobExtraction, CompanyResearch


def get_connection():
    return psycopg2.connect(DATABASE_URL)


def init_db():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS jobs (
            id SERIAL PRIMARY KEY,
            job_title TEXT NOT NULL,
            company_name TEXT NOT NULL,
            location_city TEXT,
            location_type TEXT,
            salary_min INTEGER,
            salary_max INTEGER,
            salary_currency TEXT,
            required_skills TEXT[],
            preferred_skills TEXT[],
            experience_level TEXT,
            job_type TEXT,
            industry TEXT,
            benefits TEXT[],
            application_deadline TEXT,
            summary TEXT,
            raw_text TEXT NOT NULL,
            created_at TIMESTAMPTZ DEFAULT NOW()
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS company_research (
            id SERIAL PRIMARY KEY,
            company_name TEXT NOT NULL UNIQUE,
            overview TEXT,
            size_range TEXT,
            industry TEXT,
            founded_year INTEGER,
            known_for TEXT,
            tech_stack TEXT[],
            culture_notes TEXT,
            notable_info TEXT,
            researched_at TIMESTAMPTZ DEFAULT NOW()
        )
    """)
    cur.execute("ALTER TABLE jobs ADD COLUMN IF NOT EXISTS url TEXT;")
    conn.commit()
    cur.close()
    conn.close()


def save_job(job: JobExtraction, raw_text: str, url: str = None) -> int:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO jobs (
            job_title, company_name, location_city, location_type,
            salary_min, salary_max, salary_currency,
            required_skills, preferred_skills, experience_level, job_type,
            industry, benefits, application_deadline, summary, raw_text, url
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        RETURNING id
    """, (
        job.job_title, job.company_name, job.location_city, job.location_type,
        job.salary_min, job.salary_max, job.salary_currency,
        job.required_skills, job.preferred_skills, job.experience_level, job.job_type,
        job.industry, job.benefits, job.application_deadline, job.summary, raw_text, url or None,
    ))
    job_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return job_id


def save_company_research(company_name: str, research: CompanyResearch):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO company_research (
            company_name, overview, size_range, industry, founded_year,
            known_for, tech_stack, culture_notes, notable_info
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (company_name) DO UPDATE SET
            overview      = EXCLUDED.overview,
            size_range    = EXCLUDED.size_range,
            industry      = EXCLUDED.industry,
            founded_year  = EXCLUDED.founded_year,
            known_for     = EXCLUDED.known_for,
            tech_stack    = EXCLUDED.tech_stack,
            culture_notes = EXCLUDED.culture_notes,
            notable_info  = EXCLUDED.notable_info,
            researched_at = NOW()
    """, (
        company_name, research.overview, research.size_range, research.industry,
        research.founded_year, research.known_for, research.tech_stack,
        research.culture_notes, research.notable_info,
    ))
    conn.commit()
    cur.close()
    conn.close()


def get_company_research(company_name: str) -> Optional[dict]:
    conn = get_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    cur.execute("SELECT * FROM company_research WHERE company_name ILIKE %s", (company_name,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    return dict(row) if row else None


def list_jobs(limit: int = 20) -> list:
    conn = get_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    cur.execute("""
        SELECT id, job_title, company_name, location_type, salary_min, salary_max,
               salary_currency, experience_level, created_at
        FROM jobs
        ORDER BY created_at DESC
        LIMIT %s
    """, (limit,))
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [dict(r) for r in rows]


def update_job(job_id: int, data: dict):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        UPDATE jobs SET
            job_title = %s, company_name = %s, location_city = %s, location_type = %s,
            salary_min = %s, salary_max = %s, salary_currency = %s,
            experience_level = %s, job_type = %s, url = %s, application_deadline = %s,
            required_skills = %s, preferred_skills = %s, benefits = %s
        WHERE id = %s
    """, (
        data["job_title"], data["company_name"], data.get("location_city") or None,
        data.get("location_type") or None, data.get("salary_min") or None,
        data.get("salary_max") or None, data.get("salary_currency") or None,
        data.get("experience_level") or None, data.get("job_type") or None,
        data.get("url") or None, data.get("application_deadline") or None,
        data.get("required_skills", []), data.get("preferred_skills", []),
        data.get("benefits", []), job_id,
    ))
    conn.commit()
    cur.close()
    conn.close()


def delete_job(job_id: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM jobs WHERE id = %s", (job_id,))
    conn.commit()
    cur.close()
    conn.close()


def get_job(job_id: int) -> Optional[dict]:
    conn = get_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    cur.execute("SELECT * FROM jobs WHERE id = %s", (job_id,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    return dict(row) if row else None
