# Job Agent

A local web app that ingests job listings, extracts structured data using Claude AI, researches the company, and stores everything in PostgreSQL.

## Features

- **Extract** — paste any job listing and Claude pulls out title, company, salary, skills, location, benefits, and more
- **Research** — automatically summarizes the company (overview, size, tech stack, culture, notable info)
- **Interview Prep** — generate role-specific interview questions and suggested answers
- **Browse** — table view of all saved jobs with salary, location, and experience level
- **Edit/Delete** — update any field or remove a listing at any time

## Setup

### 1. Prerequisites

- Python 3.10+
- PostgreSQL
- An [Anthropic API key](https://console.anthropic.com/settings/keys)

### 2. Install dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Configure environment

```bash
cp .env.example .env
```

Edit `.env`:

```
ANTHROPIC_API_KEY=sk-ant-...
DATABASE_URL=postgresql:///job_agent
```

### 4. Create the database

```bash
createdb job_agent
# If permission denied:
sudo -u postgres createdb -O your_username job_agent
```

### 5. Run

```bash
uvicorn app:app --reload
```

Open **http://localhost:8000**

## Usage

### Web UI

| Page | URL | Description |
|------|-----|-------------|
| All Jobs | `/` | Table of saved jobs, click any row to view |
| Add Listing | `/add` | Paste a job listing, optionally add the source URL |
| Job Detail | `/jobs/{id}` | Full extracted data + company research |
| Edit | `/jobs/{id}/edit` | Edit any field |

**Adding a listing:**
1. Go to `/add`
2. Paste the full job listing text
3. Optionally paste the listing URL
4. Click **Extract & Save** — takes ~15 seconds
5. You're redirected to the job detail page

**Interview prep:**
1. Open any job detail page
2. Click **Generate Interview Questions** — produces technical, behavioral, and company-specific questions
3. Click **Get Suggested Answers** — generates tailored answers (behavioral in STAR format)

### CLI

```bash
# Add a listing from stdin
python main.py add

# Add from a file
python main.py add --file listing.txt

# List all jobs
python main.py list

# View a specific job
python main.py view 1
```

## Models

| Task | Model | Reason |
|------|-------|--------|
| Extraction | `claude-haiku-4-5` | Fast, cheap, structured task |
| Company research | `claude-haiku-4-5` | Fast, cheap, structured task |
| Interview questions | `claude-sonnet-4-6` | Needs more reasoning and nuance |
| Suggested answers | `claude-sonnet-4-6` | Needs more reasoning and nuance |

## Project Structure

```
job_agent/
├── app.py          # FastAPI web app and routes
├── main.py         # CLI entry point
├── extractor.py    # Job listing extraction via Claude
├── researcher.py   # Company research via Claude
├── interviewer.py  # Interview questions and answers via Claude
├── database.py     # PostgreSQL schema and queries
├── models.py       # Pydantic data models
├── config.py       # Environment variable loading
├── templates/      # Jinja2 HTML templates
└── requirements.txt
```
