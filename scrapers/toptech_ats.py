from __future__ import annotations

import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Optional
import requests
from scrapers.models import JobPost
from scrapers.relevance_filter import is_job_strictly_relevant

logger = logging.getLogger(__name__)

TOP_COMPANIES = {
    # AAA & Leading Game Development Studios (Greenhouse Boards)
    "riotgames": {"name": "Riot Games", "website": "https://www.riotgames.com", "logo": "https://www.riotgames.com/favicon.ico", "industry": "AAA Game Studio (League of Legends / Valorant)"},
    "roblox": {"name": "Roblox", "website": "https://www.roblox.com", "logo": "https://www.roblox.com/favicon.ico", "industry": "Gaming & Metaverse Platform Engine"},
    "scopely": {"name": "Scopely", "website": "https://www.scopely.com", "logo": "https://www.scopely.com/favicon.ico", "industry": "Mobile & Live-Service Game Publisher"},
    "krafton": {"name": "Krafton", "website": "https://www.krafton.com", "logo": "https://www.krafton.com/favicon.ico", "industry": "Global Game Development (PUBG)"},
    "bungie": {"name": "Bungie", "website": "https://www.bungie.net", "logo": "https://www.bungie.net/favicon.ico", "industry": "AAA Action Game Studio (Destiny)"},
    "twitch": {"name": "Twitch", "website": "https://www.twitch.tv", "logo": "https://www.twitch.tv/favicon.ico", "industry": "Gaming Streaming & Interactive Video"},
    "discord": {"name": "Discord", "website": "https://discord.com", "logo": "https://discord.com/favicon.ico", "industry": "Gaming Voice & Community Infrastructure"},
    # Global Tech Infrastructure Leaders
    "gitlab": {"name": "GitLab", "website": "https://about.gitlab.com", "logo": "https://about.gitlab.com/images/press/logo/png/gitlab-icon-rgb.png", "industry": "DevOps & Cloud Systems"},
    "cloudflare": {"name": "Cloudflare", "website": "https://www.cloudflare.com", "logo": "https://www.cloudflare.com/img/logo-cloudflare-dark.svg", "industry": "Edge Computing & CDN"},
    "canonical": {"name": "Canonical (Ubuntu)", "website": "https://canonical.com", "logo": "https://canonical.com/static/img/favicon.ico", "industry": "Linux OS & Systems Engineering"},
    "datadog": {"name": "Datadog", "website": "https://www.datadoghq.com", "logo": "https://www.datadoghq.com/favicon.ico", "industry": "Observability & Cloud Monitoring"},
    "figma": {"name": "Figma", "website": "https://www.figma.com", "logo": "https://static.figma.com/app/icon/1/favicon.ico", "industry": "Interactive Graphics & Design Tech"},
    "elastic": {"name": "Elastic", "website": "https://www.elastic.co", "logo": "https://www.elastic.co/favicon.ico", "industry": "Search & Distributed Systems"},
    "pinterest": {"name": "Pinterest", "website": "https://www.pinterest.com", "logo": "https://s.pinimg.com/webapp/favicon-54a5b2af.png", "industry": "Visual Search & Discovery"}
}

class TopTechATSScraper:
    PLATFORM_NAME = "TopTech ATS"

    def __init__(self, timeout: int = 8):
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": "JobHunter/2.0"})

    def _fetch_company_jobs(self, slug: str, meta: dict, query_words: List[str], max_per_comp: int) -> List[JobPost]:
        results: List[JobPost] = []
        url = f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs"
        try:
            r = self.session.get(url, timeout=self.timeout)
            if r.status_code != 200:
                return results

            data = r.json()
            jobs = data.get("jobs", [])
            for j in jobs:
                title = j.get("title") or ""
                abs_url = j.get("absolute_url")
                if not abs_url or not title:
                    continue

                loc_info = j.get("location") or {}
                loc_name = loc_info.get("name") if isinstance(loc_info, dict) else str(loc_info)

                # Strict relevance check against requested role
                depts = j.get("departments") or []
                dept_names = [d.get("name") for d in depts if isinstance(d, dict) and d.get("name")]

                if not is_job_strictly_relevant(title=title, query=" ".join(query_words), skills=dept_names):
                    continue

                post = JobPost(
                    platform=self.PLATFORM_NAME,
                    title=title,
                    company=meta["name"],
                    location=loc_name or "Remote / Global",
                    url=abs_url,
                    company_website=meta["website"],
                    company_logo=meta["logo"],
                    company_industry=meta.get("industry", "Product & Cloud Tech"),
                    job_type="Full Time",
                    is_remote="remote" in (loc_name or "").lower(),
                    skills=dept_names,
                    date_posted=j.get("updated_at")
                )
                results.append(post)
                if len(results) >= max_per_comp:
                    break
        except Exception as e:
            logger.debug(f"Error fetching Greenhouse board for {slug}: {e}")

        return results

    def scrape(self, query: str, location: Optional[str] = None, limit: int = 25, status_filter: str = "active") -> List[JobPost]:
        jobs: List[JobPost] = []
        query_words = [w.lower() for w in query.split()] if query else []
        max_per_comp = max(10, limit // len(TOP_COMPANIES) + 5) if limit < 500 else 100

        with ThreadPoolExecutor(max_workers=min(12, len(TOP_COMPANIES))) as executor:
            futures = [
                executor.submit(self._fetch_company_jobs, slug, meta, query_words, max_per_comp)
                for slug, meta in TOP_COMPANIES.items()
            ]
            for f in as_completed(futures):
                try:
                    comp_jobs = f.result()
                    jobs.extend(comp_jobs)
                    if len(jobs) >= limit:
                        break
                except Exception as e:
                    logger.debug(f"Error in TopTech ATS future: {e}")

        return jobs[:limit]
