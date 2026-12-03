from __future__ import annotations

import logging
import re
from typing import List, Optional
import requests
import xml.etree.ElementTree as ET
from bs4 import BeautifulSoup
from scrapers.models import JobPost
from scrapers.relevance_filter import is_job_strictly_relevant

logger = logging.getLogger(__name__)

class RemotiveScraper:
    PLATFORM_NAME = "Remotive"
    API_URL = "https://remotive.com/api/remote-jobs"

    def __init__(self, timeout: int = 12):
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": "JobHunter/2.0"})

    def scrape(self, query: str, location: Optional[str] = None, limit: int = 15) -> List[JobPost]:
        jobs: List[JobPost] = []
        fetch_limit = 200 if limit >= 500 else limit * 2
        url = f"{self.API_URL}?search={query}&limit={fetch_limit}" if query else f"{self.API_URL}?limit={fetch_limit}"
        try:
            resp = self.session.get(url, timeout=self.timeout)
            if resp.status_code == 200:
                data = resp.json()
                raw_jobs = data.get("jobs", [])
                query_words = [w.lower() for w in query.split()] if query else []

                for item in raw_jobs:
                    title = item.get("title") or "Remote Role"
                    company = item.get("company_name") or "Remote Employer"
                    job_url = item.get("url")
                    if not job_url:
                        continue

                    tags = item.get("tags") or []
                    tags_str = " ".join(tags)
                    c_logo = item.get("company_logo")
                    c_url = item.get("company_url")
                    salary = item.get("salary") or None
                    job_type = item.get("job_type") or "Full Time"
                    loc = item.get("candidate_required_location") or "Worldwide / Remote"
                    desc = item.get("description") or ""
                    clean_desc = re.sub(r"<[^>]+>", " ", desc).strip()

                    if not is_job_strictly_relevant(title=title, query=query, skills=tags, description=clean_desc):
                        continue

                    post = JobPost(
                        platform=self.PLATFORM_NAME,
                        title=title,
                        company=company,
                        location=loc,
                        url=job_url,
                        company_website=c_url,
                        company_logo=c_logo,
                        salary=salary,
                        date_posted=item.get("publication_date"),
                        job_type=job_type,
                        is_remote=True,
                        skills=tags,
                        description=clean_desc[:350]
                    )
                    jobs.append(post)
                    if len(jobs) >= limit:
                        break
        except Exception as e:
            logger.error(f"Error querying Remotive: {e}")
        return jobs


class HimalayasScraper:
    PLATFORM_NAME = "Himalayas"
    API_URL = "https://himalayas.app/jobs/api"

    def __init__(self, timeout: int = 12):
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": "JobHunter/2.0"})

    def scrape(self, query: str, location: Optional[str] = None, limit: int = 15) -> List[JobPost]:
        jobs: List[JobPost] = []
        fetch_limit = 200 if limit >= 500 else limit * 2
        url = f"{self.API_URL}?q={query}&limit={fetch_limit}" if query else f"{self.API_URL}?limit={fetch_limit}"
        try:
            resp = self.session.get(url, timeout=self.timeout)
            if resp.status_code == 200:
                data = resp.json()
                raw_jobs = data.get("jobs", [])
                query_words = [w.lower() for w in query.split()] if query else []

                for item in raw_jobs:
                    title = item.get("title") or "Engineering Role"
                    company = item.get("companyName") or "Hiring Company"
                    apply_link = item.get("applicationLink") or item.get("guid")
                    if not apply_link:
                        continue

                    c_logo = item.get("companyLogo")
                    c_website = item.get("companyWebsite")
                    min_sal = item.get("minSalary")
                    max_sal = item.get("maxSalary")
                    curr = item.get("currency") or "$"
                    salary = None
                    if min_sal and max_sal:
                        salary = f"{curr}{min_sal:,} - {curr}{max_sal:,} /yr"
                    elif min_sal:
                        salary = f"{curr}{min_sal:,} /yr"

                    categories = item.get("categories") or []
                    seniority = item.get("seniority") or None
                    job_type = item.get("employmentType") or "Full Time"
                    loc = "Remote"
                    loc_rest = item.get("locationRestrictions")
                    if loc_rest and isinstance(loc_rest, list) and loc_rest:
                        loc = f"Remote ({', '.join(loc_rest)})"

                    desc = item.get("excerpt") or item.get("description") or ""
                    clean_desc = re.sub(r"<[^>]+>", " ", desc).strip()

                    if not is_job_strictly_relevant(title=title, query=query, skills=categories, description=clean_desc):
                        continue

                    post = JobPost(
                        platform=self.PLATFORM_NAME,
                        title=title,
                        company=company,
                        location=loc,
                        url=apply_link,
                        company_website=c_website,
                        company_logo=c_logo,
                        experience=seniority,
                        salary=salary,
                        date_posted=item.get("pubDate"),
                        job_type=job_type,
                        is_remote=True,
                        skills=categories,
                        description=clean_desc[:350]
                    )
                    jobs.append(post)
                    if len(jobs) >= limit:
                        break
        except Exception as e:
            logger.error(f"Error querying Himalayas: {e}")
        return jobs


