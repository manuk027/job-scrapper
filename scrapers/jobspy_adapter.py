from __future__ import annotations

import logging
from typing import List, Optional
import pandas as pd
from scrapers.models import JobPost
from scrapers.relevance_filter import is_job_strictly_relevant

logger = logging.getLogger(__name__)

class JobSpyAdapter:
    """
    Adapter for JobSpy which handles LinkedIn, Indeed, Naukri, Glassdoor, and ZipRecruiter.
    Extracts complete company details and direct redirection links.
    """
    PLATFORM_MAPPING = {
        "linkedin": "LinkedIn",
        "indeed": "Indeed",
        "naukri": "Naukri",
        "glassdoor": "Glassdoor",
        "zip_recruiter": "ZipRecruiter"
    }

    def __init__(self):
        try:
            from jobspy import scrape_jobs
            self._scrape_func = scrape_jobs
        except ImportError:
            self._scrape_func = None
            logger.error("jobspy is not installed or importable.")

    def scrape_platform(
        self,
        platform_id: str,
        query: str,
        location: Optional[str] = None,
        limit: int = 10,
        country: str = "India",
        status_filter: str = "active"
    ) -> List[JobPost]:
        """
        Scrapes a specific platform supported by JobSpy with full company details.
        Supports status_filter: 'active', 'closed'/'expired', or 'all'.
        """
        if not self._scrape_func:
            return []

        clean_id = platform_id.lower().replace("-", "_").replace(" ", "_")
        if clean_id == "ziprecruiter":
            clean_id = "zip_recruiter"

        if clean_id not in self.PLATFORM_MAPPING:
            logger.warning(f"Unsupported JobSpy platform: {platform_id}")
            return []

        search_loc = location or "India"
        jobs: List[JobPost] = []

        try:
            country_indeed = country if "india" in search_loc.lower() or country.lower() == "india" else "USA"
            
            clean_status = status_filter.lower().strip()
            if clean_status in ["all", "closed", "expired"]:
                # None allows JobSpy to scrape all historical and current listings without time restriction
                hours_old_param = None
            else:
                # Active / ongoing: 30 days window
                hours_old_param = 720

            df = self._scrape_func(
                site_name=[clean_id],
                search_term=query,
                location=search_loc,
                country_indeed=country_indeed,
                results_wanted=limit,
                hours_old=hours_old_param,
                verbose=0
            )

            if df is not None and not df.empty:
                for _, row in df.iterrows():
                    title = str(row.get("title", "")).strip()
                    company = str(row.get("company", "")).strip()
                    job_url_direct = row.get("job_url_direct")
                    job_url = row.get("job_url")
                    
                    # Prefer direct job URL if present, else fallback to platform URL
                    target_url = None
                    if pd.notna(job_url_direct) and str(job_url_direct).startswith("http"):
                        target_url = str(job_url_direct).strip()
                    elif pd.notna(job_url) and str(job_url).startswith("http"):
                        target_url = str(job_url).strip()

                    if not target_url or not title:
                        continue

                    # Location
                    loc_val = row.get("location")
                    loc = str(loc_val).strip() if pd.notna(loc_val) else search_loc

                    # Company details
                    c_website = row.get("company_url_direct") or row.get("company_url")
                    company_website = str(c_website).strip() if pd.notna(c_website) and str(c_website).startswith("http") else None

                    c_logo = row.get("company_logo")
                    company_logo = str(c_logo).strip() if pd.notna(c_logo) and str(c_logo).startswith("http") else None

                    c_desc = row.get("company_description")
                    company_desc = str(c_desc).strip() if pd.notna(c_desc) else None

                    c_ind = row.get("company_industry")
                    company_industry = str(c_ind).strip() if pd.notna(c_ind) else None

                    # Experience & Skills
                    exp_val = row.get("experience_range")
                    experience = str(exp_val).strip() if pd.notna(exp_val) else None

                    raw_skills = row.get("skills")
                    skills_list = []
                    if isinstance(raw_skills, list):
                        skills_list = [str(s).strip() for s in raw_skills if str(s).strip()]
                    elif pd.notna(raw_skills) and str(raw_skills):
                        skills_list = [s.strip() for s in str(raw_skills).split(",") if s.strip()]

                    # Salary
                    salary = None
                    min_amt = row.get("min_amount")
                    max_amt = row.get("max_amount")
                    curr = row.get("currency") or ""
                    interval = row.get("interval") or ""
                    if pd.notna(min_amt) and pd.notna(max_amt):
                        salary = f"{curr} {min_amt:,.0f} - {max_amt:,.0f} {interval}".strip()
                    elif pd.notna(min_amt):
                        salary = f"{curr} {min_amt:,.0f} {interval}".strip()

                    # Date posted
                    date_val = row.get("date_posted")
                    date_posted = str(date_val) if pd.notna(date_val) else None

                    # Job Type & Remote
                    job_type_val = row.get("job_type")
                    job_type = str(job_type_val) if pd.notna(job_type_val) else None

                    is_remote_val = row.get("is_remote")
                    is_remote = bool(is_remote_val) if pd.notna(is_remote_val) else ("remote" in loc.lower())

                    # Description
                    desc_val = row.get("description")
                    desc = str(desc_val)[:350] if pd.notna(desc_val) else None

                    # Strict relevance check against requested role
                    if not is_job_strictly_relevant(
                        title=title,
                        query=query,
                        skills=skills_list,
                        description=desc
                    ):
                        continue

                    display_platform = self.PLATFORM_MAPPING.get(clean_id, clean_id.capitalize())

                    post = JobPost(
                        platform=display_platform,
                        title=title,
                        company=company or "Company Name Hidden",
                        location=loc,
                        url=target_url,
                        company_website=company_website,
                        company_logo=company_logo,
                        company_description=company_desc,
                        company_industry=company_industry,
                        experience=experience,
                        salary=salary,
                        date_posted=date_posted,
                        job_type=job_type,
                        is_remote=is_remote,
                        skills=skills_list,
                        description=desc
                    )
                    jobs.append(post)

        except Exception as e:
            logger.warning(f"Error scraping {platform_id} via JobSpy: {e}")

        return jobs
