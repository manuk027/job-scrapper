from __future__ import annotations

import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Dict, Callable, Optional, Set, Union
from scrapers.models import JobPost
from scrapers.relevance_filter import is_job_strictly_relevant
from scrapers.status_checker import batch_verify_status
from scrapers.geeksforgeeks import GeeksforGeeksScraper
from scrapers.instahyre import InstahyreScraper
from scrapers.toptech_ats import TopTechATSScraper
from scrapers.internshala import InternshalaScraper
from scrapers.remote_boards import (
    RemotiveScraper,
    HimalayasScraper,
    JobicyScraper,
    HackerNewsScraper,
    RemoteOKScraper,
    WeWorkRemotelyScraper,
    ArbeitnowScraper,
    NodeskScraper,
    CryptoJobsScraper
)
from scrapers.jobspy_adapter import JobSpyAdapter

logger = logging.getLogger(__name__)

SUPPORTED_PLATFORMS = {
    "linkedin": "LinkedIn",
    "naukri": "Naukri",
    "indeed": "Indeed",
    "geeksforgeeks": "GeeksforGeeks",
    "instahyre": "Instahyre",
    "internshala": "Internshala",
    "glassdoor": "Glassdoor",
    "ziprecruiter": "ZipRecruiter",
    "toptech": "TopTech & Game Studios ATS (Riot/Roblox/Krafton/GitLab)",
    "remotive": "Remotive",
    "himalayas": "Himalayas",
    "jobicy": "Jobicy",
    "cryptojobs": "CryptoJobsList",
    "nodesk": "Nodesk",
    "hackernews": "HackerNews (Who is Hiring)",
    "remoteok": "RemoteOK",
    "weworkremotely": "WeWorkRemotely",
    "arbeitnow": "Arbeitnow"
}