class JobicyScraper:
    PLATFORM_NAME = "Jobicy"
    API_URL = "https://jobicy.com/api/v2/remote-jobs"

    def __init__(self, timeout: int = 12):
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": "JobHunter/2.0"})

    def scrape(self, query: str, location: Optional[str] = None, limit: int = 15) -> List[JobPost]:
        jobs: List[JobPost] = []
        clean_tag = query.strip().lower().replace(" ", "-") if query else ""
        fetch_count = 100 if limit >= 500 else limit * 2
        url = f"{self.API_URL}?count={fetch_count}&tag={clean_tag}" if clean_tag else f"{self.API_URL}?count={fetch_count}"
        try:
            resp = self.session.get(url, timeout=self.timeout)
            if resp.status_code == 200:
                data = resp.json()
                raw_jobs = data.get("jobs", [])
                query_words = [w.lower() for w in query.split()] if query else []

                for item in raw_jobs:
                    title = item.get("jobTitle") or "Remote Role"
                    company = item.get("companyName") or "Company"
                    job_url = item.get("url")
                    if not job_url:
                        continue

                    c_logo = item.get("companyLogo")
                    c_industry = item.get("jobIndustry")
                    job_type = item.get("jobType") or "Full-Time"
                    loc = item.get("jobGeo") or "Anywhere / Remote"
                    desc = item.get("jobExcerpt") or ""

                    min_sal = item.get("annualSalaryMin")
                    max_sal = item.get("annualSalaryMax")
                    curr = item.get("salaryCurrency") or "$"
                    salary = None
                    if min_sal and max_sal:
                        salary = f"{curr}{min_sal:,} - {curr}{max_sal:,}"
                    elif min_sal:
                        salary = f"{curr}{min_sal:,}"

                    if not is_job_strictly_relevant(title=title, query=query, description=desc):
                        continue

                    post = JobPost(
                        platform=self.PLATFORM_NAME,
                        title=title,
                        company=company,
                        location=loc,
                        url=job_url,
                        company_logo=c_logo,
                        company_industry=c_industry,
                        salary=salary,
                        date_posted=item.get("pubDate"),
                        job_type=job_type,
                        is_remote=True,
                        description=desc[:350]
                    )
                    jobs.append(post)
                    if len(jobs) >= limit:
                        break
        except Exception as e:
            logger.error(f"Error querying Jobicy: {e}")
        return jobs


