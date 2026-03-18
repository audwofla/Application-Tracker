from pydantic import BaseModel, Field
from typing import Optional, List


class JobExtraction(BaseModel):
    job_title: str = Field(description="The job title/position name")
    company_name: str = Field(description="The company name")
    location_city: Optional[str] = Field(None, description="City or location, null if not specified")
    location_type: Optional[str] = Field(None, description="One of: remote, hybrid, onsite — null if not specified")
    salary_min: Optional[int] = Field(None, description="Minimum annual salary as integer (no commas), null if not specified")
    salary_max: Optional[int] = Field(None, description="Maximum annual salary as integer, null if not specified")
    salary_currency: Optional[str] = Field(None, description="Currency code e.g. USD, GBP — null if not specified")
    required_skills: List[str] = Field(default_factory=list, description="Required/must-have skills and technologies")
    preferred_skills: List[str] = Field(default_factory=list, description="Preferred/nice-to-have skills")
    experience_level: Optional[str] = Field(None, description="One of: entry, mid, senior, staff, principal, executive — null if unclear")
    job_type: Optional[str] = Field(None, description="One of: full-time, part-time, contract, internship — null if not specified")
    industry: Optional[str] = Field(None, description="Industry sector e.g. fintech, healthcare, e-commerce, SaaS")
    benefits: List[str] = Field(default_factory=list, description="Benefits and perks mentioned")
    application_deadline: Optional[str] = Field(None, description="Application deadline as ISO date string YYYY-MM-DD, null if not specified")
    summary: str = Field(description="1-2 sentence summary of the role and what makes it notable")


class CompanyResearch(BaseModel):
    overview: str = Field(description="2-3 sentence overview of what the company does and its mission")
    size_range: Optional[str] = Field(None, description="Company size: startup (<50), small (50-200), mid (200-1000), large (1000-10000), enterprise (10000+) — null if unknown")
    industry: Optional[str] = Field(None, description="Primary industry/sector")
    founded_year: Optional[int] = Field(None, description="Year the company was founded, null if unknown")
    known_for: Optional[str] = Field(None, description="What the company is best known for — product, reputation, etc.")
    tech_stack: List[str] = Field(default_factory=list, description="Technologies and tools the company is known to use")
    culture_notes: Optional[str] = Field(None, description="Notes on company culture, work environment, values")
    notable_info: Optional[str] = Field(None, description="Funding, recent news, notable customers, reputation, controversies if any")