class JobAggregator:
    def __init__(self, max_workers: int = 10, use_playwright: bool = True):
        self.max_workers = max_workers
        self.use_playwright = use_playwright
        self.jobspy_adapter = JobSpyAdapter()
        self.gfg_scraper = GeeksforGeeksScraper()
        self.instahyre_scraper = InstahyreScraper()
        self.toptech_scraper = TopTechATSScraper()
        self.internshala_scraper = InternshalaScraper(use_playwright=use_playwright)
        self.remotive_scraper = RemotiveScraper()
        self.himalayas_scraper = HimalayasScraper()
        self.jobicy_scraper = JobicyScraper()
        self.cryptojobs_scraper = CryptoJobsScraper()
        self.nodesk_scraper = NodeskScraper()
        self.hackernews_scraper = HackerNewsScraper()
        self.remoteok_scraper = RemoteOKScraper()
        self.wwr_scraper = WeWorkRemotelyScraper()
        self.arbeitnow_scraper = ArbeitnowScraper()

    def _scrape_single_platform(
        self,
        platform_key: str,
        query: str,
        location: Optional[str],
        limit: int,
        status_filter: str = "active"
    ) -> List[JobPost]:
        platform_key = platform_key.lower().strip()
        
        if platform_key in ["linkedin", "indeed", "naukri", "glassdoor", "ziprecruiter"]:
            # Scaled JobSpy allocation
            jobspy_limit = 100 if limit >= 500 else min(limit, 100)
            return self.jobspy_adapter.scrape_platform(
                platform_id=platform_key,
                query=query,
                location=location,
                limit=jobspy_limit,
                status_filter=status_filter
            )
        elif platform_key in ["geeksforgeeks", "gfg"]:
            return self.gfg_scraper.scrape(query=query, location=location, limit=limit)
        elif platform_key == "instahyre":
            return self.instahyre_scraper.scrape(query=query, location=location, limit=limit, status_filter=status_filter)
        elif platform_key in ["toptech", "toptech_ats", "greenhouse"]:
            return self.toptech_scraper.scrape(query=query, location=location, limit=limit, status_filter=status_filter)
        elif platform_key == "internshala":
            return self.internshala_scraper.scrape(query=query, location=location, limit=limit, status_filter=status_filter)
        elif platform_key == "remotive":
            return self.remotive_scraper.scrape(query=query, location=location, limit=limit)
        elif platform_key == "himalayas":
            return self.himalayas_scraper.scrape(query=query, location=location, limit=limit)
        elif platform_key == "jobicy":
            return self.jobicy_scraper.scrape(query=query, location=location, limit=limit)
        elif platform_key in ["cryptojobs", "cryptojobslist"]:
            return self.cryptojobs_scraper.scrape(query=query, location=location, limit=limit)
        elif platform_key == "nodesk":
            return self.nodesk_scraper.scrape(query=query, location=location, limit=limit)
        elif platform_key in ["hackernews", "hn"]:
            return self.hackernews_scraper.scrape(query=query, location=location, limit=limit)
        elif platform_key == "remoteok":
            return self.remoteok_scraper.scrape(query=query, location=location, limit=limit)
        elif platform_key in ["weworkremotely", "wwr"]:
            return self.wwr_scraper.scrape(query=query, location=location, limit=limit)
        elif platform_key == "arbeitnow":
            return self.arbeitnow_scraper.scrape(query=query, location=location, limit=limit)
        else:
            logger.warning(f"Unknown platform requested: {platform_key}")
            return []

    def search_all(
        self,
        query: str,
        location: Optional[str] = None,
        platforms: Optional[List[str]] = None,
        limit_per_platform: Union[int, str] = 10,
        status_filter: str = "active",
        progress_callback: Optional[Callable[[str, int, int], None]] = None
    ) -> List[JobPost]:
        """
        Runs searches across selected platforms concurrently.
        Supports status_filter: 'active'/'ongoing', 'closed'/'expired', or 'all'.
        """
        # Resolve limit
        if isinstance(limit_per_platform, str):
            if limit_per_platform.lower().strip() in ["all", "0", "unlimited", "max", "*"]:
                numeric_limit = 9999
            else:
                try:
                    numeric_limit = int(limit_per_platform)
                except ValueError:
                    numeric_limit = 9999
        else:
            numeric_limit = limit_per_platform if limit_per_platform > 0 else 9999

        if not platforms or "all" in [p.lower() for p in platforms]:
            target_platforms = list(SUPPORTED_PLATFORMS.keys())
        else:
            target_platforms = [p.lower().strip() for p in platforms if p.lower().strip() in SUPPORTED_PLATFORMS]

        all_jobs: List[JobPost] = []
        seen_urls: Set[str] = set()
        seen_keys: Set[str] = set()

        completed = 0

        with ThreadPoolExecutor(max_workers=min(self.max_workers, len(target_platforms))) as executor:
            future_to_platform = {
                executor.submit(
                    self._scrape_single_platform,
                    plat,
                    query,
                    location,
                    numeric_limit,
                    status_filter
                ): plat
                for plat in target_platforms
            }

            for future in as_completed(future_to_platform):
                plat = future_to_platform[future]
                completed += 1
                try:
                    res = future.result()
                    plat_name = SUPPORTED_PLATFORMS.get(plat, plat.capitalize())
                    if progress_callback:
                        progress_callback(plat_name, len(res), completed)
                    
                    for job in res:
                        if not job.url:
                            continue

                        # Strict relevance check against the requested role/keywords
                        if not is_job_strictly_relevant(
                            title=job.title,
                            query=query,
                            skills=job.skills,
                            description=job.description
                        ):
                            continue

                        clean_url = job.url.split("?")[0].strip()
                        dedup_key = f"{job.company.lower()}:{job.title.lower()}"
                        
                        if clean_url not in seen_urls and dedup_key not in seen_keys:
                            seen_urls.add(clean_url)
                            seen_keys.add(dedup_key)
                            all_jobs.append(job)

                except Exception as e:
                    logger.warning(f"Error fetching from platform {plat}: {e}")
                    if progress_callback:
                        progress_callback(plat, 0, completed)

        # Batch verify status (active vs closed/expired)
        check_live = (status_filter.lower().strip() in ["closed", "expired"])
        all_jobs = batch_verify_status(all_jobs, check_live_url=check_live)

        # Filter by requested status
        clean_status = status_filter.lower().strip()
        if clean_status in ["closed", "expired"]:
            return [j for j in all_jobs if j.status == "Closed"]
        elif clean_status in ["active", "ongoing"]:
            return [j for j in all_jobs if j.status == "Active"]
        else:
            return all_jobs