class HackerNewsScraper:
    PLATFORM_NAME = "HackerNews"
    SEARCH_BY_DATE_URL = "https://hn.algolia.com/api/v1/search_by_date"
    SEARCH_URL = "https://hn.algolia.com/api/v1/search"

    def __init__(self, timeout: int = 12):
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": "JobHunter/2.0"})

    def scrape(self, query: str, location: Optional[str] = None, limit: int = 15) -> List[JobPost]:
        jobs: List[JobPost] = []
        try:
            import html
            r = self.session.get(
                f"{self.SEARCH_BY_DATE_URL}?tags=story,author_whoishiring&query=Ask%20HN:%20Who%20is%20hiring&hitsPerPage=3",
                timeout=self.timeout
            )
            if r.status_code != 200:
                return jobs

            stories = r.json().get("hits", [])
            if not stories:
                return jobs

            query_clean = query.strip() if query else ""
            fetch_count = 100 if limit >= 500 else max(50, limit * 3)

            for story in stories:
                story_id = story.get("objectID")
                if not story_id or len(jobs) >= limit:
                    break

                comment_url = f"{self.SEARCH_URL}?tags=comment,story_{story_id}&query={query_clean}&hitsPerPage={fetch_count}"
                cr = self.session.get(comment_url, timeout=self.timeout)
                if cr.status_code != 200:
                    continue

                c_hits = cr.json().get("hits", [])
                for c in c_hits:
                    cid = c.get("objectID")
                    raw_text = c.get("comment_text") or ""
                    clean_text = html.unescape(re.sub(r"<[^>]+>", " ", raw_text)).strip()
                    if not cid or not clean_text:
                        continue

                    first_line = clean_text.split("\n")[0].strip()
                    parts = [p.strip() for p in first_line.split("|")]
                    if len(parts) >= 2:
                        company = parts[0]
                        title = parts[1]
                        loc = parts[2] if len(parts) >= 3 else "Remote / Flexible"
                    else:
                        company = "HN Startup"
                        title = f"{query.title()} Role"
                        loc = "Remote / Flexible"

                    # If first part looks like a URL or location, fix assignment
                    if company.startswith("http") or any(k in company.lower() for k in ["remote", "san francisco", "new york", "london", "india"]):
                        company, title = "HN Startup", company

                    if not is_job_strictly_relevant(title=title, query=query, description=clean_text):
                        continue

                    hn_url = f"https://news.ycombinator.com/item?id={cid}"

                    post = JobPost(
                        platform=self.PLATFORM_NAME,
                        title=title,
                        company=company,
                        location=loc,
                        url=hn_url,
                        date_posted=c.get("created_at"),
                        job_type="Direct Founder Post",
                        is_remote="remote" in clean_text.lower(),
                        description=clean_text[:400]
                    )
                    jobs.append(post)
                    if len(jobs) >= limit:
                        break
        except Exception as e:
            logger.debug(f"Error querying Hacker News Who is Hiring: {e}")
        return jobs


class RemoteOKScraper:
    PLATFORM_NAME = "RemoteOK"
    API_URL = "https://remoteok.com/api"

    def __init__(self, timeout: int = 12):
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": "JobHunter/2.0"})

    def scrape(self, query: str, location: Optional[str] = None, limit: int = 15) -> List[JobPost]:
        jobs: List[JobPost] = []
        clean_tag = query.strip().lower().replace(" ", "-") if query else "dev"
        url = f"{self.API_URL}?tag={clean_tag}"

        try:
            resp = self.session.get(url, timeout=self.timeout)
            if resp.status_code == 200:
                data = resp.json()
                items = [d for d in data if isinstance(d, dict) and "position" in d]
                query_words = [w.lower() for w in query.split()] if query else []

                for item in items:
                    title = item.get("position") or "Remote Opening"
                    company = item.get("company") or "Remote Company"
                    job_url = item.get("url") or item.get("apply_url")
                    if not job_url:
                        continue

                    loc = item.get("location") or "Worldwide / Remote"
                    tags = item.get("tags") or []
                    c_logo = item.get("company_logo")
                    c_url = item.get("company_url")
                    desc = item.get("description") or ""
                    clean_desc = re.sub(r"<[^>]+>", " ", desc).strip()

                    if not is_job_strictly_relevant(title=title, query=query, skills=tags, description=clean_desc):
                        continue

                    salary = None
                    sal_min = item.get("salary_min")
                    sal_max = item.get("salary_max")
                    if sal_min and sal_max:
                        salary = f"${sal_min:,} - ${sal_max:,}"

                    post = JobPost(
                        platform=self.PLATFORM_NAME,
                        title=title,
                        company=company,
                        location=loc,
                        url=job_url,
                        company_website=c_url,
                        company_logo=c_logo,
                        salary=salary,
                        date_posted=item.get("date"),
                        job_type="Remote",
                        is_remote=True,
                        skills=tags,
                        description=clean_desc[:350]
                    )
                    jobs.append(post)
                    if len(jobs) >= limit:
                        break
        except Exception as e:
            logger.error(f"Error scraping RemoteOK: {e}")

        return jobs


