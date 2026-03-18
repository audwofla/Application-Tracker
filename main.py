#!/usr/bin/env python3
import sys
import argparse
import database
from extractor import extract_job
from researcher import research_company


def fmt_salary(min_sal, max_sal, currency):
    if not min_sal and not max_sal:
        return "Not specified"
    c = currency or "USD"
    if min_sal and max_sal:
        return f"{c} {min_sal:,} - {max_sal:,}"
    elif min_sal:
        return f"{c} {min_sal:,}+"
    else:
        return f"Up to {c} {max_sal:,}"


def print_job(job: dict):
    print(f"\n{'=' * 60}")
    print(f"Job #{job['id']}: {job['job_title']} at {job['company_name']}")
    print(f"{'=' * 60}")

    if job.get("summary"):
        print(f"\n{job['summary']}")

    print(f"\nLocation:   {job.get('location_city') or 'Not specified'} "
          f"({job.get('location_type') or 'not specified'})")
    print(f"Salary:     {fmt_salary(job.get('salary_min'), job.get('salary_max'), job.get('salary_currency'))}")
    print(f"Experience: {job.get('experience_level') or 'Not specified'}")
    print(f"Type:       {job.get('job_type') or 'Not specified'}")
    print(f"Industry:   {job.get('industry') or 'Not specified'}")

    if job.get("required_skills"):
        print(f"\nRequired skills:  {', '.join(job['required_skills'])}")
    if job.get("preferred_skills"):
        print(f"Preferred skills: {', '.join(job['preferred_skills'])}")
    if job.get("benefits"):
        print(f"Benefits:         {', '.join(job['benefits'])}")
    if job.get("application_deadline"):
        print(f"Deadline:         {job['application_deadline']}")

    print(f"\nSaved: {job['created_at']}")


def print_company(company: dict):
    print(f"\n{'─' * 60}")
    print(f"Company: {company['company_name']}")
    print(f"{'─' * 60}")
    print(f"\n{company['overview']}")

    details = []
    if company.get("size_range"):
        details.append(f"Size: {company['size_range']}")
    if company.get("founded_year"):
        details.append(f"Founded: {company['founded_year']}")
    if company.get("industry"):
        details.append(f"Industry: {company['industry']}")
    if details:
        print("  |  ".join(details))

    if company.get("known_for"):
        print(f"\nKnown for:  {company['known_for']}")
    if company.get("tech_stack"):
        print(f"Tech stack: {', '.join(company['tech_stack'])}")
    if company.get("culture_notes"):
        print(f"Culture:    {company['culture_notes']}")
    if company.get("notable_info"):
        print(f"Notable:    {company['notable_info']}")


def cmd_add(args):
    if args.file:
        with open(args.file) as f:
            raw_text = f.read()
    else:
        print("Paste the job listing below. Press Ctrl+D (Linux/Mac) or Ctrl+Z+Enter (Windows) when done:\n")
        raw_text = sys.stdin.read()

    if not raw_text.strip():
        print("Error: No job listing text provided.")
        sys.exit(1)

    print("\nExtracting job data...", end=" ", flush=True)
    job = extract_job(raw_text)
    print("done")

    existing = database.get_company_research(job.company_name)
    if existing and not args.reresearch:
        print(f"Using cached research for {job.company_name}")
        company = existing
    else:
        print(f"Researching {job.company_name}...", end=" ", flush=True)
        research = research_company(job.company_name, raw_text)
        database.save_company_research(job.company_name, research)
        company = database.get_company_research(job.company_name)
        print("done")

    job_id = database.save_job(job, raw_text)
    print(f"\nSaved as job #{job_id}")

    print_job(database.get_job(job_id))
    print_company(company)


def cmd_list(args):
    jobs = database.list_jobs(args.limit)
    if not jobs:
        print("No jobs stored yet. Run `python main.py add` to add one.")
        return

    print(f"\n{'ID':<5} {'Title':<35} {'Company':<25} {'Type':<10} {'Salary'}")
    print("-" * 100)
    for j in jobs:
        salary = fmt_salary(j.get("salary_min"), j.get("salary_max"), j.get("salary_currency"))
        title = j["job_title"][:34]
        company = j["company_name"][:24]
        loc_type = (j.get("location_type") or "N/A")[:9]
        print(f"{j['id']:<5} {title:<35} {company:<25} {loc_type:<10} {salary}")


def cmd_view(args):
    job = database.get_job(args.id)
    if not job:
        print(f"Job #{args.id} not found.")
        sys.exit(1)

    print_job(job)
    company = database.get_company_research(job["company_name"])
    if company:
        print_company(company)


def main():
    parser = argparse.ArgumentParser(
        description="Job listing ingestion, extraction, and research tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
commands:
  add    Extract, research, and store a job listing (default)
  list   Show all stored jobs
  view   Show a specific job with company research
        """,
    )
    subparsers = parser.add_subparsers(dest="command")

    add_parser = subparsers.add_parser("add", help="Add a new job listing")
    add_parser.add_argument("--file", "-f", help="Read listing from a file instead of stdin")
    add_parser.add_argument("--reresearch", action="store_true",
                            help="Re-research company even if already cached")

    list_parser = subparsers.add_parser("list", help="List stored jobs")
    list_parser.add_argument("--limit", "-n", type=int, default=20, help="Max jobs to show (default: 20)")

    view_parser = subparsers.add_parser("view", help="View a specific job")
    view_parser.add_argument("id", type=int, help="Job ID to view")

    args = parser.parse_args()

    database.init_db()

    if args.command == "add" or args.command is None:
        if args.command is None:
            args.file = None
            args.reresearch = False
        cmd_add(args)
    elif args.command == "list":
        cmd_list(args)
    elif args.command == "view":
        cmd_view(args)


if __name__ == "__main__":
    main()
