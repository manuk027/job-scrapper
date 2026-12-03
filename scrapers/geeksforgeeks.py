from __future__ import annotations

import logging
import re
from typing import List, Optional
import requests
from scrapers.models import JobPost
from scrapers.relevance_filter import is_job_strictly_relevant

logger = logging.getLogger(__name__)

class GeeksforGeeksScraper:
    PLATFORM_NAME = "GeeksforGeeks"
    BASE_URL = "https://www.geeksforgeeks.org"
    API_URL = "https://practiceapi.geeksforgeeks.org/api/vr/jobs/"

    def __init__(self, timeout: int = 12):
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
            "Referer": "https://www.geeksforgeeks.org/jobs",
            "Accept": "application/json, text/plain, */*"
        })

    def scrape(self, query: str, location: Optional[str] = None, limit: int = 15) -> List[JobPost]:
        """
        Scrapes job openings from GeeksforGeeks Get Hired practice API with rich company info.
        """
        jobs: List[JobPost] = []
        page = 1
        query_words = [w.strip().lower() for w in query.split() if w.strip()] if query else []
        loc_lower = location.lower().strip() if location else ""

        while len(jobs) < limit and page <= 6:
            url = f"{self.API_URL}?page={page}&status=active"
            try:
                resp = self.session.get(url, timeout=self.timeout)
                if resp.status_code == 404:
                    break
                elif resp.status_code != 200:
                    logger.debug(f"GFG API returned status {resp.status_code} for page {page}")
                    break
                
                data = resp.json()
                results = data.get("results", [])
                if not results:
                    break

                for item in results:
                    # Designation / title extraction
                    raw_title = item.get("designation")
                    if isinstance(raw_title, dict):
                        title = raw_title.get("text", "")
                    else:
                        title = str(raw_title or item.get("job_title") or "Software Professional")
                    
                    # Organization / Company details
                    org = item.get("organization") or {}
                    company = org.get("name") if isinstance(org, dict) else str(org)
                    if not company:
                        company = "GeeksforGeeks Partner Company"
                    
                    company_website = org.get("website") if isinstance(org, dict) else None
                    company_logo = org.get("logo") if isinstance(org, dict) else None
                    raw_about = org.get("about") if isinstance(org, dict) else ""
                    # Strip HTML tags from about
                    company_desc = re.sub(r"<[^>]+>", "", raw_about).strip() if raw_about else None

                    # Location
                    raw_loc = item.get("location")
                    if isinstance(raw_loc, list):
                        loc_str = ", ".join(str(l) for l in raw_loc if l)
                    elif isinstance(raw_loc, str):
                        loc_str = raw_loc
                    else:
                        loc_str = "Remote / India"

                    # Redirection URL
                    slug = item.get("slug") or item.get("job_id")
                    gfg_portal_url = f"{self.BASE_URL}/jobs/{slug}" if slug else f"{self.BASE_URL}/jobs"
                    apply_link = item.get("apply_link")
                    final_url = apply_link if (apply_link and apply_link.startswith("http")) else gfg_portal_url

                    # Skills & Description for keyword matching
                    skills = item.get("skills") or []
                    skills_list = [s.get("name", "").strip() if isinstance(s, dict) else str(s).strip() for s in skills]
                    skills_list = [s for s in skills_list if s]
                    skills_text = " ".join(skills_list)
                    raw_desc = item.get("description") or ""
                    desc = re.sub(r"<[^>]+>", " ", raw_desc).strip()

                    # Salary / Experience
                    salary = item.get("salary") or None
                    exp = item.get("experience") or ""
                    job_type = item.get("job_type") or item.get("employment_type") or None

                    # Matching filters: prioritize title and skills
                    title_lower = title.lower()
                    skills_lower = skills_text.lower()
                    desc_lower = desc.lower()

                    # Strict relevance filter against requested role
                    if not is_job_strictly_relevant(
                        title=title,
                        query=query,
                        skills=skills_list,
                        description=desc
                    ):
                        continue

                    # Location filter
                    if loc_lower and loc_lower != "india":
                        aliases = ["bengaluru", "bangalore"] if loc_lower in ["bengaluru", "bangalore"] else [loc_lower]
                        if not any(a in loc_str.lower() for a in aliases) and "remote" not in loc_str.lower():
                            continue

                    salary_display = None
                    if salary:
                        salary_display = f"₹{salary}" if str(salary).isdigit() else str(salary)

                    is_remote = "remote" in loc_str.lower() or "remote" in str(item.get("location_type", "")).lower()

                    post = JobPost(
                        platform=self.PLATFORM_NAME,
                        title=title,
                        company=company,
                        location=loc_str,
                        url=final_url,
                        company_website=company_website,
                        company_logo=company_logo,
                        company_description=company_desc,
                        experience=exp or None,
                        salary=salary_display,
                        date_posted=item.get("job_posted_on") or item.get("last_apply_date_display"),
                        job_type=job_type,
                        is_remote=is_remote,
                        skills=skills_list,
                        description=(desc[:300] + "...") if len(desc) > 300 else desc
                    )
                    jobs.append(post)
                    if len(jobs) >= limit:
                        break

                page += 1

            except Exception as e:
                logger.error(f"Error querying GFG API on page {page}: {e}")
                break

        return jobs
