from __future__ import annotations

import logging
from typing import List, Optional
import requests
from scrapers.models import JobPost
from scrapers.relevance_filter import is_job_strictly_relevant

logger = logging.getLogger(__name__)

class InstahyreScraper:
    PLATFORM_NAME = "Instahyre"
    API_URL = "https://www.instahyre.com/api/v1/job_search"

    def __init__(self, timeout: int = 12):
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
            "Accept": "application/json"
        })

    CITY_ALIASES = {
        "bengaluru": ["bengaluru", "bangalore"],
        "bangalore": ["bengaluru", "bangalore"],
        "mumbai": ["mumbai", "bombay"],
        "gurugram": ["gurugram", "gurgaon"],
        "gurgaon": ["gurugram", "gurgaon"],
        "kolkata": ["kolkata", "calcutta"],
        "delhi": ["delhi", "new delhi", "ncr", "noida", "gurgaon", "gurugram"]
    }

    def scrape(self, query: str, location: Optional[str] = None, limit: int = 25, status_filter: str = "active") -> List[JobPost]:
        """
        Scrapes job openings from Instahyre with rich employer & company data.
        """
        jobs: List[JobPost] = []
        offset = 0
        page_size = 35
        clean_query = query.strip() if query else ""
        loc_filter = location.strip().lower() if location else ""
        allowed_loc_terms = self.CITY_ALIASES.get(loc_filter, [loc_filter]) if loc_filter else []

        max_fetch = 250 if limit >= 500 else limit

        while len(jobs) < max_fetch and offset <= 700:
            params = {
                "search": "true",
                "offset": offset
            }
            if clean_query:
                params["skills"] = clean_query

            try:
                resp = self.session.get(self.API_URL, params=params, timeout=self.timeout)
                if resp.status_code != 200:
                    break

                data = resp.json()
                objects = data.get("objects", [])
                if not objects:
                    break

                for obj in objects:
                    title = obj.get("title") or "Software Engineer"
                    public_url = obj.get("public_url")
                    if not public_url:
                        job_id = obj.get("id")
                        public_url = f"https://www.instahyre.com/job-{job_id}" if job_id else "https://www.instahyre.com"

                    # Employer / Company Info
                    employer = obj.get("employer") or {}
                    company = employer.get("company_name") or "Product Company"
                    company_logo = employer.get("profile_image_src")
                    company_tagline = employer.get("company_tagline") or ""
                    instahyre_note = employer.get("instahyre_note") or employer.get("instahyre_note_short") or ""
                    company_desc = instahyre_note.strip() if instahyre_note else company_tagline

                    emp_count = employer.get("employee_count")
                    founded = employer.get("company_founded")
                    industry_parts = []
                    if emp_count:
                        industry_parts.append(f"{emp_count}+ Employees")
                    if founded:
                        industry_parts.append(f"Founded {founded}")
                    company_industry = " • ".join(industry_parts) if industry_parts else None

                    # Location
                    raw_loc = obj.get("locations") or "India / Remote"
                    if isinstance(raw_loc, list):
                        loc_str = ", ".join(str(l) for l in raw_loc)
                    else:
                        loc_str = str(raw_loc)

                    # Skills
                    keywords = obj.get("keywords") or []

                    # Strict relevance filter against requested role
                    if not is_job_strictly_relevant(
                        title=title,
                        query=clean_query,
                        skills=keywords,
                        description=company_desc
                    ):
                        continue

                    # Matching filter for location if specified
                    if loc_filter and loc_filter != "india":
                        loc_matched = any(term in loc_str.lower() for term in allowed_loc_terms)
                        if not loc_matched and "remote" not in loc_str.lower():
                            continue

                    post = JobPost(
                        platform=self.PLATFORM_NAME,
                        title=title,
                        company=company,
                        location=loc_str,
                        url=public_url,
                        company_website=f"https://www.instahyre.com/company/{employer.get('id')}" if employer.get("id") else None,
                        company_logo=company_logo,
                        company_description=company_desc[:350] if company_desc else None,
                        company_industry=company_industry,
                        job_type="Full Time / Product Role",
                        is_remote="remote" in loc_str.lower(),
                        skills=keywords,
                        description=company_desc[:350] if company_desc else None
                    )
                    jobs.append(post)
                    if len(jobs) >= max_fetch:
                        break

                offset += page_size

            except Exception as e:
                logger.error(f"Error querying Instahyre API at offset {offset}: {e}")
                break

        return jobs
