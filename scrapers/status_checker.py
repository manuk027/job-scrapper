from __future__ import annotations

import logging
import re
from datetime import datetime, date
from typing import List, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests
import dateutil.parser

from scrapers.models import JobPost

logger = logging.getLogger(__name__)

# Patterns that indicate a job opening is closed or expired
CLOSED_KEYWORD_PATTERNS = [
    r"\bno longer accepting applications\b",
    r"\bjob (?:has )?expired\b",
    r"\bthis job is closed\b",
    r"\bjob closed\b",
    r"\bposition (?:has been )?filled\b",
    r"\bvacancy (?:has )?expired\b",
    r"\bposting (?:has )?closed\b",
    r"\blisting (?:has )?expired\b",
    r"\bapplications are closed\b",
    r"\bnot accepting applications\b",
    r"\bjob is no longer active\b",
    r"\brole has been closed\b",
    r"\bjob inactive\b",
    r"\b\[closed\]\b",
    r"\b\(closed\)\b",
    r"\b\[expired\]\b",
    r"\b\(expired\)\b",
]

CLOSED_REGEX = re.compile("|".join(CLOSED_KEYWORD_PATTERNS), re.IGNORECASE)

DEFAULT_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
}


def is_date_older_than_days(val: Optional[object], days: int = 45) -> bool:
    """
    Checks if a job posting date is older than `days` (default 45 days),
    after which most technical job postings naturally expire.
    Handles Unix timestamps, date/datetime objects, relative strings, and ISO/RFC dates.
    """
    if not val:
        return False

    now = datetime.now()

    # 1. Direct date or datetime instances
    if isinstance(val, datetime):
        clean_dt = val.replace(tzinfo=None) if val.tzinfo else val
        return (now - clean_dt).days > days

    if isinstance(val, date):
        clean_dt = datetime.combine(val, datetime.min.time())
        return (now - clean_dt).days > days

    # 2. Numeric timestamp (seconds or milliseconds)
    if isinstance(val, (int, float)):
        try:
            timestamp = val / 1000.0 if val > 1e11 else val
            dt = datetime.fromtimestamp(timestamp)
            return (now - dt).days > days
        except Exception:
            return False

    val_str = str(val).strip()
    val_lower = val_str.lower()

    # 3. Textual relative indicators
    if any(k in val_lower for k in ["month", "year", "30+", "60+", "90+"]):
        return True

    # 4. Robust parsing with dateutil (handles RFC 2822, ISO, formatted dates)
    try:
        parsed = dateutil.parser.parse(val_str, fuzzy=True)
        if parsed:
            clean_parsed = parsed.replace(tzinfo=None) if parsed.tzinfo else parsed
            diff = (now - clean_parsed).days
            return diff > days
    except Exception:
        pass

    return False


def probe_url_with_playwright(url: str, timeout_ms: int = 8000) -> Optional[str]:
    """
    Evaluates a live URL in headless Playwright to catch client-side JavaScript rendered
    closure notifications (common on Greenhouse, Lever, Workday, LinkedIn).
    """
    if not url or not url.startswith("http"):
        return None
    try:
        from scrapers.playwright_engine import PlaywrightEngine
        if not PlaywrightEngine.is_available():
            return None
        html = PlaywrightEngine.fetch_rendered_html(url, timeout_ms=timeout_ms)
        if not html:
            return None
        if CLOSED_REGEX.search(html[:8000]):
            return "Closed"
        return "Active"
    except Exception as e:
        logger.debug(f"Playwright probe failed for {url}: {e}")
        return None


def probe_url_status(url: str, session: Optional[requests.Session] = None, timeout: int = 4, use_playwright: bool = False) -> Optional[str]:
    """
    Probes a job URL with a fast HTTP request to check if it has expired or returned 404/410.
    Returns 'Closed' if definitively dead or closed, 'Active' if live, or None if inconclusive.
    Optionally evaluates dynamically rendered pages using Playwright.
    """
    if not url or not url.startswith("http"):
        return None

    sess = session or requests.Session()
    try:
        resp = sess.get(url, headers=DEFAULT_HEADERS, timeout=timeout, allow_redirects=True)
        if resp.status_code in [404, 410]:
            return "Closed"
        
        # Check redirection URL for closed/expired signals
        final_url = resp.url.lower()
        if any(term in final_url for term in ["/expired", "/closed", "/job-not-found", "/404"]):
            return "Closed"

        # Check body text snippet for closure notices
        body_sample = resp.text[:4000].lower()
        if CLOSED_REGEX.search(body_sample):
            return "Closed"

        if resp.status_code == 200:
            return "Active"

    except requests.exceptions.RequestException as e:
        logger.debug(f"HTTP probe failed for {url}: {e}")

    # Fallback to Playwright for dynamic client-side SPA pages if enabled
    if use_playwright:
        pw_result = probe_url_with_playwright(url, timeout_ms=timeout * 1500)
        if pw_result:
            return pw_result

    return None


def determine_job_status(job: JobPost, check_live_url: bool = False, session: Optional[requests.Session] = None) -> str:
    """
    Determines whether a job posting is 'Active' or 'Closed' based on:
    1. Title or description containing closure phrases
    2. Explicit date_posted exceeding 45 days
    3. Optional live URL check (HTTP status code & page text)
    """
    # 1. Textual closure check in title and description
    check_text = f"{job.title} {job.description or ''} {job.job_type or ''}"
    if CLOSED_REGEX.search(check_text):
        return "Closed"

    # 2. Date expiration check (> 45 days old)
    if job.date_posted and is_date_older_than_days(job.date_posted, days=45):
        return "Closed"

    # 3. Optional live URL probe
    if check_live_url and job.url:
        probed = probe_url_status(job.url, session=session)
        if probed:
            return probed

    return "Active"


def batch_verify_status(jobs: List[JobPost], check_live_url: bool = False, max_workers: int = 8) -> List[JobPost]:
    """
    Verifies and sets the status for a list of JobPost objects concurrently.
    """
    if not jobs:
        return jobs

    if not check_live_url:
        for j in jobs:
            j.status = determine_job_status(j, check_live_url=False)
        return jobs

    session = requests.Session()

    def _check(j: JobPost) -> JobPost:
        j.status = determine_job_status(j, check_live_url=True, session=session)
        return j

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = [executor.submit(_check, job) for job in jobs]
        for f in as_completed(futures):
            try:
                f.result()
            except Exception as e:
                logger.debug(f"Error in batch status verification: {e}")

    return jobs

