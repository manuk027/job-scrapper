from __future__ import annotations

import logging
from typing import List, Optional
import requests
from bs4 import BeautifulSoup
from scrapers.models import JobPost
from scrapers.relevance_filter import is_job_strictly_relevant
from scrapers.playwright_engine import PlaywrightEngine

logger = logging.getLogger(__name__)

class InternshalaScraper:
    PLATFORM_NAME = "Internshala"
    BASE_URL = "https://internshala.com"

    def __init__(self, timeout: int = 15, use_playwright: bool = True):
        self.timeout = timeout
        self.use_playwright = use_playwright and PlaywrightEngine.is_available()
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
        })

    def _fetch_page_html(self, url: str) -> Optional[str]:
        """Fetches page HTML using Playwright headless browser, falling back to requests."""
        if self.use_playwright:
            try:
                html = PlaywrightEngine.fetch_rendered_html(
                    url=url,
                    wait_selector="div.individual_internship",
                    timeout_ms=self.timeout * 1000,
                    scroll_down=True
                )
                if html:
                    return html
            except Exception as e:
                logger.warning(f"Playwright fetch failed for {url}, falling back to requests: {e}")

        # Fallback to requests
        try:
            resp = self.session.get(url, timeout=self.timeout)
            if resp.status_code == 200:
                return resp.text
        except Exception as e:
            logger.error(f"HTTP fetch failed for {url}: {e}")
        return None

    def scrape(self, query: str, location: Optional[str] = None, limit: int = 15, status_filter: str = "active") -> List[JobPost]:
        """
        Scrapes job openings from Internshala Jobs section with multi-page support.
        Uses Playwright for JavaScript rendering and anti-bot bypass.
        """
        jobs: List[JobPost] = []
        kw_slug = query.strip().replace(" ", "-").lower() if query else "fresher"
        category_slug = kw_slug.replace("developer", "development") if "developer" in kw_slug else kw_slug
        max_pages = 3 if limit >= 30 else 2

        for page in range(1, max_pages + 1):
            if len(jobs) >= limit:
                break

            page_suffix = f"page-{page}/" if page > 1 else ""
            
            # Prefer direct keywords search as primary URL
            url = f"{self.BASE_URL}/jobs/keywords-{kw_slug}/{page_suffix}"
            if location and location.strip() and location.strip().lower() != "india":
                loc_slug = location.strip().replace(" ", "-").lower()
                url = f"{self.BASE_URL}/jobs/{category_slug}-jobs-in-{loc_slug}/{page_suffix}"

            try:
                html = self._fetch_page_html(url)
                if not html and page == 1:
                    # Fallback to category slug
                    url = f"{self.BASE_URL}/jobs/{category_slug}-jobs/{page_suffix}"
                    html = self._fetch_page_html(url)

                if not html:
                    break

                soup = BeautifulSoup(html, "html.parser")
                cards = soup.find_all("div", class_="individual_internship")
                if not cards:
                    break

                for card in cards:
                    title_elem = card.find("a", class_="job-title-href")
                    if not title_elem:
                        continue

                    title = title_elem.get_text().strip()
                    raw_href = title_elem.get("href", "")
                    full_url = f"{self.BASE_URL}{raw_href}" if raw_href.startswith("/") else raw_href

                    comp_elem = card.find("p", class_="company-name") or card.find("div", class_="company_name")
                    company = comp_elem.get_text().strip() if comp_elem else "Hiring Company"

                    loc_elem = card.find("a", class_="location_link") or card.find("span", class_="location_link")
                    loc = loc_elem.get_text().strip() if loc_elem else "India / Remote"

                    # Salary / CTC
                    salary = None
                    salary_elem = card.find("span", class_="desktop") or card.find("i", class_="ic-16-money")
                    if salary_elem:
                        parent_text = salary_elem.parent.get_text().strip() if salary_elem.parent else ""
                        if any(term in parent_text for term in ["₹", "LPA", "CTC", "/month", "/year", "Lac"]):
                            cleaned_sal = " ".join(parent_text.split())
                            parts = cleaned_sal.split("/year")
                            if len(parts) > 1 and parts[0].strip():
                                salary = f"₹ {cleaned_sal.split('₹')[-1].strip()}"
                            else:
                                salary = cleaned_sal

                    # Experience
                    exp_elem = card.find("div", class_="item_body", id=lambda x: bool(x and "experience" in x))
                    exp_text = " ".join(exp_elem.get_text().split()) if exp_elem else ""
                    if exp_text and salary:
                        salary = f"{salary} (Exp: {exp_text})"
                    elif exp_text:
                        salary = f"Exp: {exp_text}"

                    # Strict relevance check against requested role
                    if not is_job_strictly_relevant(title=title, query=query):
                        continue

                    post = JobPost(
                        platform=self.PLATFORM_NAME,
                        title=title,
                        company=company,
                        location=loc,
                        url=full_url,
                        salary=salary,
                        job_type="Full Time / Entry Level"
                    )
                    jobs.append(post)
                    if len(jobs) >= limit:
                        break

            except Exception as e:
                logger.error(f"Error scraping Internshala page {page}: {e}")
                break

        return jobs