class WeWorkRemotelyScraper:
    PLATFORM_NAME = "WeWorkRemotely"
    RSS_URL = "https://weworkremotely.com/categories/remote-programming-jobs.rss"

    def __init__(self, timeout: int = 12):
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": "JobHunter/2.0"})

    def scrape(self, query: str, location: Optional[str] = None, limit: int = 15) -> List[JobPost]:
        jobs: List[JobPost] = []
        try:
            resp = self.session.get(self.RSS_URL, timeout=self.timeout)
            if resp.status_code == 200:
                root = ET.fromstring(resp.content)
                query_words = [w.lower() for w in query.split()] if query else []

                for item in root.findall(".//item"):
                    raw_title = item.find("title").text if item.find("title") is not None else ""
                    link = item.find("link").text if item.find("link") is not None else ""
                    pub_date = item.find("pubDate").text if item.find("pubDate") is not None else ""
                    desc = item.find("description").text if item.find("description") is not None else ""
                    clean_desc = re.sub(r"<[^>]+>", " ", desc).strip()

                    if not link:
                        continue

                    if ":" in raw_title:
                        company, title = raw_title.split(":", 1)
                        company = company.strip()
                        title = title.strip()
                    else:
                        company = "Remote Partner"
                        title = raw_title.strip()

                    if not is_job_strictly_relevant(title=title, query=query, description=clean_desc):
                        continue

                    post = JobPost(
                        platform=self.PLATFORM_NAME,
                        title=title,
                        company=company,
                        location="Remote (Anywhere)",
                        url=link,
                        date_posted=pub_date[:16] if pub_date else None,
                        job_type="Remote",
                        is_remote=True,
                        description=clean_desc[:350]
                    )
                    jobs.append(post)
                    if len(jobs) >= limit:
                        break
        except Exception as e:
            logger.error(f"Error scraping WeWorkRemotely: {e}")

        return jobs


class ArbeitnowScraper:
    PLATFORM_NAME = "Arbeitnow"
    API_URL = "https://www.arbeitnow.com/api/job-board-api"

    def __init__(self, timeout: int = 12):
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": "JobHunter/2.0"})

    def scrape(self, query: str, location: Optional[str] = None, limit: int = 15) -> List[JobPost]:
        jobs: List[JobPost] = []
        url = f"{self.API_URL}?search={query}" if query else self.API_URL

        try:
            resp = self.session.get(url, timeout=self.timeout)
            if resp.status_code == 200:
                data = resp.json()
                items = data.get("data", [])
                for item in items:
                    title = item.get("title") or "Tech Role"
                    company = item.get("company_name") or "Global Employer"
                    job_url = item.get("url")
                    if not job_url:
                        continue

                    loc = item.get("location") or "Remote"
                    remote = item.get("remote", False)
                    if remote and "remote" not in loc.lower():
                        loc = f"{loc} (Remote)"

                    job_types = item.get("job_types") or []
                    job_type_str = ", ".join(job_types) if job_types else None
                    tags = item.get("tags") or []
                    desc = item.get("description") or ""
                    clean_desc = re.sub(r"<[^>]+>", " ", desc).strip()

                    post = JobPost(
                        platform=self.PLATFORM_NAME,
                        title=title,
                        company=company,
                        location=loc,
                        url=job_url,
                        date_posted=item.get("created_at"),
                        job_type=job_type_str,
                        is_remote=remote,
                        skills=tags,
                        description=clean_desc[:350]
                    )
                    jobs.append(post)
                    if len(jobs) >= limit:
                        break
        except Exception as e:
            logger.error(f"Error scraping Arbeitnow: {e}")

        return jobs


class NodeskScraper:
    PLATFORM_NAME = "Nodesk"
    RSS_URL = "https://nodesk.co/remote-jobs/index.xml"

    def __init__(self, timeout: int = 12):
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": "JobHunter/2.0"})

    def scrape(self, query: str, location: Optional[str] = None, limit: int = 15) -> List[JobPost]:
        jobs: List[JobPost] = []
        try:
            import warnings
            from bs4 import BeautifulSoup, XMLParsedAsHTMLWarning
            warnings.filterwarnings("ignore", category=XMLParsedAsHTMLWarning)

            resp = self.session.get(self.RSS_URL, timeout=self.timeout)
            if resp.status_code == 200:
                soup = BeautifulSoup(resp.text, "xml")
                query_words = [w.lower() for w in query.split()] if query else []
                items = soup.find_all("item")

                for item in items:
                    title_elem = item.find("title")
                    link_elem = item.find("link")
                    pub_elem = item.find("pubdate") or item.find("pubDate")
                    desc_elem = item.find("description")

                    raw_title = title_elem.get_text().strip() if title_elem else ""
                    link = link_elem.get_text().strip() if link_elem else ""
                    if not link or not raw_title:
                        continue

                    if " at " in raw_title:
                        title, company = raw_title.split(" at ", 1)
                        title = title.strip()
                        company = company.strip()
                    else:
                        title = raw_title
                        company = "Remote Tech Company"

                    clean_desc = re.sub(r"<[^>]+>", " ", desc_elem.get_text() if desc_elem else "").strip()
                    if not is_job_strictly_relevant(title=title, query=query, description=clean_desc):
                        continue

                    post = JobPost(
                        platform=self.PLATFORM_NAME,
                        title=title,
                        company=company,
                        location="Remote (Global)",
                        url=link,
                        date_posted=pub_elem.get_text().strip()[:16] if pub_elem else None,
                        job_type="Remote Full-Time",
                        is_remote=True,
                        description=clean_desc[:350]
                    )
                    jobs.append(post)
                    if len(jobs) >= limit:
                        break
        except Exception as e:
            logger.error(f"Error scraping Nodesk: {e}")
        return jobs


class CryptoJobsScraper:
    PLATFORM_NAME = "CryptoJobsList"
    RSS_URL = "https://cryptojobslist.com/rss"

    def __init__(self, timeout: int = 12):
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": "JobHunter/2.0"})

    def scrape(self, query: str, location: Optional[str] = None, limit: int = 15) -> List[JobPost]:
        jobs: List[JobPost] = []
        try:
            resp = self.session.get(self.RSS_URL, timeout=self.timeout)
            if resp.status_code == 200:
                root = ET.fromstring(resp.content)
                query_words = [w.lower() for w in query.split()] if query else []

                for item in root.findall(".//item"):
                    raw_title = item.find("title").text if item.find("title") is not None else ""
                    link = item.find("link").text if item.find("link") is not None else ""
                    pub_date = item.find("pubDate").text if item.find("pubDate") is not None else ""
                    desc = item.find("description").text if item.find("description") is not None else ""
                    clean_desc = re.sub(r"<[^>]+>", " ", desc).strip()

                    if not link or not raw_title:
                        continue

                    if " at " in raw_title:
                        title, company = raw_title.split(" at ", 1)
                        title = title.strip()
                        company = company.strip()
                    else:
                        title = raw_title
                        company = "Web3 / Crypto Company"

                    if not is_job_strictly_relevant(title=title, query=query, skills=["Web3", "Blockchain"], description=clean_desc):
                        continue

                    post = JobPost(
                        platform=self.PLATFORM_NAME,
                        title=title,
                        company=company,
                        location="Remote / Global Web3",
                        url=link,
                        company_industry="Web3, Blockchain & Crypto",
                        date_posted=pub_date[:16] if pub_date else None,
                        job_type="Full Time",
                        is_remote=True,
                        skills=["Web3", "Blockchain"],
                        description=clean_desc[:350]
                    )
                    jobs.append(post)
                    if len(jobs) >= limit:
                        break
        except Exception as e:
            logger.error(f"Error scraping CryptoJobsList: {e}")
        return jobs
